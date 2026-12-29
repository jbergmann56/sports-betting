"""Publication verification opens the real published files (gambling.ops.verify_publication); synthetic data."""
import csv
import json
import os
import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path
from unittest import mock

from openpyxl import Workbook

from gambling.ops import health
from gambling.ops.verify_publication import verify
from gambling.pipeline import current_copy

NOW = datetime(2026, 12, 29, 14, tzinfo=timezone.utc)
COLS = ["game", "market", "ev", "nba_cash_4w_bets", "nba_cash_4w_pnl", "nba_cash_import_id", "nba_cash_link_run_id"]
ROWS = [["A@B", "Spread", "0.03", "3", "12.50", "8", "8"], ["C@D", "Total", "-0.01", "", "", "8", "8"]]


def make_run(root: Path, name="R1", rows=ROWS, xlsx_rows=None):
    run = root / "daily" / "NBA" / "runs" / name
    run.mkdir(parents=True)
    with open(run / "betsheet_v1.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(COLS)
        w.writerows(rows)
    wb = Workbook()
    ws = wb.active
    ws.append(["NBA betsheet"])                      # a title row above the header, as the real workbooks have
    ws.append(COLS)
    for r in (xlsx_rows or rows):
        ws.append([float(v) if v.replace(".", "").replace("-", "").isdigit() else (v or None) for v in r])
    wb.save(run / "betsheet_v1.xlsx")
    return run


def receipt(root: Path, run_folder: str, import_id=8):
    d = root / "reports" / "cash_receipts" / "NBA"
    d.mkdir(parents=True, exist_ok=True)
    (d / "latest.json").write_text(json.dumps({"run_folder": run_folder, "accounts_import_id": import_id,
                                               "accounts_link_run_id": 8, "freshness_status": "CURRENT"}),
                                   encoding="utf-8")


class VerifyPublication(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.d = Path(self.tmp.name)
        self.drive = self.d / "drive"
        self.drive.mkdir()
        self.env = mock.patch.dict(os.environ, {"GAMBLING_DRIVE_DAILY": str(self.drive)})
        self.env.start()

    def tearDown(self):
        self.env.stop()
        self.tmp.cleanup()

    def publish(self, run):
        return current_copy.publish(self.d / "daily", "NBA", run, wait=0)

    def test_consistent_publication_passes_every_layer(self):
        run = make_run(self.d)
        self.publish(run)
        receipt(self.d, "R1")
        r = verify(self.d, "NBA", now=NOW)
        self.assertEqual(r["status"], "PASS", r["failures"])
        self.assertEqual((r["rows"], r["cash_columns_compared"]), (2, 4))
        self.assertEqual(r["checks"]["drive_copy"], "PASS")
        self.assertEqual(r["cloud_sync"], "NOT_VERIFIED")

    def test_workbook_cash_cell_differing_from_csv_fails(self):
        bad = [list(ROWS[0]), list(ROWS[1])]
        bad[0][4] = "12.49"
        run = make_run(self.d, xlsx_rows=bad)
        self.publish(run)
        receipt(self.d, "R1")
        r = verify(self.d, "NBA", now=NOW)
        self.assertEqual(r["checks"]["workbook_equals_csv"], "FAIL")
        self.assertIn("1 cash cells differ", r["failures"][0])

    def test_stale_pointer_and_receipt_for_another_run_fail(self):
        self.publish(make_run(self.d, "OLD"))
        receipt(self.d, "NEW")
        r = verify(self.d, "NBA", now=NOW)
        self.assertEqual(r["checks"]["receipt"], "FAIL")
        self.assertIn("not the published run", " ".join(r["failures"]))

    def test_import_id_on_the_sheet_must_match_the_receipt(self):
        self.publish(make_run(self.d))
        receipt(self.d, "R1", import_id=9)
        self.assertIn("sheet import/link run differs from the receipt", verify(self.d, "NBA", now=NOW)["failures"])

    def test_tampered_current_copy_and_missing_cash_columns_fail(self):
        run = make_run(self.d)
        self.publish(run)
        (self.d / "daily" / "NBA" / "NBA_betsheet_all_current.csv").write_text("game\nA@B\n", encoding="utf-8")
        r = verify(self.d, "NBA", now=NOW)
        self.assertEqual(r["checks"]["hashes"], "FAIL")
        self.assertEqual(r["checks"]["cash_columns_present"], "FAIL")

    def test_locked_copy_is_labelled_with_its_age_not_presented_as_new(self):
        self.publish(make_run(self.d, "R0"))
        real = current_copy._swap
        locked = lambda src, dest, wait: "LOCKED" if dest.name.endswith(".xlsx") else real(src, dest, wait)
        with mock.patch.object(current_copy, "_swap", side_effect=locked):
            self.publish(make_run(self.d, "R1"))
        receipt(self.d, "R1")
        r = verify(self.d, "NBA", now=NOW)
        self.assertEqual(r["checks"]["locked_copies"], "ATTENTION")
        self.assertTrue(any("LOCKED, previous version kept" in w for w in r["warnings"]))

    def test_no_pointer_is_no_publication(self):
        self.assertEqual(verify(self.d, "NHL", now=NOW)["status"], "NO_PUBLICATION")

    def test_health_summary_carries_the_publication_check(self):
        self.publish(make_run(self.d))
        receipt(self.d, "R1")
        out = health.write(self.d, drive=self.d / "status", now=NOW, verify_sport="NBA")
        self.assertEqual(out["publication"]["status"], "PASS")
        h = json.loads((self.d / "status" / "health.json").read_text(encoding="utf-8"))
        nba = next(s for s in h["sports"] if s["sport"] == "NBA")
        self.assertEqual(nba["publication_check"], "PASS")
        self.assertTrue((self.d / "status" / "publication_NBA.json").is_file())


if __name__ == "__main__":
    unittest.main()


class WindowsDefaultsStayOnWindows(unittest.TestCase):
    def test_a_relative_folder_named_like_the_drive_path_is_never_written_off_windows(self):
        if os.name == "nt":
            self.skipTest("Windows uses the real Drive folder")
        with tempfile.TemporaryDirectory() as d:
            cwd = os.getcwd()
            os.chdir(d)
            try:
                Path(r"G:\My Drive\Analytics\Gambling").mkdir()     # what a weekly-report test can leave behind
                with mock.patch.dict(os.environ, {}, clear=False):
                    os.environ.pop("GAMBLING_DRIVE_DAILY", None)
                    out = health.write(Path(d) / "data", now=NOW)
                    run = make_run(Path(d) / "data")
                    pub = current_copy.publish(Path(d) / "data" / "daily", "NBA", run, wait=0)
                self.assertIsNone(out["drive"])
                self.assertEqual(pub["drive_mirror"], {"status": "NO_DRIVE_FOLDER"})
                self.assertEqual(list(Path(r"G:\My Drive\Analytics\Gambling").iterdir()), [])
            finally:
                os.chdir(cwd)
