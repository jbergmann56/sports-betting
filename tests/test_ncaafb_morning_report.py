"""Primary view and archive integrity checks. No capture, scoring changes or task edits."""
import json
import os
import shutil
from argparse import Namespace
from importlib.util import find_spec
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from gambling import cli
from gambling.config import Paths


HAS_MODELS = bool(find_spec("numpy") and find_spec("scipy"))
if HAS_MODELS:
    from gambling.betsheets.ncaafb import bowls, morning_phases as daily, morning_report as report


class PrimaryCommand(unittest.TestCase):
    def test_no_board_has_no_positive_count(self):
        from gambling.betsheets.ncaafb.bowl_report import report as write_report
        with TemporaryDirectory() as tmp:
            out = Path(tmp)
            write_report(out, dict(selection_utc="2026-12-21T13:00:00Z", capture="test"), [], [], {}, {})
            text = (out / "analysis_report.md").read_text(encoding="utf-8")
            self.assertIn("No pregame board was scored", text)
            self.assertNotIn("0 positive estimates", text)

    def test_default_and_r13_modes(self):
        parser = cli.build_parser()
        with patch("gambling.betsheets.ncaafb.bowls.refresh", return_value={"status": "RESULTS_ONLY"}) as refresh, \
                patch.object(cli, "_emit") as emit:
            for flags, combined in (([], True), (["--include-phases"], True), (["--original-only"], False),
                                    (["--replay", "previous"], False)):
                args = parser.parse_args(["ncaafb-refresh", *flags])
                self.assertEqual(cli.cmd_ncaafb_refresh(args, None), cli.EXIT_OK)
                refresh.assert_called_with(None, args.replay, combined=combined)
                emit.assert_called_with({"status": "RESULTS_ONLY"})


@unittest.skipUnless(HAS_MODELS, "private model dependencies")
class PrimaryReport(unittest.TestCase):
    def test_unique_sides_and_games(self):
        six, seven = daily.PHASES

        def row(model, game="1", ev=".1", side="Away"):
            return dict(model_version=model, market="Spread", side=side, event_id=game, ev=ev)

        counts = report.positive_summary([row("R13"), row("R13-other"), row(six), row(seven),
                                          row(six, side="Home"), row(seven, "2"), row("R13", "2", ev="0"),
                                          row("R13", "3", ev=""), row(seven, "4", ev="-.1")], daily.PHASES)
        self.assertEqual((counts["positive_rows"], counts["positive_contracts"], counts["positive_games"],
                          counts["both_phases"]), (6, 3, 2, 1))
        self.assertEqual(counts["models"]["Original R13"]["scored"], 3)
        self.assertEqual(counts["models"]["Phase 6"]["Spread"], 2)
        self.assertEqual(counts["models"]["Phase 7"]["Moneyline"], 0)
        zero = report.positive_summary([row(six, ev="-0.1"), row(seven, ev="0")], daily.PHASES)
        self.assertEqual(report.headline(zero), "0 positive EV signals on 0 distinct market sides across 0 games")

    def test_failure_cannot_report_r13_as_combined(self):
        with patch.object(bowls, "refresh", return_value={"output":"run", "positive_rows":0}), \
                patch.object(daily, "publish_daily", side_effect=ValueError("invalid model")), \
                patch.object(cli, "_emit") as emit, patch("sys.stderr"):
            self.assertEqual(cli.cmd_ncaafb_refresh(Namespace(replay=None), None), cli.EXIT_CHECK_FAILED)
            emit.assert_not_called()

    @unittest.skipUnless(os.environ.get("NCAAFB_DATA"), "requires December 21 sealed morning run")
    def test_original_empty_combined_positive(self):
        from io import BytesIO
        from openpyxl import load_workbook

        paths = Paths(Path(os.environ["NCAAFB_DATA"]))
        src = paths.data_dir / "daily/NCAAFB/2026-12-21/20261221T130003Z_8051da27"

        def load(name):
            return json.loads((src / name).read_bytes())

        old = load("run_receipt.json")
        combined = load("daily_betsheet/receipt.json")
        with TemporaryDirectory() as temp:
            run = Path(temp) / src.name
            run.mkdir()
            for name in ("frozen_output.json", "board_input.json", "model_input.csv", "espn_bowls.json",
                         "postseason.json", "sources.json", "changes.csv", "features.csv"):
                shutil.copyfile(src / name, run / name)
            rows = report.read(src / "all.csv")
            for r in rows:
                r["ev"] = daily.report.number(r["ev"])
                r["published_spplus_board_second_probability"] = daily.report.number(
                    r["published_spplus_board_second_probability"])
            cap = bowls.replay_run(paths.captures / old["capture"])
            result = bowls.publish(run, None, cap, bowls.stamp(old["selection_utc"]), old["score_utc"],
                                   old["observed"], rows, load("tracking.json"), load("account_summary.json"),
                                   load("postseason.json"), old["playoffs_added"], load("event_audit.json"),
                                   load("board_input.json"), combined=True)
            self.assertEqual(result["positive_rows"], 0)
            self.assertFalse((run / "standardized_betsheet.xlsx").exists())
            self.assertEqual(report.read(run / "original_r13/positive_ev.csv"), [])
            before = report.sha(run / "run_receipt.json")
            with patch.object(daily.report, "now", return_value=combined["score_utc"]):
                daily.publish_daily(paths, run)
            public = report.publish_primary(run, run)
            self.assertEqual(before, report.sha(run / "run_receipt.json"))
            self.assertEqual(report.sha(run / "all.csv"), old["files"]["all.csv"])
            self.assertEqual(report.sha(run / "daily_betsheet/all.csv"), combined["files"]["all.csv"])
            self.assertEqual(report.sha(run / "positive_ev.csv"), combined["files"]["positive_ev.csv"])
            self.assertEqual(public["positive_ev_summary"]["both_phases"], 80)
            self.assertEqual(public["headline"], "170 positive EV signals on 90 distinct market sides across 35 games")
            md = Path(public["report"]).read_text(encoding="utf-8")
            self.assertIn(public["headline"], md)
            self.assertIn("original_r13/analysis_report.md", md)
            self.assertIn("| Original R13 | 70 | 0 |", md)
            self.assertIn("| Phase 6 | 210 | 89 |", md)
            self.assertIn("| Phase 7 | 210 | 81 |", md)
            self.assertIn(public["headline"], Path(public["interactive"]).read_text(encoding="utf-8"))
            for folder, count in ((run, 170), (run / "original_r13", 0)):
                wb = load_workbook(BytesIO((folder / "standardized_betsheet.xlsx").read_bytes()), read_only=True)
                try:
                    self.assertEqual(wb["Positive EV"].max_row, count+1)
                finally:
                    wb.close()
            manifest = json.loads((run / "primary_receipt.json").read_bytes())
            for name, digest in manifest["files"].items():
                self.assertEqual(report.sha(run / name), digest)
            with self.assertRaises(FileExistsError):
                report.publish_primary(run, run)
            (run / "daily_betsheet/positive_ev.csv").write_text("corrupt")
            with self.assertRaisesRegex(ValueError, "Changed morning evidence"):
                report.publish_primary(run, run / "rejected")
