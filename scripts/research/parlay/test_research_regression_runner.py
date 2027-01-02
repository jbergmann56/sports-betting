"""Synthetic runner contract checks, separate from the pinned historical inventory."""
from pathlib import Path
import shutil
import tempfile
import unittest
from research_regression_runner import blob, parse_node, run_suite


class RunnerTests(unittest.TestCase):
    def execute(self, source, expected=1, name='fixture.py', tamper=False):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            raw = source.encode()
            (root/name).write_bytes(raw + (b'\n' if tamper else b''))
            return run_suite(root, (name, expected, blob(raw), ()), {name: blob(raw)})

    def test_missing(self):
        with tempfile.TemporaryDirectory() as d:
            r = run_suite(Path(d), ('missing.py', 1, 'x', ()), {'missing.py': 'x'})
            self.assertEqual((r['status'], r['executed']), ('blocked', 0))

    def test_hash_mismatch(self):
        r = self.execute('raise RuntimeError()', tamper=True)
        self.assertEqual((r['status'], r['executed']), ('blocked', 0))

    def test_python_pass(self):
        r = self.execute('import unittest\nclass T(unittest.TestCase):\n def test_a(self): pass\n')
        self.assertEqual((r['status'], r['passed']), ('passed', 1))

    def test_python_failure(self):
        r = self.execute('import unittest\nclass T(unittest.TestCase):\n def test_a(self): self.fail()\n')
        self.assertEqual((r['status'], r['failed']), ('failed', 1))

    def test_python_skip(self):
        r = self.execute('import unittest\nclass T(unittest.TestCase):\n @unittest.skip("test")\n def test_a(self): pass\n')
        self.assertEqual((r['status'], r['skipped'], r['passed']), ('failed', 1, 0))

    def test_count_drift(self):
        r = self.execute('import unittest\nclass T(unittest.TestCase):\n def test_a(self): pass\n', expected=2)
        self.assertEqual((r['status'], r['passed']), ('failed', 1))

    def test_node_shapes(self):
        for value in ([{'name':'a','passed':True}], {'tests':['a']}, {'tests':1}, {'passed':1}):
            self.assertEqual(parse_node(value), 1)
        with self.assertRaises(ValueError):
            parse_node([{'name':'a','passed':False}])
        with self.assertRaises(ValueError):
            parse_node({'tests':['a','a']})

    @unittest.skipUnless(shutil.which('node'), 'Node required')
    def test_node_process(self):
        r = self.execute('console.log(JSON.stringify({passed:1}));', name='fixture.mjs')
        self.assertEqual((r['status'], r['passed']), ('passed', 1))
        r = self.execute('throw Error("synthetic");', name='fixture.mjs')
        self.assertEqual((r['status'], r['passed']), ('error', 0))


if __name__ == '__main__':
    unittest.main(verbosity=2)
