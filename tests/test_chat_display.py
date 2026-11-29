"""Regression tests for the shared display contract and NCAAFB paper references."""
import unittest
from gambling.betsheets.chat_display import project, excel_rows
from gambling.betsheets.ncaafb_display_adapter import translate

SHADOW = "NCAAFB-KEYAWARE-COHERENT-SLOPE-MLE-SHADOW-v3-20261119"
CHALLENGER = "FROZEN-CONTINUOUS-v1-20261023"
COLUMNS = ["Time CT","Bet","Model","Tier","EV","Full Kelly","Adj. Kelly","Hist. P&L","$/Bet"]

def fixture(**changes):
    row = dict(date="2026-12-04", tip="2026-12-04 19:00 CT",
               market="Spread", selection="Test Team", line="16.5",
               model_version=SHADOW, tier="Research only", ev=".0175",
               full_kelly=".0197", adjusted_kelly="", cash_pnl="",
               cash_pnl_per_bet="", production="NO", period="Full Game")
    row.update(changes)
    return row

class DisplayTests(unittest.TestCase):
    def test_columns(self):
        row = translate(fixture())
        self.assertEqual(project([row], "NBA")["columns"], COLUMNS)
        self.assertEqual(project([row], "NCAAFB")["columns"], COLUMNS + ["Paper P&L"])

    def test_paper_values(self):
        self.assertAlmostEqual(translate(fixture())["Paper P&L"], 3.3577807056067925)
        r = translate(fixture(model_version=CHALLENGER, tier="B provisional"))
        self.assertAlmostEqual(r["Paper P&L"], -0.1304347826086957)
        self.assertEqual(r["paper_reference_bets"], 2)
        self.assertIn("not exact postseason", r["paper_reference_coverage"])

    def test_ineligible_paper(self):
        for change in (dict(ev="0"), dict(ev=""), dict(ev="-.1"),
                       dict(date="2026-11-21"), dict(market="Moneyline"),
                       dict(model_version="unknown"),
                       dict(model_version=CHALLENGER, tier="Pass")):
            with self.subTest(change=change):
                self.assertIsNone(translate(fixture(**change))["Paper P&L"])

    def test_cash_separation(self):
        r = translate(fixture(cash_pnl="100", cash_pnl_per_bet="10"))
        self.assertIsNone(r["Hist. P&L"])
        self.assertIsNone(r["$/Bet"])
        self.assertIsNone(r["Adj. Kelly"])
        self.assertEqual(r["cash_pnl"], "100")

    def test_filters_and_reset(self):
        rows = [translate(fixture()), translate(fixture(model_version=CHALLENGER,
                    tier="B provisional")), translate(fixture(ev="0"))]
        self.assertEqual(project(rows,"NCAAFB")["visible_records"], 2)
        self.assertEqual(project(rows,"NCAAFB",filters={"Model":"Shadow V3"})["visible_records"],1)
        self.assertEqual(project(rows,"NCAAFB",filters={"Market":"Moneyline"})["visible_records"],0)
        self.assertTrue(project(rows,"NCAAFB")["reset_filters"])

    def test_sort(self):
        rows = [translate(fixture(ev=".01")),translate(fixture(ev=".02"))]
        self.assertEqual(project(rows,"NCAAFB",sort="EV")["rows"][0]["EV"],.02)
        self.assertEqual(rows[0]["Time CT"],"2026-12-04T19:00:00-06:00")

    def test_complete_export(self):
        source = fixture(ev="-.1")
        cols, rows = excel_rows([translate(source)],"NCAAFB")
        self.assertEqual(cols[:10], COLUMNS + ["Paper P&L"])
        self.assertEqual(len(rows),1)
        for k,v in source.items():
            self.assertEqual(rows[0][k],v)

if __name__ == "__main__":
    unittest.main()
