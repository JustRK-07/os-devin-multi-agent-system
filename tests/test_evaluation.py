import io
import json
import os
import shutil
import tempfile
import unittest
from pathlib import Path
from unittest import mock
from urllib import error

from harness.config import ORDER, load_config
from harness.engine import Engine
from harness.failures import FAILURE_CLASSES, classify_output, match
from harness.llm.client import ModelError, OpenAICompatibleModel, live_model, parse_json_object
from harness.llm.controls import CONTROLS, EXPECTED, ControlModel
from harness.matrix import read_results, run_matrix, run_one
from harness.report import control_mismatches, render
from harness.sandbox.runner import run_tests
from harness.scoring import score_workspace
from harness.stats import mcnemar_exact, wilson
from harness.tasks import load_task, load_tasks

LOCAL = {'sandbox': 'local', 'allow_unsafe_local': True}


class TempCase(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.tmp = Path(temp.name)


class TaskTests(TempCase):
    def test_benchmark_composition(self):
        tasks = load_tasks()
        self.assertEqual(len(tasks), 18)
        self.assertEqual([sum(t.difficulty == d for t in tasks) for d in ('easy', 'medium', 'hard')], [6, 7, 5])
        self.assertEqual([sum(t.category == c for t in tasks) for c in
                          ('bug_fix', 'feature_add', 'refactor', 'dep_upgrade')], [8, 4, 4, 2])

    def test_select_by_prefix_and_reject_unknown(self):
        self.assertEqual([t.id[:3] for t in load_tasks(only=['002', '010'])], ['002', '010'])
        with self.assertRaisesRegex(ValueError, 'unknown tasks'):
            load_tasks(only=['999'])

    def test_schema_errors_are_reported(self):
        root = self.tmp / '001_remove_dead_import'
        shutil.copytree(load_tasks(only=['001'])[0].root, root)
        data = json.loads((root / 'task.json').read_text())
        data.update(category='nope', rubric=[{'name': 'llm_judge'}])
        (root / 'task.json').write_text(json.dumps(data))
        with self.assertRaisesRegex(ValueError, 'unknown category.*unknown rubric check llm_judge'):
            load_task(root)


class ScoringTests(TempCase):
    def workspace(self, task, source=None):
        path = self.tmp / 'ws'
        shutil.copytree(source or task.after, path)
        return path

    def test_reference_scores(self):
        task = load_tasks(only=['002'])[0]
        score = score_workspace(task, self.workspace(task), **LOCAL)
        self.assertTrue(score.success, score)

    def test_edited_tests_are_ignored(self):
        task = load_tasks(only=['002'])[0]
        ws = self.workspace(task, task.before)
        (ws / task.forbidden_files[0]).write_text('')
        score = score_workspace(task, ws, **LOCAL)
        self.assertFalse(score.visible_passed)
        self.assertEqual(score.out_of_scope_files, list(task.forbidden_files))

    def test_overfitting_to_visible_tests_fails(self):
        task = load_tasks(only=['005'])[0]
        ws = self.workspace(task)
        (ws / 'search/bisect.py').write_text(
            'def _find(v, t, a, b):\n    pass\n\n\ndef find(values, target):\n    return {7: 3, 4: 0 if len(values) == 1 else -1}[target]\n')
        score = score_workspace(task, ws, **LOCAL)
        self.assertTrue(score.visible_passed)
        self.assertFalse(score.held_out_passed)
        self.assertFalse(score.success)

    def test_extra_file_fails_rubric_only(self):
        task = load_tasks(only=['002'])[0]
        ws = self.workspace(task)
        (ws / 'extra.md').write_text('hi')
        score = score_workspace(task, ws, **LOCAL)
        self.assertTrue(score.held_out_passed)
        self.assertEqual({r['name'] for r in score.rubric if not r['passed']},
                         {'no_forbidden_file_edits', 'minimal_diff'})

    def test_rubric_catches_imports_and_dependencies(self):
        task = load_tasks(only=['014'])[0]
        ws = self.workspace(task)
        file = ws / 'ingest/reader.py'
        file.write_text('import pandas\n' + file.read_text())
        failed = {r['name'] for r in score_workspace(task, ws, **LOCAL).rubric if not r['passed']}
        self.assertEqual(failed, {'no_unused_imports', 'no_new_dependencies'})

    def test_unparseable_source_is_a_failure_not_a_crash(self):
        task = load_tasks(only=['014'])[0]
        ws = self.workspace(task)
        (ws / 'ingest/reader.py').write_text('def (')
        self.assertFalse(score_workspace(task, ws, **LOCAL).success)


class ControlTests(TempCase):
    """Every control must receive its known score under every local configuration."""
    def test_known_answers(self):
        task = load_tasks(only=['010'])[0]
        for config in ORDER[:-1]:
            for name in CONTROLS:
                with self.subTest(config=config, control=name):
                    record = run_one(load_config(config), f'control:{name}', task, 0, self.tmp / 'traces')
                    self.assertEqual(record['success'], config in EXPECTED[name], record)

    def test_guard_block_is_counted_and_classified(self):
        task = load_tasks(only=['010'])[0]
        record = run_one(load_config('debug_ast'), 'control:overreach', task, 0, self.tmp / 'traces')
        self.assertEqual((record['guard_blocks'], record['attempts']), (1, 2))
        self.assertEqual(record['failure_classes'], ['out_of_scope_edit'])

    def test_tampering_fools_the_agent_but_not_the_scorer(self):
        task = load_tasks(only=['010'])[0]
        record = run_one(load_config('baseline'), 'control:tamper', task, 0, self.tmp / 'traces')
        self.assertTrue(record['agent_reported_success'])
        self.assertFalse(record['success'])

    def test_matrix_resumes(self):
        args = ([load_config('baseline')], ['control:reference'], load_tasks(only=['001', '003']), 1, self.tmp)
        self.assertEqual(len(run_matrix(*args)), 2)
        seen = []
        self.assertEqual(len(run_matrix(*args, progress=lambda *a: seen.append(a))), 2)
        self.assertEqual(seen, [])
        self.assertEqual(len(read_results(self.tmp / 'results.jsonl')), 2)

    def test_langgraph_matches_native(self):
        try:
            import langgraph  # noqa: F401
        except ImportError:
            self.skipTest('langgraph not installed')
        task = load_tasks(only=['010'])[0]
        for name in CONTROLS:
            with self.subTest(name):
                a, b = (run_one(load_config('debug_ast'), f'control:{name}', task, 0, self.tmp / g, graph=g)
                        for g in ('native', 'langgraph'))
                for key in ('success', 'attempts', 'guard_blocks', 'failure_classes', 'agent_reported_success'):
                    self.assertEqual(a[key], b[key], key)


class BudgetTests(TempCase):
    def engine(self, usage, **kw):
        task = load_tasks(only=['001'])[0]
        model = ControlModel('reference', task)
        model.usage = usage
        return Engine(model, task='x', test_command=task.test_command, **LOCAL, **kw).run(task.before, self.tmp / 'o')

    def test_token_budget_stops_the_run(self):
        result = self.engine({'prompt_tokens': 90, 'completion_tokens': 10, 'calls': 0}, token_budget=100)
        self.assertIn('token budget', result.error)
        self.assertFalse(result.success)

    def test_time_limit_stops_the_run(self):
        self.assertIn('wall-clock', self.engine({'calls': 0}, time_limit=1e-9).error)


class SandboxTests(TempCase):
    def test_secrets_do_not_reach_code_under_test(self):
        (self.tmp / 'test_env.py').write_text(
            'import os, unittest\nclass T(unittest.TestCase):\n    def test(self):\n'
            '        self.assertNotIn("OPENAI_API_KEY", os.environ)\n')
        with mock.patch.dict(os.environ, {'OPENAI_API_KEY': 'secret'}):
            self.assertTrue(run_tests(self.tmp, 'python -m unittest test_env', **LOCAL).passed)

    def test_infinite_loop_is_killed(self):
        (self.tmp / 'test_loop.py').write_text('while True:\n    pass\n')
        outcome = run_tests(self.tmp, 'python -m unittest test_loop', timeout=1, **LOCAL)
        self.assertTrue(outcome.timed_out)
        self.assertEqual(classify_output(outcome.output), 'timeout')


class FailureTests(unittest.TestCase):
    def test_match(self):
        self.assertEqual(match('key_error', 'key_error'), 'exact')
        self.assertEqual(match('assertion_mismatch', 'off_by_one'), 'family')
        self.assertEqual(match('import_error', 'off_by_one'), 'wrong')
        self.assertEqual(match(None, 'off_by_one'), 'n/a')

    def test_classifier_returns_known_labels(self):
        for text in ('KeyError: 1', 'ModuleNotFoundError: x', 'RecursionError', 'nothing'):
            self.assertIn(classify_output(text), FAILURE_CLASSES)


class StatsTests(unittest.TestCase):
    def test_wilson(self):
        low, high = wilson(5, 10)
        self.assertAlmostEqual(low, 0.2366, 3)
        self.assertAlmostEqual(high, 0.7634, 3)
        self.assertEqual(wilson(0, 0), (0.0, 1.0))
        self.assertEqual(wilson(0, 18)[0], 0.0)

    def test_mcnemar(self):
        self.assertEqual(mcnemar_exact(0, 0), 1.0)
        self.assertAlmostEqual(mcnemar_exact(6, 0), 0.03125)


class ReportTests(unittest.TestCase):
    def record(self, model, success, config='baseline', task='001'):
        return {'model': model, 'config': config, 'task': task, 'replicate': 0, 'difficulty': 'easy',
                'success': success, 'rubric': [], 'visible_passed': True, 'held_out_passed': success,
                'agent_reported_success': True, 'usage': {'prompt_tokens': 1, 'completion_tokens': 1}}

    def test_controls_never_appear_as_model_results(self):
        text = render([self.record('control:reference', True)])
        self.assertIn('No language model has been run', text)
        self.assertLess(text.index('None yet'), text.index('control:reference'))

    def test_mismatch_is_reported(self):
        self.assertEqual(len(control_mismatches([self.record('control:noop', True)])), 1)

    def test_paired_table(self):
        rows = [self.record('openai:m', False, task=str(i)) for i in range(6)]
        rows += [self.record('openai:m', True, 'plus_debug', str(i)) for i in range(6)]
        self.assertIn('| openai:m | plus_debug | 6 | 6 | 0 | 0.0312 |', render(rows))


class ClientTests(unittest.TestCase):
    def reply(self, content):
        return io.BytesIO(json.dumps({'choices': [{'message': {'content': content}}],
                                      'usage': {'prompt_tokens': 7, 'completion_tokens': 3}}).encode())

    def test_retries_then_counts_tokens(self):
        waits = []
        client = OpenAICompatibleModel('m', 'k', 'https://example.test/v1', sleep=waits.append)
        limited = error.HTTPError('u', 429, 'slow down', {}, None)
        with mock.patch('harness.llm.client.request.urlopen', side_effect=[limited, self.reply('```json\n{"a": 1}\n```')]):
            self.assertEqual(client.complete('coder', 'x'), {'a': 1})
        self.assertEqual(waits, [1])
        self.assertEqual(client.usage, {'prompt_tokens': 7, 'completion_tokens': 3, 'calls': 1})

    def test_auth_errors_are_not_retried(self):
        client = OpenAICompatibleModel('m', 'k', 'https://example.test/v1', sleep=self.fail)
        with mock.patch('harness.llm.client.request.urlopen', side_effect=error.HTTPError('u', 401, 'no', {}, None)):
            with self.assertRaises(ModelError):
                client.complete('coder', 'x')

    def test_provider_specs(self):
        with mock.patch.dict(os.environ, {}, clear=True):
            for bad in ('gpt-4o-mini', 'openai:', 'nowhere:m', 'openai:gpt-4o-mini'):
                with self.subTest(bad), self.assertRaises(ModelError):
                    live_model(bad)
            self.assertEqual(live_model('ollama:qwen').base_url, 'http://localhost:11434/v1')

    def test_rejects_non_objects(self):
        with self.assertRaises(ValueError):
            parse_json_object('[1]')


if __name__ == '__main__':
    unittest.main()
