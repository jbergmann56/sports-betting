"""Regression tests for non-blocking optional nfelo input staging."""
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from gambling.betsheets.nfl.manual_run import stage_nfelo

class TestNfeloStaging(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory();self.addCleanup(self.temp.cleanup)
        self.src=Path(self.temp.name)/'source.csv';self.dest=Path(self.temp.name)/'staged.csv';self.report={}
    def test_valid_file(self):
        self.src.write_bytes(b'a,b\n1,2\n');self.assertTrue(stage_nfelo(self.src,self.dest,self.report));self.assertEqual(self.dest.read_bytes(),self.src.read_bytes());self.assertEqual(self.report,{})
    def test_missing_file(self):
        self.assertFalse(stage_nfelo(self.src,self.dest,self.report));self.assertEqual(self.report,{'nfelo_source_error':'FileNotFoundError'})
    def test_permission_failure(self):
        with patch('shutil.copyfile',side_effect=PermissionError):self.assertFalse(stage_nfelo(self.src,self.dest,self.report))
        self.assertEqual(self.report,{'nfelo_source_error':'PermissionError'})

if __name__=='__main__':unittest.main()
