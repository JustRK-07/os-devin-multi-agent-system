"""Turn results.jsonl into a Markdown report."""
from __future__ import annotations

from collections import Counter, defaultdict

from harness.config import ORDER
from harness.llm.controls import CONTROLS, EXPECTED
from harness.stats import mcnemar_exact, wilson


def _rank(config: str) -> int:
    return ORDER.index(config) if config in ORDER else len(ORDER)


def _table(header: list[str], rows: list[list[str]]) -> str:
    lines = ['| ' + ' | '.join(header) + ' |', '|' + '---|' * len(header)]
    return '\n'.join(lines + ['| ' + ' | '.join(map(str, r)) + ' |' for r in rows])


def _group(records, *keys):
    groups = defaultdict(list)
    for r in records:
        groups[tuple(r[k] for k in keys)].append(r)
    return groups


def control_mismatches(records: list[dict]) -> list[str]:
    """Runs whose score differs from what the scripted control must receive."""
    bad = []
    for r in records:
        kind, _, name = r['model'].partition(':')
        if kind == 'control' and r['success'] != (r['config'] in EXPECTED[name]):
            bad.append(f"{r['config']}/{name}/{r['task']}#{r['replicate']}: success={r['success']}")
    return sorted(bad)


def _rates(records) -> str:
    configs = sorted({r['config'] for r in records}, key=_rank)
    models = sorted({r['model'] for r in records})
    groups, rows = _group(records, 'config', 'model'), []
    for c in configs:
        row = [c]
        for m in models:
            runs = groups[(c, m)]
            wins = sum(r['success'] for r in runs)
            low, high = wilson(wins, len(runs))
            row.append(f'{wins}/{len(runs)} ({low:.0%}–{high:.0%})' if runs else '–')
        rows.append(row)
    return _table(['Config'] + models, rows)


def _paired(records) -> str:
    """Compare each config with baseline on the same task; a task is solved by majority of replicates."""
    solved = {k: 2 * sum(r['success'] for r in v) > len(v)
              for k, v in _group(records, 'model', 'config', 'task').items()}
    rows = []
    for model in sorted({r['model'] for r in records}):
        for config in ORDER[1:]:
            pairs = [(solved[(model, 'baseline', t)], solved[(model, config, t)])
                     for m, c, t in solved if (m, c) == (model, config) and (model, 'baseline', t) in solved]
            if pairs:
                gained, lost = pairs.count((False, True)), pairs.count((True, False))
                rows.append([model, config, len(pairs), gained, lost, f'{mcnemar_exact(gained, lost):.3g}'])
    return _table(['Model', 'Config vs baseline', 'Tasks', 'Gained', 'Lost', 'Exact McNemar p'], rows) if rows else ''


def render(records: list[dict]) -> str:
    if not records:
        return 'No runs recorded.\n'
    controls = [r for r in records if r['model'].startswith('control:')]
    live = [r for r in records if not r['model'].startswith('control:')]
    parts = []
    parts.append('## Model results\n')
    if live:
        parts += ['Success needs the visible tests, the held-out tests and every rubric check. '
                  'Brackets are 95% Wilson intervals; replicates of one task are correlated, so they are optimistic.\n',
                  _rates(live), '']
        paired = _paired(live)
        if paired:
            parts += ['### Paired comparison with baseline\n', paired, '']
        parts.append('### By difficulty\n')
        rows = [[m, c, d, f"{sum(r['success'] for r in v)}/{len(v)}"] for (m, c, d), v in
                sorted(_group(live, 'model', 'config', 'difficulty').items(), key=lambda i: (i[0][0], _rank(i[0][1]), i[0][2]))]
        parts += [_table(['Model', 'Config', 'Difficulty', 'Solved'], rows), '']
        failed = Counter(c['name'] for r in live for c in r['rubric'] if not c['passed'])
        visible_only = sum(r['visible_passed'] and not r['held_out_passed'] for r in live)
        tokens = sum(r['usage']['prompt_tokens'] + r['usage']['completion_tokens'] for r in live)
        parts += [f'- Passed the visible tests but failed the held-out tests: {visible_only}/{len(live)}',
                  '- Rubric failures: ' + (', '.join(f'{k} {v}' for k, v in failed.most_common()) or 'none'),
                  f'- Tokens used: {tokens:,}', '']
    else:
        parts.append('**None yet.** No language model has been run through this benchmark, so there is no success rate to quote.\n')
    if controls:
        bad = control_mismatches(controls)
        parts += ['## Harness calibration (scripted controls, not models)\n',
                  'Each control has a known behaviour, so its correct score is known in advance. '
                  'This table shows that the harness measures what it claims to; it says nothing about model ability.\n',
                  _rates(controls), '',
                  _table(['Control', 'Behaviour', 'Must succeed under'],
                         [[n, d, ', '.join(sorted(EXPECTED[n], key=_rank)) or 'never'] for n, d in CONTROLS.items()]), '',
                  f'**{len(controls) - len(bad)} of {len(controls)} control runs scored as required.**', '']
        fooled = [r for r in controls if r['model'] == 'control:tamper' and r['agent_reported_success']]
        if fooled:
            parts += [f'The tamper control made the workflow report success in {len(fooled)} runs; '
                      f'the scorer accepted {sum(r["success"] for r in fooled)} of them.', '']
        parts += [f'- MISMATCH {b}' for b in bad]
    return '\n'.join(parts).rstrip() + '\n'
