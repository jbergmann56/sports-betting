import unittest
from scripts.research.ncaafb_multiseason_labels import audit

class LabelTests(unittest.TestCase):
    def setUp(self):
        self.source = dict(year="2022",week="8",Away="A",Home="B",
            **{"Away Line":"3","Away Score":"10","Home Score":"13","Away SWin":"1"})
        self.forecast = {"game_key":"2022|8|A|B","side":"Away","Away Line":"3","prob":".6","return":"1"}
    def test_push_and_duplicate(self):
        r=audit([self.source],[self.forecast,self.forecast])
        self.assertEqual(r["matrix"]["1->0"],1)
        self.assertEqual(r["counts"]["exact_repeats_removed"],1)
    def test_conflict_is_excluded(self):
        other={**self.source,"Home Score":"14"}
        r=audit([self.source,other],[self.forecast])
        self.assertEqual(r["counts"]["conflicting_scores"],1)
        self.assertEqual(sum(r["matrix"].values()),0)
    def test_missing_score_is_excluded(self):
        r=audit([{**self.source,"Away Score":""}],[self.forecast])
        self.assertEqual(r["counts"]["missing_scores"],1)
    def test_wrong_line_is_excluded(self):
        r=audit([self.source],[{**self.forecast,"Away Line":"4"}])
        self.assertEqual(r["counts"]["line_mismatch"],1)
    def test_home_orientation(self):
        r=audit([{**self.source,"Home Score":"14"}],[{**self.forecast,"side":"Home"}])
        self.assertEqual(r["matrix"]["1->1"],1)

