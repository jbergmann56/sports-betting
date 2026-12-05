import unittest
from gambling.betsheets.ncaafb.spplus_normalize import normalize

class NormalizeTests(unittest.TestCase):
    def setUp(self):
        self.source = dict(team1="Indiana", team2="UCLA", winner="Indiana",
                           kickoff="2026-12-05T20:00:00-05:00",
                           winner_probability=.62, margin=4.9,
                           source_reference="fixture")
        self.target = dict(away="UCLA", home="Indiana", game_id="fixture-1",
                           kickoff="2026-12-05T19:00:00-06:00")
    def test_reversed_source_order(self):
        r = normalize(self.source, self.target)
        self.assertEqual(r["board_second_win_probability"], .62)
        self.assertEqual(r["board_second_projected_margin"], 4.9)
        self.assertEqual(r["orientation"], "board_second")
    def test_reverse_board_orientation(self):
        r = normalize(self.source, dict(self.target, away="Indiana", home="UCLA"))
        self.assertAlmostEqual(r["board_second_win_probability"], .38)
        self.assertEqual(r["board_second_projected_margin"], -4.9)
    def test_alias(self):
        r = normalize(dict(self.source, team1="IND", winner="IND"), self.target,
                      {"ind": "indiana"})
        self.assertEqual(r["board_second_win_probability"], .62)
    def test_provenance_not_inferred(self):
        r = normalize(dict(self.source, forecast_observed_utc="2026-12-01T12:00:00Z"),
                      dict(self.target, quote_observed_utc="2026-12-05T12:00:00Z"))
        self.assertFalse(r["import_authorized"])
        self.assertFalse(r["forecast_observation_verified"])
        self.assertFalse(r["quote_observation_verified"])
        self.assertEqual(r["status"], "NORMALIZED_UNVERIFIED")
        self.assertEqual(r["source_reference"], "fixture")
        self.assertEqual(r["forecast_observed_utc"], "2026-12-01T12:00:00Z")
    def test_missing_timestamps_remain_null(self):
        r = normalize(self.source, self.target)
        self.assertIsNone(r["forecast_observed_utc"])
        self.assertIsNone(r["quote_observed_utc"])
    def test_mismatch_rejected(self):
        for changes in ({"team1":"Other"}, {"winner":"Other"},
                        {"kickoff":"2026-12-05T21:00:00-05:00"},
                        {"kickoff":"2026-12-05T20:00:00"}):
            with self.subTest(changes=changes), self.assertRaises(ValueError):
                normalize(dict(self.source, **changes), self.target)
    def test_invalid_numbers(self):
        for changes in ({"winner_probability":.49}, {"winner_probability":1.1},
                        {"winner_probability":True}, {"margin":-1},
                        {"margin":float("nan")}, {"margin":float("inf")}):
            with self.subTest(changes=changes), self.assertRaises(ValueError):
                normalize(dict(self.source, **changes), self.target)
    def test_even_forecast(self):
        r = normalize(dict(self.source, winner_probability=.5, margin=0), self.target)
        self.assertEqual(r["board_second_win_probability"], .5)
        self.assertEqual(r["board_second_projected_margin"], 0)
