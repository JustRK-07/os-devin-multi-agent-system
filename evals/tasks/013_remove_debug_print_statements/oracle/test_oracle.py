import contextlib
import io
import unittest
from export.table import emit


class Held(unittest.TestCase):
    def test_no_stderr_either(self):
        out, err, target = io.StringIO(), io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            emit([(1,), (2,)], target)
        self.assertEqual((out.getvalue(), err.getvalue(), target.getvalue()), ("", "", "1\n2\n"))
