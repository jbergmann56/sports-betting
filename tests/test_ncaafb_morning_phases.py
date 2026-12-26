"""The combined sheet is primary. R13 and the fixed validation cohort are independent."""
import json
from importlib.util import find_spec
from io import BytesIO
import os
import shutil
import tempfile
import unittest
from argparse import Namespace
from pathlib import Path
from unittest.mock import patch

from gambling import cli
from gambling.config import Paths


HAS_MODELS = bool(find_spec("numpy") and find_spec("scipy"))
if HAS_MODELS:
    from gambling.betsheets.ncaafb import morning_phases as daily


class MorningCommand(unittest.TestCase):
    def test_plain_and_results_only(self):
        with patch("gambling.betsheets.ncaafb.bowls.refresh") as refresh, patch.object(cli, "_emit") as emit:
            for phases, result in ((False, {"output": "sealed"}), (True, {"status": "RESULTS_ONLY"})):
                args = Namespace(replay=None, include_phases=phases)
                refresh.return_value = result
                self.assertEqual(cli.cmd_ncaafb_refresh(args, None), cli.EXIT_OK)
                emit.assert_called_with(result)
                self.assertNotIn("daily_betsheet", result)


@unittest.skipUnless(HAS_MODELS, "requires the pinned model environment")
class DailyComparison(unittest.TestCase):
    def test_explicit_combined_and_replay_guard(self):
        with patch("gambling.betsheets.ncaafb.bowls.refresh") as refresh, \
                patch.object(daily, "publish_daily") as publish, patch.object(cli, "_emit") as emit, \
                patch.object(daily.morning_report, "publish_primary", return_value={"report": "summary"}) as primary:
            args = Namespace(replay=None, include_phases=True)
            refresh.return_value = {"output": "sealed", "positive_rows": 0}
            publish.return_value = dict(positive_rows=170, positive_contracts=90, model_rows=770,
                                        capture="test", selection_utc="2026-12-21T13:00:00Z")
            self.assertEqual(cli.cmd_ncaafb_refresh(args, None), cli.EXIT_OK)
            publish.assert_called_once_with(None, Path("sealed"))
            primary.assert_called_once_with(Path("sealed"), Path("sealed"))
            self.assertEqual(emit.call_args.args[0]["positive_rows"], 170)
            self.assertEqual(emit.call_args.args[0]["original_reference"]["positive_rows"], 0)
            args.replay = "sealed"
            with patch("sys.stderr"):
                self.assertEqual(cli.cmd_ncaafb_refresh(args, None), cli.EXIT_CHECK_FAILED)
            refresh.assert_called_once_with(None, None, combined=True)

    def test_changes_match_current_quote_by_model(self):
        old = dict(event_id="42", market="Spread", side="Away", model_version=daily.p7.VERSION,
                   matchup="A @ B", line="3", odds="-110", ev="0.05", quote_id="1",
                   quote_as_of_utc="2026-12-20T13:00:00Z", matchup_status="CONFIRMED")
        new = dict(old, odds=-120, ev=-0.01, quote_id="2", quote_as_of_utc="2026-12-21T13:00:00Z")
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            prior = root / "2026-12-20/run/daily_betsheet"
            prior.mkdir(parents=True)
            daily.write_csv(prior / "all.csv", [old])
            daily.save(prior / "receipt.json", dict(selection_utc=old["quote_as_of_utc"],
                       files={"all.csv": daily.p6.sha(prior / "all.csv")}))
            changes = daily.daily_changes(root, root / "today", new["quote_as_of_utc"], [new])
            self.assertEqual(len(changes), 1)
            self.assertEqual((changes[0]["change"], changes[0]["signal"]), ("PRICE", "DROPPED_POSITIVE"))
            self.assertEqual((changes[0]["previous_quote"], changes[0]["quote"]), ("1", "2"))

    def test_bad_pin(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            for name in ("phase6_20261219_verified/model.json", "phase7_20261219/commitment/calibration.json"):
                f = root / name
                f.parent.mkdir(parents=True)
                f.write_bytes(b"{}")
            with self.assertRaisesRegex(ValueError, "calibration hash"):
                daily.parameters(root)

    def test_candidate_support_and_inconsistent_line(self):
        refs = [dict(event_id="1", market=m, side=s, start_utc="2027-01-01T22:00:00Z",
                     quote_id=str(i), status_reason="", production="NO", cash_pnl="12")
                for i, (m, s) in enumerate((m, s) for m, sides in daily.p6.SIDES.items() for s in sides)]
        refs[0]["status_reason"] = "MISSING_OR_INCONSISTENT_PAIR"
        base = [dict(r, reason="", status="SCORED_EV", strength_diff=0, expected_points_input=50,
                     p_win=.55, p_push=0, p_loss=.45, ev=.05, full_kelly=.06, adjusted_kelly=0) for r in refs]
        loaded = (dict(listed_events=1, feature_cutoff="cutoff"), refs, {daily.report.key(r): r for r in refs})
        with patch.object(daily.report, "forecasts", return_value=base), \
                patch.object(daily, "forecast", side_effect=ValueError("Insufficient support")):
            signals = list(daily.research_rows(loaded, None, None, "2027-01-01T21:00:00Z"))
            with self.assertRaisesRegex(ValueError, "Kickoff"):
                list(daily.research_rows(loaded, None, None, "2027-01-01T22:00:00Z"))
        self.assertEqual(len(signals), 12)
        self.assertTrue(all(not r["cash_pnl"] and r["production"] == "NO" for r in signals))
        self.assertTrue(all(r["numeric_score_status"] == "UNSCORED" for r in signals[:2]))
        self.assertTrue(all(r["p_win"] == .55 and r["adjusted_kelly"] == 0 for r in signals[2::2]))
        self.assertTrue(all(r.get("p_win", "") == "" for r in signals[1::2]))

    @unittest.skipUnless(os.environ.get("NCAAFB_DATA"), "requires private frozen comparison inputs")
    def test_sealed_board(self):
        from openpyxl import load_workbook

        paths = Paths(Path(os.environ["NCAAFB_DATA"]))
        root = paths.data_dir / "daily/NCAAFB"
        source = root / "2026-12-19/20261220T034301Z_f480a9cb"
        lock = root / "phase7_20261219/commitment/forward.csv"
        before = daily.p6.sha(lock)
        with tempfile.TemporaryDirectory() as temp, patch.object(
                daily.report, "now", return_value="2026-12-20T04:00:00+00:00"):
            run = Path(temp) / source.name
            shutil.copytree(source, run)
            summary = daily.publish_daily(paths, run)
            self.assertEqual((summary["model_rows"], summary["positive_rows"]), (770, 168))
            read = daily.p6.read
            rows = read(Path(summary["ledger"]))
            key = lambda r: (*daily.report.key(r), r["model_version"])
            from gambling.betsheets.ncaafb import cash_view
            originals = sorted((r for r in rows if r["model_version"] not in daily.PHASES), key=key)
            for new, old in zip(originals, sorted(read(source / "all.csv"), key=key), strict=True):
                extra = {*cash_view.HEADERS, cash_view.CASH_STATUS}
                self.assertEqual(new.keys() - old.keys(), extra)
                self.assertEqual({k: v for k, v in new.items() if k not in extra}, old)
            fixed = {daily.report.key(r): r for r in read(lock)}
            for r in rows:
                if r["model_version"] not in daily.PHASES:
                    continue
                self.assertEqual(r["production"], "NO")
                original = fixed.get(daily.report.key(r))
                if original is None:
                    self.assertEqual((r["numeric_score_status"], r["ev"], r["p_win"]), ("UNSCORED", "", ""))
                    continue
                prefix = "raw_" if r["model_version"] == daily.p6.VERSION else "cal_"
                self.assertEqual(original["quote_id"], r["quote_id"])
                for name in ("p_win", "p_push", "p_loss", "ev", "full_kelly", "adjusted_kelly"):
                    self.assertAlmostEqual(float(r[name]), float(original[prefix + name]), places=12)
            self.assertEqual(daily.p6.sha(lock), before)
            book = load_workbook(BytesIO(Path(summary["workbook"]).read_bytes()), read_only=True)
            try:
                self.assertEqual(book["Positive EV"].max_row, 169)
                self.assertEqual(book["All records"].max_row, 771)
                self.assertEqual(book["Moneyline consensus"].max_row, 1)
                self.assertEqual(summary["consensus_selections"], 0)
                self.assertEqual(read(run / "daily_betsheet/three_model_moneylines.csv"), [])
                section = book["Postseason challenger"]
                self.assertEqual(section.max_row, 36)
                self.assertTrue(all(row[2:5] == (None, None, None) for row in list(section.values)[1:]))
                view = Path(summary["interactive"]).read_text(encoding="utf-8")
                self.assertIn("Postseason challenger · 0 of 35 games", view)
                self.assertEqual(view.count("<th scope="), 8)
                records = book["Positive EV"].values
                header = next(records)
                first = dict(zip(header, next(records)))
                for name in ("p_win", "Phase 6 EV", "Phase 7 EV"):
                    self.assertIsInstance(first[name], float)
            finally:
                book.close()
            with self.assertRaises(FileExistsError):
                daily.publish_daily(paths, run)
            receipt = json.loads((run / "daily_betsheet/receipt.json").read_bytes())
            self.assertEqual(receipt["parent_sha256"], daily.p6.sha(source / "run_receipt.json"))
