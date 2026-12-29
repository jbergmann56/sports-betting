"""Synthetic tests: NCAABB capture and manual phase-4 routes share one CLI and one publication step.

No network, no database, no real quotes. Modules another developer owns (``from_research``,
``verified_cash``) are replaced by in-memory fakes.
"""
import contextlib
import hashlib
import io
import json
import os
import sys
import tempfile
import types
import unittest
from pathlib import Path
from unittest import mock

from gambling import cli
from gambling.pipeline.common import PipelineError
from tests import test_ncaabb_daily_score as base

try:  # the capture pipeline imports the V4 scorer stack (numpy/pandas); absent in the slim offline CI
    from gambling.pipeline import ncaabb as pipeline
except ModuleNotFoundError as exc:
    if exc.name not in {"numpy", "pandas"}:
        raise
    pipeline = None
needs_model_stack = unittest.skipIf(pipeline is None, "capture pipeline needs numpy/pandas (not in offline CI)")

daily_score = base.daily_score
REPO = Path(__file__).resolve().parents[1]
FROM_RESEARCH = "gambling.betsheets.ncaabb.from_research"
PUBLISH = "gambling.betsheets.ncaabb.publish"
VERIFIED_CASH = "gambling.betsheets.ncaabb.verified_cash"


def fake_modules(calls):
    """Fake translate/publish recording their arguments; publish writes one inline file."""

    def translate(payload, board_csv):
        calls.append(("translate", payload, Path(board_csv)))
        return [{"event_id": "e1"}]

    def publish(run_dir, rows, **kwargs):
        calls.append(("publish", Path(run_dir), rows, kwargs))
        (Path(run_dir) / "inline.html").write_text("<html>inline</html>")
        (Path(run_dir) / "ledger.json").write_text("[]")
        return {"master_betsheet_pos_ev": {"rows": len(rows)}, "inline": {"file": "inline.html"}}

    return {
        FROM_RESEARCH: types.SimpleNamespace(translate=translate),
        PUBLISH: types.SimpleNamespace(publish=publish),
    }


