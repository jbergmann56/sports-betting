"""NHL certification checker (build item F): structural checks and CSV comparison; the rescore needs the V11 zip."""
import csv
import hashlib
import json
import tempfile
import unittest
from pathlib import Path

from gambling.accounts import nhl_rows
from scripts import nhl_certify_run as cert


def _sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def write_csv(path, rows, encoding="utf-8"):
    with open(path, "w", newline="", encoding=encoding) as f:
        csv.writer(f).writerows(rows)


class Compare(unittest.TestCase):
    def test_tolerance_text_and_encoding(self):
        with tempfile.TemporaryDirectory() as d:
            a, b = Path(d) / "a.csv", Path(d) / "b.csv"
            write_csv(a, [["k", "x"], ["Lean \u2014 B", "0.1"]], encoding="cp1252")
            write_csv(b, [["k", "x"], ["Lean \u2014 B", "0.10000000000000003"]])
            r = cert.compare_csv(a, b, 1e-12)
            self.assertEqual((r["status"], r["encodings"]), ("PASS", ["cp1252", "utf-8-sig"]))
            write_csv(b, [["k", "x"], ["Lean \u2014 B", "0.1001"]])
            self.assertEqual(cert.compare_csv(a, b, 1e-12)["status"], "FAIL")
            write_csv(b, [["k", "x"], ["Pass", "0.1"]])
            self.assertEqual(cert.compare_csv(a, b, 1e-12)["text_mismatches"], 1)


class Structure(unittest.TestCase):
    def _run(self, root):
        run = root / "daily" / "NHL" / "runs" / "2026-12-26" / "20261226T130000Z"
        scored = run / "capture" / "scored"
        native = scored / "native" / "run" / "scored"
        native.mkdir(parents=True)
        write_csv(native / "all_scored_with_pnl.csv", [["a"], ["1"]])
        (scored / "native" / "daily_receipt.json").write_text(json.dumps(
            {"outputs": {"all_scored_with_pnl.csv": _sha(native / "all_scored_with_pnl.csv")}}))
        write_csv(scored / "betsheet_v1.csv", [["game"], ["CGY @ TBL"]])
        for n in ("master_betsheet_pos_ev.csv", "master_betsheet_pos_ev.xlsx"):
            (scored / n).write_text("x")
        nhl_rows.write_receipt(scored, quote_as_of_utc="q", score_as_of_utc="s", run_id=run.name)
        (run / "morning_receipt.json").write_text(json.dumps({"status": "COMPLETE", "date": "2026-12-26"}))
        cur = root / "daily" / "NHL" / "NHL_betsheet_pos_ev_current.csv"
        cur.write_text("x")
        (root / "daily" / "NHL" / "NHL_current.json").write_text(json.dumps(
            {"run_dir": str(scored), "files": {cur.name: {"sha256": _sha(cur)}}}))
        return run, scored, native

    def test_complete_run_passes_and_changes_fail(self):
        with tempfile.TemporaryDirectory() as d:
            run, scored, native = self._run(Path(d))
            rep = cert.check(run)
            self.assertEqual(rep["status"], "PASS", rep)
            self.assertEqual(rep["checks"]["current"]["status"], "PASS")
            (scored / "master_sheet_failure.json").write_text("{}")
            with open(native / "all_scored_with_pnl.csv", "a") as f:
                f.write("2\n")
            rep = cert.check(run)
            self.assertEqual((rep["checks"]["native"]["status"], rep["checks"]["master"]["status"]), ("FAIL", "FAIL"))

    def test_no_games_run_passes(self):
        with tempfile.TemporaryDirectory() as d:
            run = Path(d) / "daily" / "NHL" / "runs" / "2026-12-24" / "20261224T130000Z"
            run.mkdir(parents=True)
            (run / "morning_receipt.json").write_text(json.dumps({"status": "NO_GAMES"}))
            self.assertEqual(cert.check(run)["status"], "PASS")

    def test_no_eligible_pregame_games_passes_and_is_counted_apart(self):
        """Owner decision 2026-12-28: a refresh whose games have all started is an explicit clean receipt."""
        with tempfile.TemporaryDirectory() as d:
            run = Path(d) / "daily" / "NHL" / "runs" / "2026-12-27" / "20261227T223133Z"
            run.mkdir(parents=True)
            (run / "morning_receipt.json").write_text(json.dumps({"status": "NO_ELIGIBLE_PREGAME_GAMES",
                                                                  "slate_mode": "PARTIAL"}))
            rep = cert.check(run)
            self.assertEqual((rep["status"], rep["slate_mode"]), ("PASS", "PARTIAL"))
            (run / "morning_receipt.json").write_text(json.dumps({"status": "NO_GAMES"}))
            self.assertEqual(cert.check(run)["slate_mode"], "NONE")


if __name__ == "__main__":
    unittest.main()
