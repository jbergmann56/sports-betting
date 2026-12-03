import hashlib
import tempfile
import unittest
from pathlib import Path

from replay_board import archive_inputs


class ArchiveInputsTests(unittest.TestCase):
    def test_exact_bytes_and_hashes_survive_source_change(self):
        with tempfile.TemporaryDirectory() as root:
            base=Path(root)
            paste=base/'paste.txt';reference=base/'reference.csv';out=base/'run'
            out.mkdir()
            paste.write_bytes(b'Bovada\r\nquote\r\n')
            reference.write_bytes(b'game_date,team\r\n2026-12-01,A\r\n')
            evidence=archive_inputs(paste,reference,out)
            for key,source in [('paste',paste),('feature_reference',reference)]:
                saved=(out/evidence[key]['file']).read_bytes()
                self.assertEqual(saved,source.read_bytes())
                self.assertEqual(evidence[key]['sha256'],hashlib.sha256(saved).hexdigest())
                self.assertEqual(evidence[key]['bytes'],len(saved))
            reference.write_bytes(b'replaced later')
            self.assertEqual((out/'source_reference.csv').read_bytes(),
                             b'game_date,team\r\n2026-12-01,A\r\n')


if __name__=='__main__':
    unittest.main()

