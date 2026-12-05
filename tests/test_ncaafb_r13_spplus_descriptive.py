import unittest
from gambling.betsheets.ncaafb.spplus_descriptive import attach_published

class PublishedTests(unittest.TestCase):
    def setUp(self):
        self.row = dict(matchup="UCLA @ Indiana", tip="2026-12-05 19:00 CT",
                        ev="-.02", baseline_ev="", production="NO")
        self.source = dict(team1="Indiana", team2="UCLA", winner="Indiana",
                           kickoff="2026-12-05T20:00:00-05:00",
                           winner_probability=.62, margin=4.9, source_reference="fixture")
    def test_match_preserves_original_fields(self):
        out, = attach_published([self.row], [self.source])
        self.assertEqual({k:out[k] for k in self.row}, self.row)
        self.assertEqual(out["published_spplus_board_second_probability"], .62)
        self.assertEqual(out["published_spplus_board_second_margin"], 4.9)
        self.assertEqual(out["published_spplus_status"], "NORMALIZED_UNVERIFIED")
    def test_no_source(self):
        out, = attach_published([self.row])
        self.assertEqual(out["published_spplus_status"], "NO_PUBLISHED_MATCH")
        self.assertIsNone(out["published_spplus_board_second_probability"])
    def test_duplicate_rejected(self):
        out, = attach_published([self.row], [self.source, self.source])
        self.assertEqual(out["published_spplus_status"], "AMBIGUOUS_PUBLISHED_MATCH")
        self.assertIsNone(out["published_spplus_board_second_margin"])
    def test_invalid_or_wrong_time_nonblocking(self):
        for changes in ({"kickoff":"2026-12-05T21:00:00-05:00"},
                        {"winner_probability":float("nan")}, {"source_reference":None}):
            out, = attach_published([self.row], [dict(self.source, **changes)])
            self.assertEqual(out["published_spplus_status"], "NO_PUBLISHED_MATCH")
    def test_invalid_ledger_identity_nonblocking(self):
        out, = attach_published([dict(self.row, tip="unknown")], [self.source])
        self.assertEqual(out["published_spplus_status"], "INVALID_LEDGER_IDENTITY")
        self.assertEqual(out["ev"], "-.02")
