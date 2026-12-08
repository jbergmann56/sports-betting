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
        self.assertEqual(project([row], "NCAAFB")["columns"], COLUMNS + ["Segment", "Paper P&L"])

    def test_segment_is_visible_and_missing_reason_is_preserved(self):
        missing = translate(fixture(segment="", status="Original spread eligibility not met"))
        view = project([missing], "NCAAFB", positive_only=False)
        self.assertIsNone(view["rows"][0]["Segment"])
        self.assertEqual(view["rows"][0]["_metadata"]["segment_null_reason"],
                         "Original spread eligibility not met")
        self.assertIn("segment_null_reason", view["rows"][0]["_metadata"])

        present = translate(fixture(segment="Moderate"))
        projected = project([present], "NCAAFB", positive_only=False)["rows"][0]
        self.assertEqual(projected["Segment"], "Moderate")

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
        self.assertEqual(project(rows, "NCAAFB")["rows"][0]["EV"], .02)
        self.assertEqual(rows[0]["Time CT"],"2026-12-04T19:00:00-06:00")

    def test_complete_export(self):
        source = fixture(ev="-.1")
        cols, rows = excel_rows([translate(source)],"NCAAFB")
        self.assertEqual(cols[:11], COLUMNS + ["Segment", "Paper P&L"])
        self.assertEqual(len(rows),1)
        self.assertEqual(len(cols), len({column.casefold() for column in cols}))
        for source_field, export_field in (("tier", "model_tier"), ("ev", "model_ev"),
                                           ("segment", "model_segment"), ("market", "model_market")):
            self.assertIn(export_field, cols)
            self.assertEqual(rows[0][export_field], translate(source).get(source_field))
        self.assertEqual(rows[0]["EV"], -.1)
        self.assertEqual(project(rows, "NCAAFB", positive_only=False)["rows"][0]["Segment"], None)


    def test_metadata_provenance(self):
        source = translate(fixture())
        row = project([source], "NCAAFB")["rows"][0]
        for key in ("model_version", "production", "paper_reference_cohort",
                    "paper_reference_bets", "paper_reference_units",
                    "paper_reference_source", "paper_reference_coverage"):
            self.assertEqual(row["_metadata"][key], source[key])
        self.assertEqual(row["_metadata"]["production"], "NO")

    def test_consumer_contract(self):
        data = project([translate(fixture())], "NCAAFB")
        self.assertEqual(data["presentation_version"], 1)
        self.assertEqual(data["default_sort"], "EV")
        self.assertEqual(data["numeric_sort_direction"], "descending")
        self.assertEqual(data["missing_sort_position"], "last")
        self.assertEqual(data["field_units"]["EV"], "fraction")
        self.assertEqual(data["field_units"]["Hist. P&L"], "USD")
        self.assertEqual(data["field_units"]["Paper P&L"], "stake_units")

    def test_all_numeric_sort_options(self):
        fields = ("EV", "Full Kelly", "Adj. Kelly", "Hist. P&L", "$/Bet", "Paper P&L")
        for field in fields:
            with self.subTest(field=field):
                values = (.01, .02, .03) if field == "EV" else (-.1, 0, None)
                rows = [dict(translate(fixture()), **{field: v}) for v in values]
                expected = [.03, .02, .01] if field == "EV" else [0, -.1, None]
                actual = project(rows, "NCAAFB", sort=field)["rows"]
                self.assertEqual([r[field] for r in actual], expected)

    def test_combined_filters_and_reset(self):
        rows = [translate(fixture()), translate(fixture(model_version=CHALLENGER,
                    tier="B provisional")), translate(fixture(ev="0"))]
        data = project(rows, "NCAAFB", filters={"Model":"Challenger",
                       "Tier":"B provisional", "Market":"Spread"})
        self.assertEqual(data["visible_records"], 1)
        self.assertEqual(data["eligible_records"], 2)
        self.assertEqual(data["filters"]["Model"], ["Challenger", "Shadow V3"])
        self.assertEqual(project(rows, "NCAAFB")["visible_records"], 2)

    def test_chat_export_parity(self):
        rows = [translate(fixture()), translate(fixture(ev="-.1"))]
        chat = project(rows, "NCAAFB")
        columns, export = excel_rows(rows, "NCAAFB")
        self.assertEqual(columns[:11], chat["columns"])
        self.assertEqual(len(export), 2)
        self.assertEqual(len(chat["rows"]), 1)
        for field in chat["columns"]:
            self.assertEqual(chat["rows"][0][field], export[0][field])

    def test_empty_positive_view(self):
        data = project([translate(fixture(ev="0"))], "NCAAFB")
        self.assertEqual(data["rows"], [])
        self.assertEqual(data["total_records"], 1)
        self.assertEqual(data["eligible_records"], 0)
        self.assertEqual(data["filters"], {"Model": [], "Market": [], "Tier": []})


    def test_baseline_metadata(self):
        source = translate(fixture(baseline_ev=".025", baseline_point_edge="0",
            baseline_probability=".55", baseline_status="TEST_FIXTURE",
            baseline_id="SP+", baseline_forecast_id="fixture",
            baseline_source_url="https://example.com/fixture",
            baseline_observed_utc="2026-12-04T12:00:00Z"))
        row = project([source], "NCAAFB")["rows"][0]
        meta = row["_metadata"]
        for key in ("baseline_id", "baseline_forecast_id", "baseline_status",
                    "baseline_source_url", "baseline_observed_utc"):
            self.assertEqual(meta[key], source[key])
        self.assertEqual(meta["baseline_ev"], .025)
        self.assertEqual(meta["baseline_point_edge"], 0)
        self.assertEqual(meta["baseline_probability"], .55)

    def test_baseline_missing_not_zero(self):
        row = project([translate(fixture(baseline_status="NO_FORECAST_MATCH",
                    baseline_ev="", baseline_point_edge="", baseline_probability=""))],
                    "NCAAFB")["rows"][0]
        self.assertEqual(row["_metadata"]["baseline_status"], "NO_FORECAST_MATCH")
        for key in ("baseline_ev", "baseline_point_edge", "baseline_probability"):
            self.assertIsNone(row["_metadata"][key])

    def test_side_by_side_model_ev_keeps_negative_zero_and_missing(self):
        row = translate(fixture(
            **{"Champion EV": "-.025", "Champion Conditional EV": "0",
               "Challenger EV": "", "status_reason": "NOT_ELIGIBLE"}))
        meta = project([row], "NCAAFB")["rows"][0]["_metadata"]
        self.assertEqual(meta["comparison_ev"]["Champion EV"], -.025)
        self.assertEqual(meta["comparison_ev"]["Champion Conditional EV"], 0)
        self.assertIsNone(meta["comparison_ev"]["Challenger EV"])
        self.assertEqual(meta["comparison_ev_null_reason"]["Challenger EV"],
                         "NOT_ELIGIBLE")
        self.assertIsNone(meta["comparison_ev_null_reason"]["Champion EV"])

if __name__ == "__main__":
    unittest.main()
