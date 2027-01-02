import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
import night_regression_20261226 as n

class Contract(unittest.TestCase):
    def test_inventory(self):
        self.assertEqual((len(n.SPECS),sum(x[3] for x in n.SPECS),len({x[0] for x in n.SPECS})),(6,69,6))
    def test_empty(self):
        with tempfile.TemporaryDirectory() as d:
            r=n.run(Path(d)); self.assertEqual((r['expected'],r['verified_passed'],r['success']),(69,0,False))
    def fixture(self, root, code, lang='python', expected=1, mode='pass_line'):
        data=f'```{lang}\n{code}\n```\n'.encode(); p=root/n.DIRECTORY/'synthetic.md'; p.parent.mkdir(parents=True,exist_ok=True); p.write_bytes(data)
        return p,('synthetic',n.blob_sha(data),lang,expected,mode)
    def test_pass(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d); _,spec=self.fixture(root,"assert True; print('PASS 1')"); self.assertEqual(n.run_one(root,spec)['verified_passed'],1)
    def test_tamper(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d); p,spec=self.fixture(root,"print('PASS 1')"); p.write_text(p.read_text()+'changed'); self.assertEqual(n.run_one(root,spec)['reason'],'blob_pin_mismatch')
    def test_symlink(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d); p,spec=self.fixture(root,"print('PASS 1')"); q=p.with_suffix('.orig'); p.rename(q); p.symlink_to(q); self.assertEqual(n.run_one(root,spec)['reason'],'missing_or_symlink')
    def test_failure(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d); _,spec=self.fixture(root,"print('PASS 1'); assert False"); self.assertEqual(n.run_one(root,spec)['verified_passed'],0)
    def test_wrong_count(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d); _,spec=self.fixture(root,"print('PASS 2')"); self.assertEqual(n.run_one(root,spec)['reason'],'count_mismatch')
    def test_multiple_blocks(self):
        with self.assertRaises(ValueError): n.extract(b'```python\npass\n```\n```python\npass\n```\n','python')
    def test_parsers(self):
        fixtures=[('prefix','8 [a]',8),('node_array','pass: true, pass: true',2),('json_count',json.dumps({'checks':1,'results':[{}]}),1),('json_checks',json.dumps({'checks':[['a',True]]}),1),('fraction','x checks 13 / 13\nmore',13),('pass_line','details\nPASS 12\n',12)]
        for mode,s,k in fixtures:
            with self.subTest(mode=mode): self.assertEqual(n.count_output(s,mode),k)
    def test_bad_markers(self):
        for mode,s in [('node_array','pass: false'),('json_count','{"checks":2,"results":[{}]}'),('json_checks','{"checks":[["a",true],["a",true]]}'),('fraction','checks 1 / 2'),('pass_line','PASS 1\nPASS 1')]:
            with self.subTest(mode=mode),self.assertRaises(ValueError): n.count_output(s,mode)
    def test_missing_runtime(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d); _,spec=self.fixture(root,"print('PASS 1')");
            with patch.object(n.subprocess,'run',side_effect=FileNotFoundError): self.assertEqual(n.run_one(root,spec)['verified_passed'],0)
    def test_timeout(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d); _,spec=self.fixture(root,"print('PASS 1')");
            with patch.object(n.subprocess,'run',side_effect=n.subprocess.TimeoutExpired('fixture',120)): self.assertEqual(n.run_one(root,spec)['verified_passed'],0)

if __name__=='__main__': unittest.main()
