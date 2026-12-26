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
    def test_consensus_requires_three_positive_releases_on_the_exact_quote(self):
        def signal(model):
            return dict(model_version=model, period="Full Game", market="Moneyline", side="Away",
                        event_id="1", selection="Team A", start_utc="2026-12-25T20:00:00Z",
                        outcome_id="o", market_id="m", quote_id="q", source_attempt_id="a",
                        quote_source="Bovada", quote_as_of_utc="2026-12-21T15:00:00Z",
                        received_utc="2026-12-21T15:01:00Z", line="", odds="120.0",
                        quote_status="OFFERED_PREGAME", numeric_score_status="SCORED_EV",
                        production="NO", ev=".01")

        six, seven, challenger = map(signal, (report.P6, report.P7, report.W8))
        group = [six, seven, challenger]
        self.assertEqual(report.consensus_indices([signal("R13"), *group]), [1, 2, 3])
        self.assertEqual(report.consensus_indices([six, seven]), [])
        self.assertEqual(report.consensus_indices([*group, seven]), [])
        for field, value in (("ev", "0"), ("ev", "-.01"), ("ev", ""), ("ev", "nan"),
                             ("numeric_score_status", "UNSCORED"), ("quote_status", "SUSPENDED"),
                             ("market", "Spread"), ("period", "First Half"), ("odds", "125"),
                             ("model_version", "R13"), ("side", "Home"), ("event_id", "other"),
                             ("quote_id", "q2"), ("outcome_id", "o2"), ("source_attempt_id", "b"),
                             ("quote_as_of_utc", "2026-12-21T15:01:00Z"), ("selection", "Team B")):
            with self.subTest(field=field, value=value):
                self.assertEqual(report.consensus_indices([six, seven, dict(challenger, **{field: value})]), [])
        for field, value in (("market", "Total"), ("quote_id", ""), ("line", "1.5"),
                             ("odds", "0"), ("odds", ""), ("quote_status", "SUSPENDED")):
            self.assertEqual(report.consensus_indices([dict(r, **{field: value}) for r in group]), [])

    def test_effective_roles_across_combined_and_consensus_views(self):
        from gambling.betsheets.ncaafb import master_sheet, morning_view, model_comparison
        from gambling.betsheets.ncaafb_daily import render_ledger
        from gambling.betsheets.ncaafb_workbook import write_workbook
        from openpyxl import load_workbook
        from io import BytesIO

        clock = model_comparison.OVERRIDE_UTC
        rows = [dict(model_version=m, period="Full Game", market="Moneyline", side="Away", event_id="1",
                     selection="Team A", start_utc="2026-12-27T20:00:00Z", tip="2026-12-27 14:00 CT",
                     date="2026-12-27", matchup="Team A @ Team B", outcome_id="o", market_id="m", quote_id="q",
                     source_attempt_id="a", quote_source="Bovada", quote_as_of_utc=clock, received_utc=clock,
                     score_utc=clock, line="", odds="120", quote_status="OFFERED_PREGAME", status_reason="Frozen",
                     numeric_score_status="SCORED_EV", production="NO", ev=".01", tier="Research only",
                     adjusted_kelly="0.0", full_kelly=".01", segment="ML", p_win=".46", p_loss=".54", p_push="0")
                for m in report.CONSENSUS_MODELS]
        with TemporaryDirectory() as root:
            dest = Path(root)
            daily.write_csv(dest / "all.csv", rows)
            chat, export, _ = render_ledger(dest / "all.csv", research_models=report.RESEARCH)
            export["consensus_indices"] = indices = report.consensus_indices(rows)
            self.assertEqual(indices, [0, 1, 2])
            export["reports"] = master_sheet.combined(rows, [], None, export)
            info = dict(selection_utc=clock, listed_events=1, contracts=1, consensus_selections=1,
                        positive_ev_summary=report.positive_summary(rows, report.PHASES),
                        postseason_champion=True)
            info[report.TITLE] = dict(forecasts=1, release=report.W8)
            games = [{"event_id": "1", "Time CT": rows[0]["start_utc"], "Matchup": rows[0]["matchup"],
                      "Away win": .46, "Home win": .54, "Away margin": -1}]
            morning_view.write_board(dest, rows, [], info, report.RESEARCH, games, indices, export["rows"])
            for page in ("betsheet.html", "three_model_moneylines.html"):
                payload = (dest / page).read_text(encoding="utf-8").split("data-source>")[1].split("</script>")[0]
                w8 = json.loads(payload)["rows"][2]
                self.assertEqual((w8["model"], w8["role"], w8["adjusted"]), ("Postseason champion", "Champion", None))
            write_workbook(chat, export, info, dest / "out.xlsx")
            wb = load_workbook(BytesIO((dest / "out.xlsx").read_bytes()), read_only=True)
            try:
                for tab in ("Moneyline consensus", "All records", "Positive EV", master_sheet.SHEET):
                    values = wb[tab].values
                    keys = next(values)
                    record, = [dict(zip(keys, line)) for line in values if line[keys.index("Model")] == "Postseason champion"]
                    self.assertIn("Production-qualified", record["Qualification"])
                    if tab != master_sheet.SHEET:
                        self.assertIsNone(record["Adj. Kelly"])
                        self.assertEqual(float(record["adjusted_kelly"]), 0)
                        self.assertEqual(record["Postseason challenger EV"], .01)
            finally:
                wb.close()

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

    def test_invalid_primary_leaves_current_alone(self):
        with TemporaryDirectory() as tmp, patch.object(bowls, "refresh", return_value={"output": tmp}), \
                patch.object(daily, "publish_daily"), patch.object(report, "publish_primary", side_effect=ValueError("invalid")), \
                patch.object(cli, "_publish_current") as current, patch("sys.stderr"):
            self.assertEqual(cli.cmd_ncaafb_refresh(Namespace(replay=None), None), cli.EXIT_CHECK_FAILED)
            current.assert_not_called()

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
            records = report.read(run / "daily_betsheet/all.csv")
            positive = report.read(run / "positive_ev.csv")
            from gambling.betsheets.ncaafb import cash_view
            for name, ledger in (("all.csv", records), ("positive_ev.csv", positive)):
                expected = report.read(src / "daily_betsheet" / name, combined["files"][name])
                # The historical fixture predates cash windows. Compare every original field.
                added = {*cash_view.HEADERS, cash_view.CASH_STATUS}
                actual = [r for r in ledger if r["model_version"] != report.W8]
                for new, old_row in zip(actual, expected, strict=True):
                    self.assertEqual(new.keys() - old_row.keys(), added)
                    self.assertEqual({k: v for k, v in new.items() if k not in added}, old_row)
            challenger = [r for r in records if r["model_version"] == report.W8]
            scored = [r for r in challenger if r["ev"]]
            self.assertEqual((len(challenger), len(scored)), (70, 62))
            self.assertTrue(all(r["market"] == "Moneyline" and r["production"] == "NO" for r in challenger))
            self.assertEqual({r["status_reason"] for r in challenger if not r["ev"]}, {"BLOCKED_REPEAT_POSTSEASON"})
            forecasts = {g["event_id"]: g for g in report.read(run / "daily_betsheet/postseason_challenger.csv")}
            for r in scored:
                self.assertEqual(r["p_win"], forecasts[r["event_id"]][r["side"] + " win"])
                self.assertEqual(float(r["adjusted_kelly"]), 0)
            self.assertEqual(public["positive_ev_summary"]["both_phases"], 80)
            self.assertEqual(len(positive), 170 + sum(float(r["ev"]) > 0 for r in scored))
            self.assertEqual(public["positive_ev_summary"]["models"][report.TITLE]["scored"], 62)
            self.assertIn(f"{len(positive)} positive EV signals", public["headline"])
            md = Path(public["report"]).read_text(encoding="utf-8")
            self.assertIn(public["headline"], md)
            matches = report.read(Path(public["consensus_csv"]))
            count = public["consensus_selections"]
            self.assertGreater(count, 0)
            self.assertEqual(len(matches), 3 * count)
            self.assertIn(f"{count} selections", md)
            self.assertIn("three_model_moneylines.html", md)
            def payload(path):
                page = Path(path).read_text(encoding="utf-8")
                self.assertEqual(page.count("<th scope="), 8)
                return json.loads(page.split("data-source>")[1].split("</script>")[0])
            full = payload(public["interactive"])
            subset = payload(public["consensus_html"])["rows"]
            self.assertEqual(subset, [r for r in full["rows"] if r.get("consensus")])
            self.assertEqual(len(subset), len(matches))
            self.assertIn("master_betsheet_pos_ev.csv", md)
            master = report.read(run / "master_betsheet_pos_ev.csv")
            self.assertEqual(len(master), len(positive))
            self.assertEqual(sum(r["Three-model ML consensus"] == "Yes" for r in master), len(matches))
            self.assertEqual(report.sha(run / "master_betsheet_pos_ev.csv"),
                             report.sha(run / "daily_betsheet/master_betsheet_pos_ev.csv"))
            for i in range(0, len(matches), 3):
                group = matches[i:i+3]
                self.assertEqual([r["model_version"] for r in group], list(report.RESEARCH))
                self.assertEqual(len({(r["event_id"], r["quote_id"], r["side"], r["odds"]) for r in group}), 1)
                self.assertTrue(all(float(r["ev"]) > 0 and r["market"] == "Moneyline" for r in group))
            self.assertIn("original_r13/analysis_report.md", md)
            self.assertIn("| Original R13 | 70 | 0 |", md)
            self.assertIn("| Phase 6 | 210 | 89 |", md)
            self.assertIn("| Phase 7 | 210 | 81 |", md)
            self.assertIn(public["headline"], Path(public["interactive"]).read_text(encoding="utf-8"))
            self.assertIn("| Postseason challenger | 62 |", md)
            for folder, count in ((run, len(positive)), (run / "original_r13", 0)):
                wb = load_workbook(BytesIO((folder / "standardized_betsheet.xlsx").read_bytes()), read_only=True)
                try:
                    self.assertEqual(wb["Positive EV"].max_row, count+1)
                    if count:
                        tab = wb["Moneyline consensus"]
                        self.assertEqual(tab.max_row, len(matches)+1)
                        tab_rows = tab.values
                        keys = next(tab_rows)
                        for cells, expected, item in zip(tab_rows, matches, subset, strict=True):
                            model = dict(zip(keys, cells))
                            self.assertEqual(model["Three-model ML consensus"], "Yes")
                            self.assertEqual(model["Bet Status"], item["betStatus"])
                            self.assertEqual(model["Signal Status"], item["signal"])
                            self.assertEqual(model["Model Role"], item["role"])
                            self.assertEqual(model["model_version"], expected["model_version"])
                            self.assertEqual(model["quote_id"], expected["quote_id"])
                            self.assertAlmostEqual(model["EV"], float(expected["ev"]))
                        values = wb["Positive EV"].values
                        headers = next(values)
                        w8 = [dict(zip(headers, row)) for row in values if row[headers.index("Model")] == report.TITLE]
                        self.assertEqual(len(w8), count - 170)
                        for row in w8:
                            self.assertAlmostEqual(row["EV"], row["Postseason challenger EV"])
                    else:
                        self.assertNotIn("Moneyline consensus", wb.sheetnames)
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
