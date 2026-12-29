import unittest
from scripts.research.ncaafb_remaining_forecasts import select_event
class EventTests(unittest.TestCase):
    def setUp(self):
        self.r={"game_id":"1","away_points":"10","home_points":"14","completed":"true","start_date":"2024-12-01T01:00:00Z"}
    def test_chicago_date_conversion(self):
        self.assertEqual(select_event([self.r],{"11/30/2024"})[0],"source_pool_linked")
    def test_conflicting_original_date_rejected(self):
        self.assertEqual(select_event([self.r],{"11/29/2024"})[0],"date_conflict")
    def test_rematch_rejected(self):
        self.assertEqual(select_event([self.r,{**self.r,"game_id":"2"}],{""})[0],"ambiguous_event")
    def test_nonfinal_rejected(self):
        self.assertEqual(select_event([{**self.r,"completed":"false"}],{""})[0],"not_final")
    def test_inconsistent_score_rejected(self):
        self.assertEqual(select_event([self.r,{**self.r,"away_points":"11"}],{""})[0],"conflicting_event")
    def test_invalid_score_rejected(self):
        self.assertEqual(select_event([{**self.r,"away_points":"-1"}],{""})[0],"invalid_score")

