import csv
import hashlib
import tempfile
import unittest
from pathlib import Path
from gambling.betsheets.nfl.nfelo_provisional import compare

class ProvisionalTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.path = Path(tmp.name) / "forecast.csv"
        self.commit = "a" * 40
        self.f = dict(game_key="2026_13_A_B", away_team="A", home_team="B",
                      source_commit=self.commit, cohort="PROSPECTIVE_CAPTURE",
                      home_score="", away_score="", start_utc="2026-11-30T18:00:00Z",
                      forecast_observed_utc="2026-11-30T16:00:00Z",
                      home_line_close="-3", nfelo_home_probability_close=".65",
                      nfelo_home_cover_prob_close=".5", nfelo_home_push_prob_close=".1",
                      nfelo_home_loss_prob_close=".4", nfelo_away_cover_prob_close=".4",
                      nfelo_away_push_prob_close=".1", nfelo_away_loss_prob_close=".5")
        self.q = dict(game_key=self.f["game_key"], event_id="1", market="Spread",
                      side="Home", bet="B -3", line="-3", odds="-100",
                      tip_ct="2026-11-30 12:00 CT", nfelo_ev=None)
    def run_case(self, q=None, f=None, **kwargs):
        f = self.f if f is None else f
        with self.path.open("w", newline="") as out:
            w = csv.DictWriter(out, fieldnames=list(f))
            w.writeheader()
            w.writerow(f)
        opts = dict(forecast_sha256=hashlib.sha256(self.path.read_bytes()).hexdigest(),
                    approved_commit=self.commit, cutoff="2026-11-30T17:00:00Z",
                    max_age_seconds=3600)
        opts.update(kwargs)
        return compare([self.q if q is None else q], self.path, **opts)[0]
    def test_spread(self):
        r = self.run_case()
        self.assertAlmostEqual(r["nfelo_provisional_ev"], .1)
        self.assertIsNone(r["nfelo_ev"])
        self.assertIsNone(r["nfelo_provisional_binary_ml_ev"])
        self.assertNotIn("quote_observed_utc", r)
        self.assertNotIn("nfelo_provisional_ev", self.q)
    def test_away(self):
        r = self.run_case(q=dict(self.q, side="Away", bet="A +3", line="3"))
        self.assertAlmostEqual(r["nfelo_provisional_ev"], -.1)
    def test_moneyline(self):
        r = self.run_case(q=dict(self.q, market="Moneyline", bet="B ML", line=""))
        self.assertAlmostEqual(r["nfelo_provisional_binary_ml_ev"], .3)
        self.assertIsNone(r["nfelo_provisional_ev"])
    def test_total(self):
        self.assertEqual(self.run_case(q=dict(self.q, market="Total"))["nfelo_provisional_status"], "UNSUPPORTED_TOTAL")
    def test_stale(self):
        self.assertEqual(self.run_case(max_age_seconds=3599)["nfelo_provisional_status"], "STALE_FORECAST")
    def test_future_forecast(self):
        self.assertEqual(self.run_case(cutoff="2026-11-30T15:59:59Z")["nfelo_provisional_status"], "INVALID_COMPARISON_CHRONOLOGY")
    def test_kickoff(self):
        self.assertEqual(self.run_case(cutoff="2026-11-30T18:00:00Z")["nfelo_provisional_status"], "INVALID_COMPARISON_CHRONOLOGY")
    def test_kickoff_mismatch(self):
        self.assertEqual(self.run_case(f=dict(self.f, start_utc="2026-11-30T19:00:00Z"))["nfelo_provisional_status"], "KICKOFF_MISMATCH")
    def test_line_mismatch(self):
        self.assertEqual(self.run_case(q=dict(self.q, bet="B -4", line="-4"))["nfelo_provisional_status"], "HANDICAP_MISMATCH")
    def test_side_mismatch(self):
        self.assertEqual(self.run_case(q=dict(self.q, bet="A -3"))["nfelo_provisional_status"], "SELECTION_SIDE_MISMATCH")
    def test_bad_commit(self):
        self.assertEqual(self.run_case(approved_commit="b"*40)["nfelo_provisional_status"], "UNAPPROVED_SOURCE_COMMIT")
    def test_bad_hash(self):
        with self.assertRaisesRegex(ValueError, "UNAPPROVED_INPUT_HASH"):
            self.run_case(forecast_sha256="b"*64)
    def test_no_game(self):
        self.assertEqual(self.run_case(q=dict(self.q, game_key="2026_13_C_D"))["nfelo_provisional_status"], "NO_MATCHING_FORECAST")
    def test_half_point_push(self):
        self.assertEqual(self.run_case(f=dict(self.f, home_line_close="-3.5"))["nfelo_provisional_status"], "HALF_POINT_PUSH_NONZERO")
    def test_age_policy(self):
        with self.assertRaises(ValueError):
            self.run_case(max_age_seconds=0)
    def test_retrospective(self):
        self.assertEqual(self.run_case(f=dict(self.f, cohort="RETROSPECTIVE"))["nfelo_provisional_status"], "NOT_PROSPECTIVE_FORECAST")

if __name__ == "__main__":
    unittest.main()
