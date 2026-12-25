"""NCAAFB run reproduction: hash checks, re-run comparison and CLI dispatch, with a stub R13 worker.

The real worker needs the private R13 archive (.local_archive); its evidence is in ROADMAP.md (12/23 and 12/24 runs
reproduced WITHIN_1E-9 on Linux from runs made on Windows).
"""
import csv
import hashlib
import io
import json
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest import mock

from gambling.betsheets.ncaafb import bowls
from gambling.betsheets.ncaafb.r13_bridge import ARCHIVE_SHA
from gambling.pipeline import ncaafb_archive, run_archive

ROWS = [
    dict(tip="2026-12-27T17:00:00Z", matchup="A @ B", market="ML", side="away", model_version="P6",
         p_win=0.45260497696575586, p_push=0.0, conditional_probability=None, conditional_ev=None,
         ev=-0.0422335964048119, full_kelly=0.0, adjusted_kelly=None, tier="Pass"),
    dict(tip="2026-12-27T17:00:00Z", matchup="A @ B", market="ML", side="home", model_version="P6",
         p_win=0.5473950230342441, p_push=0.0, conditional_probability=None, conditional_ev=None,
         ev=0.012, full_kelly=0.01, adjusted_kelly=None, tier="Research"),
]
FEATURES = [{"game_id": "g1", "week": "16", "srs_diff": "1.25"}]


def _sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def _write_csv(path, rows, bom=False):
    with open(path, "w", newline="", encoding="utf-8-sig" if bom else "utf-8") as f:
        w = csv.DictWriter(f, list(rows[0]))
        w.writeheader()
        w.writerows(rows)


def _stub(rows=ROWS, features=FEATURES):
    def runner(members, out, observed, freeze):
        runner.calls.append((observed, freeze, sorted(p.name for p in out.iterdir())))
        _write_csv(out / "features.csv", features)
        (out / "frozen_output.json").write_text(json.dumps({"receipt": {"cutoff": freeze}, "rows": rows}),
                                                encoding="utf-8")
        return [dict(r) for r in rows]
    runner.calls = []
    return runner


def make_run(root: Path) -> Path:
    run = root / "data" / "daily" / "NCAAFB" / "2026-12-24" / "20261224T133003Z_7b39a7cf"
    run.mkdir(parents=True)
    (run / "model_input.csv").write_text("game_id,week\ng1,16\n", encoding="utf-8")
    (run / "board_input.json").write_text(json.dumps([{"reference_id": "g1"}]), encoding="utf-8")
    _write_csv(run / "features.csv", FEATURES)
    (run / "frozen_output.json").write_text(
        json.dumps({"receipt": {"cutoff": "2026-12-15T22:18:26+00:00"}, "rows": ROWS}), encoding="utf-8")
    _write_csv(run / "all.csv", [dict(r, event_id="1", status="ok") for r in ROWS], bom=True)
    files = {p.name: _sha(p) for p in run.iterdir() if p.is_file()}
    worker = Path(bowls.__file__).with_name("bowl_worker.py").read_bytes()
    receipt = dict(scope=bowls.SCOPE, production="NO", mode="RESEARCH_REFRESH", capture="20261224T133008Z_0b078c",
                   score_utc="2026-12-24T13:30:13Z", archive_sha256=ARCHIVE_SHA,
                   implementation={"bowl_worker.py": hashlib.sha256(worker.replace(b"\n", b"\r\n")).hexdigest()},
                   feature_cutoff="2026-12-15T22:18:26+00:00", observed="2026-12-24T13:30:04Z", files=files)
    (run / "run_receipt.json").write_text(json.dumps(receipt), encoding="utf-8")
    return run