class SharedPublication(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.out = Path(self.tmp.name)
        run_dir = self.out / "run"
        run_dir.mkdir()
        self.report = dict(mode="archive", expected_export_rows=2, eligible=0)
        (run_dir / "report.json").write_text(json.dumps(self.report))
        (run_dir / "board.csv").write_text("game_id\nESPN_401\n")
        self.output = self.out / "board.xlsx"
        base.write_delivery(run_dir, self.output, "BLOCKED - x")
        self.delivery = daily_score.verify_delivery(self.output, self.report, True)
        self.calls = []

    def tearDown(self):
        self.tmp.cleanup()

    def publish(self):
        with mock.patch.dict(sys.modules, fake_modules(self.calls)):
            return daily_score.publish_shared(self.out, self.output, self.delivery, "rid", "sub", True)

    def test_publishes_once_from_verified_board_only(self):
        record = self.publish()
        names = [c[0] for c in self.calls]
        self.assertEqual(names, ["translate", "publish"])
        _, payload, board_csv = self.calls[0]
        self.assertEqual(payload["revision"], "a" * 64)
        self.assertEqual(board_csv, self.out / "run" / "board.csv")
        _, folder, rows, kwargs = self.calls[1]
        self.assertEqual(folder, self.out / "publication")
        self.assertEqual(rows, [{"event_id": "e1"}])
        self.assertEqual(
            kwargs, dict(features_csv=board_csv, run_id="rid", subtitle="sub", payload_only=True)
        )
        self.assertEqual(record["board_json"], self.delivery["files"]["board.json"])
        self.assertEqual(
            record["files"]["publication/inline.html"],
            hashlib.sha256(b"<html>inline</html>").hexdigest(),
        )
        self.assertIn("publication/ledger.json", record["files"])
        json.dumps(record)

    def test_shared_code_hashed_and_tests_excluded(self):
        code = self.publish()["code"]
        self.assertIn("gambling/betsheets/ncaabb/publish.py", code)
        self.assertIn("gambling/betsheets/ncaabb/master_sheet.py", code)
        self.assertFalse([k for k in code if Path(k).name.startswith("test_")])
        publish_path = REPO / "gambling/betsheets/ncaabb/publish.py"
        self.assertEqual(code["gambling/betsheets/ncaabb/publish.py"], daily_score.sha(publish_path))

    def test_board_changed_after_verification_is_rejected(self):
        self.output.with_suffix(".json").write_text("{}")
        with self.assertRaisesRegex(ValueError, "changed after delivery"):
            self.publish()
        self.assertEqual(self.calls, [])


class ManualRunPublishesOnce(unittest.TestCase):
    def test_daily_record_carries_publication(self):
        with tempfile.TemporaryDirectory() as tmp:
            basedir = Path(tmp)
            root, pins = base.write_root(basedir)
            paste = basedir / "paste.txt"
            paste.write_text(base.PASTE)
            history = basedir / "history.json"
            history.write_text("{}")
            sources = basedir / "sources"
            base.write_sources(sources, "2026-12-11T01:20:00Z")
            calls = []

            def export(run_dir, output, history_arg, **kwargs):
                base.write_delivery(run_dir, output, "RESEARCH ONLY - shadow", 0.01)

            def build(day, quotes, src, prior, mode, *, now=None):
                return base.rows("9")

            out = basedir / "out"
            with (
                mock.patch.object(daily_score, "PINS", pins),
                mock.patch.object(daily_score, "export", export),
                mock.patch.dict(sys.modules, daily_features=types.SimpleNamespace(build=build)),
                mock.patch.dict(sys.modules, fake_modules(calls)),
            ):
                record = daily_score.run(
                    base.DAY, "inferred", paste, sources, "2026-12-11T01:30:00Z", root, out,
                    history, payload_only=True,
                )
            self.assertEqual([c[0] for c in calls], ["translate", "publish"])
            self.assertEqual(calls[0][2], out / "run" / "board.csv")
            self.assertEqual(calls[1][3]["features_csv"], out / "run" / "board.csv")
            self.assertTrue(calls[1][3]["payload_only"])
            self.assertEqual(json.loads((out / "daily.json").read_text()), record)
            publication = record["publication"]
            self.assertEqual(publication["dir"], "publication")
            self.assertIn("publication/inline.html", publication["files"])
            self.assertTrue(publication["code"])
            self.assertEqual(publication["board_json"], record["delivery"]["files"]["board.json"])
            self.assertEqual(record["authorization"], "RESEARCH_ONLY")
            # The shared engine ran the (synthetic) scorer; the record keeps the Phase4 pins and adds
            # the hashes of what was selected plus the shared engine, renderer and template.
            engine, releases = record["engine"], record["releases"]
            self.assertTrue((out / "run" / "v4.csv").is_file())
            self.assertEqual(engine["profile"], "research")
            self.assertEqual(engine["scorer"]["sha256"], releases[daily_score.V4_SCORER])
            self.assertEqual(engine["model"]["sha256"], releases[daily_score.V4_MODEL])
            self.assertEqual(engine["helpers"], {"ncaabb_models.py": None, "ncaabb_matchup.py": None})
            for key in ("renderer", "template", "engine"):
                self.assertEqual(len(engine[key]["sha256"]), 64)


@needs_model_stack
class CaptureCash(unittest.TestCase):
    def test_without_flag_unavailable_and_never_imported(self):
        fake = types.SimpleNamespace(add_cash=mock.Mock())
        with mock.patch.dict(sys.modules, {VERIFIED_CASH: fake}):
            cash = pipeline._add_cash([{"a": 1}], None)
        self.assertEqual(cash["status"], "UNAVAILABLE")
        fake.add_cash.assert_not_called()

    def test_with_flag_mutates_rows_and_stores_safe_dict(self):
        def add_cash(rows, config):
            for r in rows:
                r["four_bets"] = 3
            return {"fingerprint": "f" * 64, "as_of": "2026-12-25"}

        fake = types.SimpleNamespace(add_cash=mock.Mock(side_effect=add_cash))
        rows = [{"a": 1}]
        with mock.patch.dict(sys.modules, {VERIFIED_CASH: fake}):
            cash = pipeline._add_cash(rows, Path("cfg.json"))
        fake.add_cash.assert_called_once_with(rows, Path("cfg.json"))
        self.assertEqual(rows[0]["four_bets"], 3)
        self.assertEqual(cash, {"status": "ADDED", "fingerprint": "f" * 64, "as_of": "2026-12-25"})

    def test_without_any_config_columns_stay_blank_with_the_reason(self):
        rows = [{"a": 1}]
        cash = pipeline._add_cash(rows, None, Path(tempfile.mkdtemp()))
        self.assertEqual(cash["status"], "UNAVAILABLE")
        self.assertEqual([rows[0][k] for k in pipeline.CASH_COLUMNS[:6]], [None] * 6)
        self.assertIn("ncaabb.json", rows[0]["history_note"])

    def test_standard_config_is_used_by_default_and_its_failure_never_blocks(self):
        data = Path(tempfile.mkdtemp())
        (data / "accounts").mkdir()
        (data / "accounts" / "accounts.sqlite").write_bytes(b"")
        (data / "accounts" / "ncaabb.json").write_text(
            json.dumps({"accounts": str(data / "accounts" / "accounts.sqlite")}), encoding="utf-8")
        fake = types.SimpleNamespace(add_cash=mock.Mock(side_effect=ValueError("history moved")))
        rows = [{"a": 1}]
        with mock.patch.dict(sys.modules, {VERIFIED_CASH: fake}):
            cash = pipeline._add_cash(rows, None, data)
        fake.add_cash.assert_called_once_with(rows, data / "accounts" / "ncaabb.json")
        self.assertEqual((cash["status"], cash["config"]), ("UNAVAILABLE", "DEFAULT"))
        self.assertIn("history moved", rows[0]["history_note"])
        self.assertIn("four_bets", rows[0])

    def test_failure_with_flag_is_blocked_not_silent(self):
        fake = types.SimpleNamespace(add_cash=mock.Mock(side_effect=ValueError("bad history")))
        with mock.patch.dict(sys.modules, {VERIFIED_CASH: fake}):
            with self.assertRaisesRegex(PipelineError, "bad history"):
                pipeline._add_cash([], Path("cfg.json"))


class CliRoutes(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = Path(self.tmp.name)
        self.board = self.dir / "paste.txt"
        self.board.write_text("x")
        self.history = self.dir / "history.json"
        self.history.write_text("{}")
        self.sources = self.dir / "sources"
        self.sources.mkdir()
        self.root = self.dir / "root"
        self.root.mkdir()
        self.out = self.dir / "new_out"
        self.paths = cli.default_paths()

    def tearDown(self):
        self.tmp.cleanup()

    def manual_argv(self, drop=(), extra=()):
        pairs = {
            "--date": "2026-12-10", "--board": str(self.board), "--ncaabb-sources": str(self.sources),
            "--ncaabb-mode": "inferred", "--as-of": "2026-12-11T01:30:00Z", "--ncaabb-root": str(self.root),
            "--ncaabb-history": str(self.history), "--ncaabb-out": str(self.out),
        }
        argv = ["daily", "NCAABB"]
        for flag, value in pairs.items():
            if flag not in drop:
                argv += [flag, value]
        return argv + list(extra)

    def run_cli(self, argv, returncode=0):
        out, err = io.StringIO(), io.StringIO()
        with (
            mock.patch("subprocess.run", return_value=types.SimpleNamespace(returncode=returncode)) as run,
            mock.patch("gambling.pipeline.common.latest_capture", side_effect=AssertionError("capture used")),
            mock.patch.object(cli, "_record_run", side_effect=AssertionError("recorded")),
            contextlib.redirect_stdout(out),
            contextlib.redirect_stderr(err),
        ):
            code = cli.main(argv, paths=self.paths)
        return code, run, out.getvalue()

    def test_manual_route_runs_same_daily_score_without_recording(self):
        code, run, text = self.run_cli(self.manual_argv(extra=[
            "--ncaabb-payload-only", "--ncaabb-previous", str(self.history),
            "--ncaabb-retrospective", str(self.history)]))
        self.assertEqual(code, 0, text)
        (cmd,), kwargs = run.call_args
        self.assertEqual(cmd[0], sys.executable)
        script = REPO / "gambling/betsheets/ncaabb_operational/daily_score.py"
        self.assertEqual(Path(cmd[1]), script)
        flags = dict(zip(cmd[2::2], cmd[3::2]))
        self.assertEqual(flags["--day"], "2026-12-10")
        self.assertEqual(flags["--mode"], "inferred")
        self.assertEqual(flags["--cutoff"], "2026-12-11T01:30:00Z")
        self.assertEqual(Path(flags["--out"]), self.out.resolve())
        self.assertEqual(Path(flags["--ncaabb-history"]), self.history.resolve())
        self.assertIn("--payload-only", cmd)
        self.assertIn("--previous", cmd)
        self.assertIn("--retrospective", cmd)
        self.assertTrue(kwargs["env"]["PYTHONPATH"].split(os.pathsep)[0] == str(REPO))
        self.assertNotIn("--payload-only", self.run_cli(self.manual_argv())[1].call_args[0][0])

    def test_python_override_used(self):
        _, run, _ = self.run_cli(self.manual_argv(extra=["--python", "other-python"]))
        self.assertEqual(run.call_args[0][0][0], "other-python")

    def test_scorer_failure_is_blocked(self):
        code, _, text = self.run_cli(self.manual_argv(), returncode=3)
        self.assertEqual(code, 1)
        self.assertIn("BLOCKED", text)

    def test_incomplete_arguments_fail_closed(self):
        for drop in ("--ncaabb-root", "--ncaabb-sources", "--as-of", "--ncaabb-history", "--ncaabb-out",
                     "--ncaabb-mode", "--date"):
            code, run, text = self.run_cli(self.manual_argv(drop=[drop]))
            self.assertEqual(code, 1, drop)
            self.assertIn("BLOCKED", text)
            run.assert_not_called()

    def test_manual_only_flag_without_board_fails_closed(self):
        argv = ["daily", "NCAABB", "--date", "2026-12-10", "--ncaabb-mode", "inferred"]
        code, run, text = self.run_cli(argv)
        self.assertEqual(code, 1)
        self.assertIn("missing --board", text)
        run.assert_not_called()

    def test_mixed_with_capture_or_schedule_rejected(self):
        for extra in (["--capture", "q.csv"], ["--current-schedule", "s.csv"], ["--prior-schedule", "s.csv"]):
            code, run, text = self.run_cli(self.manual_argv(extra=extra))
            self.assertEqual(code, 1)
            self.assertIn("cannot be mixed", text)
            run.assert_not_called()

    def test_bad_mode_rejected_by_parser(self):
        with self.assertRaises(SystemExit), contextlib.redirect_stderr(io.StringIO()):
            self.run_cli(self.manual_argv(drop=["--ncaabb-mode"], extra=["--ncaabb-mode", "live"]))

    def test_missing_files_fail_closed(self):
        self.board.unlink()
        code, run, text = self.run_cli(self.manual_argv())
        self.assertEqual(code, 1)
        self.assertIn("not found", text)
        run.assert_not_called()

    def test_other_sports_reject_ncaabb_flags(self):
        for sport in ("NHL", "NBA", "NFL"):
            code, _, text = self.run_cli(["daily", sport, "--date", "2026-12-10", "--ncaabb-root", str(self.root)])
            self.assertEqual(code, 1, sport)
            self.assertIn("NCAABB sport only", text)

    def run_capture(self, extra=()):
        meta = {
            "slate_date": "2026-12-10", "run_id": "r", "validation_status": "V", "run_dir": str(self.dir),
            "inputs": {"capture_quotes_csv": {"quote_as_of_utc_max": "t"}}, "outputs": {"rows": 0, "sheet_status": {}},
        }
        out = io.StringIO()
        with (
            mock.patch("gambling.pipeline.common.latest_capture", return_value=self.dir / "quotes.csv"),
            mock.patch("gambling.pipeline.ncaabb.run_ncaabb_daily", return_value=meta) as run,
            contextlib.redirect_stdout(out),
        ):
            code = cli.main(["daily", "NCAABB", "--date", "2026-12-10", "--no-record", *extra], paths=self.paths)
        return code, run

    @needs_model_stack
    def test_capture_route_history_optional(self):
        code, run = self.run_capture()
        self.assertEqual(code, 0)
        self.assertIsNone(run.call_args.kwargs["history_config"])
        code, run = self.run_capture(["--ncaabb-history", str(self.history)])
        self.assertEqual(code, 0)
        self.assertEqual(run.call_args.kwargs["history_config"], self.history)


if __name__ == "__main__":
    unittest.main()
