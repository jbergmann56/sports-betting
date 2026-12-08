"""Offline daily pipeline integration tests; synthetic fixture only."""
import csv
import hashlib
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from gambling.betsheets import ncaafb_daily as daily

class DailyTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        base = dict(date="2026-12-04", tip="2026-12-04 19:00 CT",
                    market="Spread", selection="Test Team", line="16.5",
                    model_version="NCAAFB-KEYAWARE-COHERENT-SLOPE-MLE-SHADOW-v3-20261119",
                    tier="Research only", ev=".0175", full_kelly=".0197",
                    adjusted_kelly="", cash_pnl="", cash_pnl_per_bet="",
                    production="NO", period="Full Game", baseline_status="NO_FORECAST_MATCH")
        self.rows = [base, dict(base, ev="-.01", selection="Opponent", line="-16.5"),
                     dict(base, ev="", selection="Unpriced")]

    def write(self, path):
        with path.open("w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=list(self.rows[0]))
            w.writeheader()
            w.writerows(self.rows)

    def test_numerical_coverage_distinguishes_zero_missing_and_invalid(self):
        rows = [
            {"Model": "Champion", "EV": 0, "Full Kelly": 0,
             "conditional_ev": "", "published_spplus_board_second_probability": .5},
            {"Model": "Champion", "EV": None, "Full Kelly": None,
             "conditional_ev": ".02"},
            {"Model": "Shadow V3", "EV": "-.01", "Baseline EV": "nan",
             "Adj. Kelly": False},
        ]
        before = [dict(row) for row in rows]
        coverage = daily.numerical_coverage(rows)
        self.assertEqual(coverage["overall"]["internal_ev"],
                         {"populated": 2, "total": 3, "missing": 1, "invalid": 0})
        self.assertEqual(coverage["overall"]["baseline_ev"],
                         {"populated": 0, "total": 3, "missing": 2, "invalid": 1})
        self.assertEqual(coverage["overall"]["adjusted_kelly"]["invalid"], 1)
        self.assertEqual(coverage["overall"]["conditional_ev"]["populated"], 1)
        self.assertEqual(coverage["overall"]["published_spplus_probability"]["populated"], 1)
        self.assertEqual(coverage["by_model"]["Champion"]["full_kelly"]["populated"], 1)
        self.assertEqual(coverage["overall"]["historical_cash_pnl"]["missing"], 3)
        self.assertEqual(rows, before)
        self.assertEqual(daily.numerical_coverage([])["overall"]["internal_ev"]["total"], 0)

    def test_render_preserves_ledger(self):
        p = self.root / "all.csv"
        self.write(p)
        before = p.read_bytes()
        chat, export, receipt = daily.render_ledger(p)
        self.assertEqual(receipt["input_records"], 3)
        self.assertEqual(receipt["export_records"], 3)
        self.assertEqual(receipt["positive_records"], 1)
        self.assertEqual(receipt["numerical_coverage"]["overall"]["internal_ev"]["populated"], 2)
        self.assertEqual(receipt["numerical_coverage"]["overall"]["baseline_ev"]["missing"], 3)
        self.assertEqual(len(chat["rows"]), 1)
        self.assertEqual(receipt["ledger_sha256"], hashlib.sha256(before).hexdigest())
        self.assertEqual(p.read_bytes(), before)
        for source, rendered in zip(self.rows, export["rows"]):
            for k, v in source.items():
                field = {"tier": "model_tier", "ev": "model_ev",
                         "segment": "model_segment", "market": "model_market"}.get(k, k)
                self.assertEqual(rendered[field], v)
        self.assertIsNone(export["rows"][2]["EV"])
        self.assertIsNone(chat["rows"][0]["Hist. P&L"])

    def test_missing_adjusted_kelly_has_release_reason_in_complete_and_chat_exports(self):
        self.rows = [dict(self.rows[0], ev="", full_kelly="", adjusted_kelly="",
                          ev_null_reason="", full_kelly_null_reason="",
                          adjusted_kelly_null_reason="", status="MODEL_NOT_ELIGIBLE")]
        ledger = self.root / "adjusted-kelly-reason.csv"
        self.write(ledger)
        _, export, _ = daily.render_ledger(ledger)
        self.assertIsNone(export["rows"][0]["EV"])
        self.assertIsNone(export["rows"][0]["Full Kelly"])
        self.assertEqual(export["rows"][0]["ev_null_reason"], "MODEL_NOT_ELIGIBLE")
        self.assertEqual(export["rows"][0]["full_kelly_null_reason"], "MODEL_NOT_ELIGIBLE")
        self.assertIsNone(export["rows"][0]["Adj. Kelly"])
        self.assertEqual(export["rows"][0]["adjusted_kelly_null_reason"],
                         "NOT_SUPPLIED_BY_RELEASE")
        all_view = daily.project(export["rows"], "NCAAFB", positive_only=False)
        self.assertEqual(all_view["rows"][0]["_metadata"]["ev_null_reason"],
                         "MODEL_NOT_ELIGIBLE")
        self.assertEqual(all_view["rows"][0]["_metadata"]["full_kelly_null_reason"],
                         "MODEL_NOT_ELIGIBLE")
        self.assertEqual(all_view["rows"][0]["_metadata"]["adjusted_kelly_null_reason"],
                         "NOT_SUPPLIED_BY_RELEASE")

        self.rows = [dict(self.rows[0], adjusted_kelly=".02",
                          adjusted_kelly_null_reason="")]
        self.write(ledger)
        _, provided, _ = daily.render_ledger(ledger)
        self.assertEqual(provided["rows"][0]["Adj. Kelly"], .02)
        self.assertEqual(provided["rows"][0]["adjusted_kelly_null_reason"], "")

    def test_interactive_complete_view_shows_structural_segment(self):
        self.rows = [dict(self.rows[0], segment="", status="Original spread eligibility not met",
                          segment_null_reason="Original spread eligibility not met")]
        ledger = self.root / "segment-reason.csv"
        self.write(ledger)
        _, complete, _ = daily.render_ledger(ledger)
        self.assertIn("Segment", complete["columns"])
        self.assertIsNone(complete["rows"][0]["Segment"])
        self.assertEqual(complete["rows"][0]["segment_null_reason"],
                         "Original spread eligibility not met")
        interactive = daily.project(complete["rows"], "NCAAFB", positive_only=False)
        self.assertEqual(interactive["rows"][0]["_metadata"]["segment_null_reason"],
                         "Original spread eligibility not met")
        template = (Path(daily.__file__).with_name("ncaafb_interactive.html")
                    .read_text(encoding="utf-8"))
        self.assertIn("<th>Segment</th>", template)
        self.assertIn("cell(row.Segment", template)

    def test_interactive_has_side_by_side_model_and_conditional_ev_columns(self):
        template = (Path(daily.__file__).with_name("ncaafb_interactive.html")
                    .read_text(encoding="utf-8"))
        for column in ("Champion EV", "Champion Conditional EV", "Challenger EV",
                       "Challenger Conditional EV", "Shadow V3 EV",
                       "Shadow V3 Conditional EV", "Shared ML EV",
                       "Shared ML Conditional EV", "Shared PFPA EV",
                       "Shared PFPA Conditional EV", "Certified SP+ EV"):
            with self.subTest(column=column):
                self.assertIn(f"<th>{column}</th>", template)
        self.assertIn("meta.comparison_ev?.[key]", template)

    def test_comparisons_keep_negative_and_conditional_ev_at_exact_price(self):
        shared = dict(self.rows[0], matchup="Opponent @ Test Team", side="Home",
                      odds="-110", quote_source="manual snapshot A", conditional_ev="")
        self.rows = [
            shared,
            dict(shared, model_version="FROZEN-CONTINUOUS-v1-20261023",
                 ev="", conditional_ev="-.02"),
            dict(shared, model_version="NCAAFB-W8PLUS-SPREAD-PARTIAL-POOLING-V2-20261028",
                 ev="-.04"),
            dict(shared, model_version="FROZEN-CONTINUOUS-v1-20261023",
                 ev="-.09", quote_source="manual snapshot B"),
        ]
        ledger = self.root / "all.csv"
        self.write(ledger)
        chat, export, _ = daily.render_ledger(ledger)
        comparison = chat["rows"][0]["_metadata"]["comparison_ev"]
        self.assertEqual(comparison["Champion EV"], -.04)
        self.assertEqual(comparison["Challenger Conditional EV"], -.02)
        self.assertIsNone(comparison["Challenger EV"])
        self.assertIsNone(export["rows"][0]["Challenger EV"])
        self.assertEqual(export["rows"][1]["conditional_ev"], "-.02")
        self.assertEqual(export["rows"][-1]["Challenger EV"], -.09)

    def test_conditional_ev_labels_single_bet_kelly_diagnostic(self):
        conditional = dict(self.rows[0], line="17", ev="", conditional_ev=".012",
                           conditional_probability=".55", full_kelly=".013",
                           adjusted_kelly="0")
        self.rows = [conditional]
        ledger = self.root / "all.csv"
        self.write(ledger)
        chat, export, _ = daily.render_ledger(ledger)
        row = export["rows"][0]
        self.assertEqual(row["Full Kelly"], .013)
        self.assertEqual(row["Adj. Kelly"], 0)
        self.assertEqual(row["full_kelly"], ".013")
        self.assertEqual(row["adjusted_kelly"], "0")
        self.assertEqual(row["full_kelly_basis"], "CONDITIONAL_SINGLE_BET_DIAGNOSTIC")
        all_view = daily.project(export["rows"], "NCAAFB", positive_only=False)
        self.assertEqual(all_view["rows"][0]["_metadata"]["full_kelly_basis"],
                         "CONDITIONAL_SINGLE_BET_DIAGNOSTIC")

    def test_reject_production(self):
        self.rows[0]["production"] = "YES"
        p = self.root / "all.csv"
        self.write(p)
        with self.assertRaisesRegex(ValueError, "authority"):
            daily.render_ledger(p)

    def test_daily_output(self):
        out = self.root / "run"
        def fake_run(archive, **options):
            self.assertEqual(archive, "pinned.zip")
            self.assertEqual(options["output"], out)
            out.mkdir()
            self.write(out / "all.csv")
            return {"production": "NO", "status": "COMPLETE_RESEARCH_ONLY"}
        with patch.object(daily, "run", side_effect=fake_run):
            result = daily.build_daily("pinned.zip", output=out, standardized_xlsx=True)
        self.assertEqual(result["scoring"]["production"], "NO")
        for name in ("chat_display.json", "all_records_display.json", "complete_export.json", "presentation_receipt.json"):
            self.assertTrue((out / name).is_file())
        self.assertEqual(json.loads((out / "presentation_receipt.json").read_text()),
                         result["presentation"])
        self.assertEqual(len(json.loads((out / "complete_export.json").read_text())["rows"]), 3)
        self.assertEqual(len(json.loads((out / "chat_display.json").read_text())["rows"]), 1)
        all_display = json.loads((out / "all_records_display.json").read_text())
        self.assertEqual(len(all_display["rows"]), 3)
        self.assertEqual([r["EV"] for r in all_display["rows"]], [.0175, -.01, None])

        html = (out / "chat_display.html").read_text(encoding="utf-8")
        embedded = html.split('type="application/json">', 1)[1].split("</script>", 1)[0]
        self.assertEqual(json.loads(embedded), all_display)
        self.assertIn('<table aria-label="NCAAFB model records">', html)
        self.assertIn("['Positive EV', 'All records'], 'Positive EV'", html)
        self.assertNotIn("document.createElement('article')", html)
        all_html = (out / "all_records_display.html").read_text(encoding="utf-8")
        all_embedded = all_html.split('type="application/json">', 1)[1].split("</script>", 1)[0]
        self.assertEqual(json.loads(all_embedded), all_display)
        self.assertIn("All records", all_html)
        self.assertIn("['Positive EV', 'All records'], 'All records'", all_html)

        from openpyxl import load_workbook

        wb = load_workbook(out / "standardized_betsheet.xlsx")
        self.addCleanup(wb.close)
        complete = list(wb["All records"].values)
        positive = list(wb["Positive EV"].values)
        ev = complete[0].index("EV")
        self.assertEqual([r[ev] for r in complete[1:]], [.0175, -.01, None])
        self.assertEqual(positive, complete[:2])
        self.assertEqual(complete[1][0], "2026-12-04 19:00 CT")

    def test_interactive_json_preserves_script_like_source_text(self):
        self.rows[0]["selection"] = "Test </script> <Team>"
        out = self.root / "escaped"
        def fake_run(archive, **options):
            out.mkdir()
            self.write(out / "all.csv")
            return {"production": "NO", "status": "COMPLETE_RESEARCH_ONLY"}
        with patch.object(daily, "run", side_effect=fake_run):
            daily.build_daily("pinned.zip", output=out)
        html = (out / "chat_display.html").read_text(encoding="utf-8")
        embedded = html.split('type="application/json">', 1)[1].split("</script>", 1)[0]
        data = json.loads(embedded)
        self.assertEqual(data, json.loads((out / "all_records_display.json").read_text()))
        self.assertIn("Test </script> <Team>", data["rows"][0]["Bet"])
        self.assertNotIn("<", embedded)

    def test_manual_intake_preserves_inputs_and_delivers_outputs(self):
        day = "2026-12-04"
        text = "7:00 PM\n+3\n-110\n-3\n-110\n+125\n-145\no 45\nEVEN\nu 45\n-120\nAway\nHome"
        out = self.root / "manual"
        intake = out.with_name(out.name + ".intake")
        def fake_run(archive, **options):
            self.assertEqual(archive, "pinned.zip")
            self.assertEqual(options["day"], day)
            self.assertEqual(options["board"], intake / "board.csv")
            self.assertEqual(options["output"], out)
            self.assertEqual(options["week"], 14)
            with options["board"].open(newline="", encoding="utf-8") as f:
                board, = list(csv.DictReader(f))
            self.assertEqual(board["away"], "Away")
            self.assertEqual(board["over_odds"], "100")
            out.mkdir()
            self.write(out / "all.csv")
            return {"production": "NO", "status": "COMPLETE_RESEARCH_ONLY"}
        with patch.object(daily, "run", side_effect=fake_run) as run:
            result = daily.build_from_paste("pinned.zip", text, day=day, output=out,
                                           week=14, standardized_xlsx=True)
            run.assert_called_once()
        self.assertEqual((intake / "paste.txt").read_bytes(), text.encode("utf-8"))
        receipt = json.loads((intake / "intake_receipt.json").read_text())
        self.assertEqual(receipt, result["intake"])
        self.assertEqual(receipt["paste_sha256"], hashlib.sha256(text.encode("utf-8")).hexdigest())
        self.assertEqual(receipt["board_sha256"], hashlib.sha256((intake / "board.csv").read_bytes()).hexdigest())
        self.assertEqual(receipt["production"], "NO")
        self.assertEqual(result["presentation"]["input_records"], 3)
        for filename in ("chat_display.json", "complete_export.json", "presentation_receipt.json",
                         "chat_display.html", "standardized_betsheet.xlsx"):
            self.assertTrue((out / filename).is_file())
        with patch.object(daily, "run") as run:
            with self.assertRaises(FileExistsError):
                daily.build_from_paste("pinned.zip", text, day=day, output=out)
            run.assert_not_called()
        self.assertEqual((intake / "paste.txt").read_bytes(), text.encode("utf-8"))

    def test_manual_intake_rejects_existing_intake_and_board_override(self):
        text = "7:00 PM\n+3\n-110\n-3\n-110\n+125\n-145\no 45\nEVEN\nu 45\n-120\nAway\nHome"
        out = self.root / "manual"
        with patch.object(daily, "run") as run:
            with self.assertRaisesRegex(ValueError, "override"):
                daily.build_from_paste("pinned.zip", text, day="2026-12-04", output=out, board="wrong.csv")
            self.assertFalse(out.with_name(out.name + ".intake").exists())
            out.with_name(out.name + ".intake").mkdir()
            with self.assertRaises(FileExistsError):
                daily.build_from_paste("pinned.zip", text, day="2026-12-04", output=out)
            run.assert_not_called()

    def test_manual_intake_invalid_board_creates_no_artifacts(self):
        out = self.root / "invalid"
        with patch.object(daily, "run") as run:
            with self.assertRaises(ValueError):
                daily.build_from_paste("pinned.zip", "incomplete", day="2026-12-04", output=out)
            run.assert_not_called()
        self.assertFalse(out.exists())
        self.assertFalse(out.with_name(out.name + ".intake").exists())
