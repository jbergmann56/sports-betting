import unittest
from scripts.research.ncaafb_repaired_label_coverage import analyze

class RepairTests(unittest.TestCase):
    def setUp(self):
        self.base = {"year":"2021","week":"9","Away":"A","Home":"B","Away Line":"3",
                     "Away Score":"","Home Score":""}
        self.row = {"game_key":"2021|9|A|B","side":"Away","Away Line":"3","prob":".6","return":"1"}
        self.fixed = {**self.base,"Away Score":"10","Home Score":"14"}
    def test_final_only_repair_with_dedup(self):
        r=analyze([self.base],[self.base],[self.fixed],[self.row,self.row])
        self.assertEqual(r["selected_records"],1)
        self.assertEqual(r["grade_transitions"],{"1->-1":1})
    def test_conflicting_final_excluded(self):
        r=analyze([self.base],[self.base],[self.fixed,{**self.fixed,"Home Score":"13"}],[self.row])
        self.assertEqual(r["decision"],{"unresolved":1})
    def test_disagreeing_repair_versions_excluded(self):
        r=analyze([self.base],[{**self.fixed,"Home Score":"13"}],[self.fixed],[self.row])
        self.assertEqual(r["repair_pair_disagreements"],1)
    def test_changed_line_excluded(self):
        r=analyze([self.base],[self.base],[{**self.fixed,"Away Line":"4"}],[self.row])
        self.assertEqual(r["final_status"],{"line_mismatch":1})
    def test_previously_covered_omitted(self):
        r=analyze([self.fixed],[self.fixed],[self.fixed],[self.row])
        self.assertEqual(r["selected_records"],0)

