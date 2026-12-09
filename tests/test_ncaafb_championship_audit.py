import importlib.util
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).parents[1] / "scripts/research/ncaafb_championship_audit.py"
spec = importlib.util.spec_from_file_location("championship_audit", SCRIPT)
audit = importlib.util.module_from_spec(spec)
spec.loader.exec_module(audit)


class ClassificationTests(unittest.TestCase):
    def row(self, **kw):
        base = {"home_division": "fbs", "away_division": "fbs", "notes": "", "season_type": "regular", "week": "14"}
        return base | kw

    def test_championship_note_wins_over_regular_tag_and_week(self):
        self.assertEqual(audit.classify(self.row(notes="ACC Championship")), "CONFERENCE_CHAMPIONSHIP")

    def test_week_does_not_make_championship(self):
        self.assertEqual(audit.classify(self.row()), "REGULAR_NON_CHAMPIONSHIP")

    def test_cfp_before_generic_championship(self):
        self.assertEqual(audit.classify(self.row(notes="College Football Playoff National Championship")), "CFP")

    def test_bowl_may_be_postseason_week_one(self):
        self.assertEqual(audit.classify(self.row(week="1", season_type="postseason", notes="Rose Bowl")), "BOWL_NON_CFP")

    def test_unknown_championship_is_not_assigned_conference(self):
        self.assertEqual(audit.classify(self.row(notes="Championship")), "UNRESOLVED_CHAMPIONSHIP")

    def test_non_fbs_pair_excluded(self):
        self.assertEqual(audit.classify(self.row(away_division="fcs", notes="SEC Championship")), "OUTSIDE_FBS_V_FBS")

    def test_missing_or_duplicate_ids_rejected(self):
        with self.assertRaises(ValueError): audit.unique_index([{"game_id": ""}], "x")
        with self.assertRaises(ValueError): audit.unique_index([{"game_id": "1"}, {"game_id": "1"}], "x")


if __name__ == "__main__":
    unittest.main()
