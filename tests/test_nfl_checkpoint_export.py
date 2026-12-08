import unittest
from gambling.betsheets.nfl.checkpoint_export import compact

class CheckpointExportTests(unittest.TestCase):
    def row(self, role, ev):
        return dict(tip_ct='2026-11-29 12:00 CT',event_id='test',market='Spread',bet='A +3.5',odds='-110',role=role,proxy_ev=ev,tier='A',proxy_full_kelly='0.02')

    def test_complete_pair_and_negative_comparison(self):
        groups, positive = compact([self.row('CHAMPION','0.01'),self.row('CHALLENGER','-0.02')])
        self.assertEqual(len(groups),1)
        self.assertEqual(len(positive),1)
        self.assertEqual(positive[0][3:5],[0.01,-0.02])
        self.assertEqual(positive[0][-1],'CHAMPION')
        self.assertIsNone(positive[0][7])

    def test_no_positive(self):
        groups, positive = compact([self.row('CHAMPION',''),self.row('CHALLENGER','0')])
        self.assertEqual(len(groups),1)
        self.assertEqual(positive,[])

    def test_incomplete_pair_rejected(self):
        with self.assertRaises(ValueError):
            compact([self.row('CHAMPION','0.01')])

    def test_duplicate_role_rejected(self):
        with self.assertRaises(ValueError):
            compact([self.row('CHAMPION','0.01'),self.row('CHAMPION','0.02')])

if __name__ == '__main__':
    unittest.main()
