import unittest
import csv
import tempfile
from pathlib import Path
from gambling.betsheets.ncaafb.spplus_descriptive import attach_published
from gambling.betsheets.ncaafb_daily import render_ledger
from gambling.betsheets.chat_display import project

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

    def test_moneyline_research_estimate_keeps_certified_ev_empty(self):
        home = dict(self.row, market="Moneyline", side="Home", odds="-110",
                    selection="Indiana", model_version="EXISTING-W8PLUS-ML-UNCHANGED",
                    tier="Research only", full_kelly="", adjusted_kelly="",
                    production="NO", period="Full Game")
        away = dict(home, side="Away", odds="+200")
        result = attach_published([home, away], [self.source])
        self.assertAlmostEqual(result[0]["published_spplus_ml_ev_research"], .62 * 100 / 110 - .38)
        self.assertAlmostEqual(result[1]["published_spplus_ml_ev_research"], .38 * 2 - .62)
        for row in result:
            self.assertEqual(row["published_spplus_ml_ev_status"], "RETROSPECTIVE_UNVERIFIED")
            self.assertEqual(row["baseline_ev"], "")
            self.assertEqual(row["ev"], "-.02")

    def test_moneyline_estimate_requires_valid_price_and_side(self):
        rows = [dict(self.row, market="Moneyline", side="Home", odds="-99"),
                dict(self.row, market="Moneyline", side="Over", odds="-110"),
                dict(self.row, market="Spread", side="Home", odds="-110")]
        result = attach_published(rows, [self.source])
        self.assertTrue(all(r["published_spplus_ml_ev_research"] is None for r in result))

    def test_research_estimate_reaches_complete_export_and_coverage(self):
        home = dict(self.row, market="Moneyline", side="Home", odds="-110",
                    selection="Indiana", model_version="EXISTING-W8PLUS-ML-UNCHANGED",
                    tier="Research only", full_kelly="", adjusted_kelly="",
                    production="NO", period="Full Game")
        rows = attach_published([home], [self.source])
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / "all.csv"
            with path.open("w", newline="", encoding="utf-8") as f:
                writer = csv.DictWriter(f, fieldnames=list(rows[0]))
                writer.writeheader()
                writer.writerows(rows)
            chat, export, receipt = render_ledger(path)
        self.assertAlmostEqual(export["rows"][0]["published_spplus_ml_ev_research"],
                               .62 * 100 / 110 - .38)
        all_view = project(export["rows"], "NCAAFB", positive_only=False)
        self.assertEqual(all_view["rows"][0]["_metadata"]["published_spplus_ml_ev_status"],
                         "RETROSPECTIVE_UNVERIFIED")
        self.assertEqual(receipt["numerical_coverage"]["overall"]["published_spplus_ml_ev_research"]["populated"], 1)