class Reproduce(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.run = make_run(Path(self.tmp.name))
        patcher = mock.patch("gambling.betsheets.ncaafb.r13_bridge.verified_members", return_value={})
        patcher.start()
        self.addCleanup(patcher.stop)
        self.addCleanup(self.tmp.cleanup)

    def test_reproduced_from_stored_inputs_with_recorded_cutoff(self):
        runner = _stub()
        report = ncaafb_archive.reproduce_ncaafb_run(self.run, runner=runner)
        self.assertEqual(report["result"], "REPRODUCED")
        self.assertEqual(report["inputs"]["status"], "HASHES_MATCH")
        self.assertEqual(report["worker"], "IDENTICAL")  # recorded with CRLF (Windows), compared here with LF
        self.assertEqual(report["archive"], "UNSEALED")
        self.assertEqual(set(report["checks"].values()), {"IDENTICAL"})
        observed, freeze, given = runner.calls[0]
        self.assertEqual((observed, freeze), ("2026-12-24T13:30:04Z", "2026-12-15T22:18:26+00:00"))
        self.assertEqual(given, ["board_input.json", "model_input.csv"])

    def test_last_digit_differences_are_within_tolerance(self):
        drift = [dict(r, p_win=r["p_win"] + 3e-16) for r in ROWS]
        report = ncaafb_archive.reproduce_ncaafb_run(self.run, runner=_stub(rows=drift))
        self.assertEqual(report["result"], "REPRODUCED")
        self.assertEqual(report["checks"]["frozen_rows"], "WITHIN_1E-9")
        self.assertEqual(report["checks"]["sheet_model_values"], "WITHIN_1E-9")

    def test_changed_probability_is_not_reproduced(self):
        moved = [dict(ROWS[0]), dict(ROWS[1], ev=0.02)]
        report = ncaafb_archive.reproduce_ncaafb_run(self.run, runner=_stub(rows=moved))
        self.assertEqual(report["result"], "NOT_REPRODUCED")
        self.assertTrue(report["checks"]["frozen_rows"].startswith("DIFFERENT"))
        self.assertTrue(report["checks"]["sheet_model_values"].startswith("DIFFERENT"))

    def test_changed_input_stops_before_rescoring(self):
        (self.run / "board_input.json").write_text("[]", encoding="utf-8")
        runner = _stub()
        report = ncaafb_archive.reproduce_ncaafb_run(self.run, runner=runner)
        self.assertEqual(report["result"], "NOT_REPRODUCED")
        self.assertEqual(report["inputs"]["mismatched"], ["board_input.json"])
        self.assertEqual(runner.calls, [])

    def test_other_model_archive_is_not_reproduced(self):
        receipt = json.loads((self.run / "run_receipt.json").read_text(encoding="utf-8"))
        receipt["archive_sha256"] = "0" * 64
        (self.run / "run_receipt.json").write_text(json.dumps(receipt), encoding="utf-8")
        report = ncaafb_archive.reproduce_ncaafb_run(self.run, runner=_stub())
        self.assertEqual(report["result"], "NOT_REPRODUCED")
        self.assertTrue(report["model_archive"].startswith("DIFFERENT"))

    def test_changed_worker_text_is_not_reproduced(self):
        receipt = json.loads((self.run / "run_receipt.json").read_text(encoding="utf-8"))
        receipt["implementation"]["bowl_worker.py"] = "f" * 64
        (self.run / "run_receipt.json").write_text(json.dumps(receipt), encoding="utf-8")
        report = ncaafb_archive.reproduce_ncaafb_run(self.run, runner=_stub())
        self.assertEqual(report["worker"], "DIFFERENT (worker text)")
        self.assertEqual(report["result"], "NOT_REPRODUCED")

    def test_sealed_run_that_was_modified_is_not_reproduced(self):
        run_archive.seal(self.run)
        self.assertEqual(ncaafb_archive.reproduce_ncaafb_run(self.run, runner=_stub())["archive"], "INTACT")
        (self.run / "notes.txt").write_text("added later", encoding="utf-8")
        report = ncaafb_archive.reproduce_ncaafb_run(self.run, runner=_stub())
        self.assertEqual((report["archive"], report["result"]), ("MODIFIED", "NOT_REPRODUCED"))

    def test_results_only_run_reports_not_scored(self):
        receipt = json.loads((self.run / "run_receipt.json").read_text(encoding="utf-8"))
        receipt["files"].pop("frozen_output.json")
        receipt["status"] = "RESULTS_ONLY"
        (self.run / "run_receipt.json").write_text(json.dumps(receipt), encoding="utf-8")
        report = ncaafb_archive.reproduce_ncaafb_run(self.run, runner=_stub())
        self.assertEqual(report["result"], "NOT_SCORED")

    def test_writes_nothing_to_the_run(self):
        before = {p.name: _sha(p) for p in self.run.iterdir()}
        ncaafb_archive.reproduce_ncaafb_run(self.run, runner=_stub())
        self.assertEqual({p.name: _sha(p) for p in self.run.iterdir()}, before)


class Dispatch(unittest.TestCase):
    def test_detects_ncaafb_runs_only(self):
        with tempfile.TemporaryDirectory() as tmp:
            run = make_run(Path(tmp))
            self.assertTrue(ncaafb_archive.is_ncaafb_run(run))
            (run / "manifest.json").write_text("{}", encoding="utf-8")
            self.assertFalse(ncaafb_archive.is_ncaafb_run(run))
            self.assertFalse(ncaafb_archive.is_ncaafb_run(Path(tmp)))

    def test_cli_reproduce_routes_ncaafb_runs(self):
        from gambling import cli
        with tempfile.TemporaryDirectory() as tmp:
            run = make_run(Path(tmp))
            with mock.patch("gambling.pipeline.ncaafb_archive.reproduce_ncaafb_run",
                            return_value={"result": "REPRODUCED"}) as rep, redirect_stdout(io.StringIO()):
                rc = cli.main(["reproduce", str(run), "--r13-archive", "x.zip"])
            self.assertEqual(rc, 0)
            self.assertEqual(rep.call_args.kwargs["archive"], Path("x.zip"))


if __name__ == "__main__":
    unittest.main()
