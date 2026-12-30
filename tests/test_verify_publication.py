"""Publication verification opens the real published files (gambling.ops.verify_publication); synthetic data."""
import csv
import json
import os
import shutil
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
        self.env = mock.patch.dict(os.environ, {"GAMBLING_DRIVE_DAILY": str(self.drive),
                                                "GAMBLING_OPERATIONAL_STATUS": str(self.d / "status-drive")})
        self.env.start()

    def tearDown(self):
        self.env.stop()
        self.tmp.cleanup()

    def publish(self, run):
        # publication time pinned before NOW, so results never depend on the wall clock
        return current_copy.publish(self.d / "daily", "NBA", run, wait=0, now_utc="2026-12-29T13:00:00+00:00")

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
        r = verify(self.d, "NBA", now=NOW)
        self.assertEqual(r["checks"]["receipt_ids"], "FAIL")
        self.assertIn("differs from the receipt", " ".join(r["failures"]))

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
        # P0-3 (Codex, 12/29): this was an overall PASS with a mere ATTENTION before the correction
        self.assertEqual((r["status"], r["checks"]["current_files"]), ("FAIL", "FAIL"))
        self.assertTrue(any("LOCKED, still the copy from R0" in x for x in r["failures"]))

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


class Corrections20261229(VerifyPublication):
    """Codex review of a49a4a2: each of these was reproduced as a PASS before the correction."""

    def ready(self, name="R1", rows=ROWS, receipt_ids=(8, 8)):
        run = make_run(self.d, name, rows=rows)
        self.publish(run)
        d = self.d / "reports" / "cash_receipts" / "NBA"
        d.mkdir(parents=True, exist_ok=True)
        (d / "latest.json").write_text(json.dumps({"run_folder": name, "accounts_import_id": receipt_ids[0],
                                                   "accounts_link_run_id": receipt_ids[1]}), encoding="utf-8")
        return run

    # P0-1 originals
    def test_missing_original_fails(self):
        run = self.ready()
        (run / "betsheet_v1.xlsx").unlink()
        r = verify(self.d, "NBA", now=NOW)
        self.assertEqual((r["status"], r["checks"]["originals"]), ("FAIL", "FAIL"))
        self.assertIn("missing from the run", " ".join(r["failures"]))

    def test_modified_original_fails(self):
        run = self.ready()
        (run / "betsheet_v1.csv").write_text("x\n", encoding="utf-8")
        self.assertEqual(verify(self.d, "NBA", now=NOW)["checks"]["originals"], "FAIL")

    def test_original_differing_from_the_sealed_archive_fails(self):
        from gambling.pipeline import run_archive
        run = make_run(self.d)
        run_archive.seal(run, NOW)
        index = json.loads((run / "run_archive.json").read_text(encoding="utf-8"))
        index["files"] = [dict(f, sha256="0" * 64) if f["path"] == "betsheet_v1.csv" else f for f in index["files"]]
        (run / "run_archive.json").write_text(json.dumps(index), encoding="utf-8")
        self.publish(run)
        receipt(self.d, "R1")
        r = verify(self.d, "NBA", now=NOW)
        self.assertIn("differs from the sealed archive", " ".join(r["failures"]))

    def test_sealed_original_listed_with_its_hash_passes(self):
        from gambling.pipeline import run_archive
        run = make_run(self.d)
        run_archive.seal(run, NOW)
        self.publish(run)
        receipt(self.d, "R1")
        self.assertEqual(verify(self.d, "NBA", now=NOW)["checks"]["originals"], "PASS")

    def test_run_recorded_through_another_data_path_is_found_under_this_data_folder(self):
        from gambling.ops.verify_publication import locate_run
        run = make_run(self.d)
        recorded = r"C:\Github\.worktrees\Sports-Betting\runtime-main-X\data\daily\NBA\runs\R1"
        self.assertEqual(locate_run(recorded, self.d), run)

    def test_inaccessible_run_is_unverifiable_never_pass(self):
        run = self.ready()
        shutil.rmtree(run)
        r = verify(self.d, "NBA", now=NOW)
        self.assertEqual((r["status"], r["checks"]["originals"]), ("PARTIAL", "UNVERIFIABLE"))

    # P0-2 IDs
    def test_blank_ids_on_rows_with_cash_fail(self):
        rows = [r[:5] + ["", ""] for r in ROWS]
        self.ready(rows=rows)
        r = verify(self.d, "NBA", now=NOW)
        self.assertEqual((r["status"], r["checks"]["cash_ids"]), ("FAIL", "FAIL"))
        self.assertIn("blank import/link IDs", " ".join(r["failures"]))

    def test_mixed_ids_fail(self):
        rows = [ROWS[0], ROWS[1][:5] + ["7", "8"]]
        self.ready(rows=rows)
        self.assertIn("mixed IDs", " ".join(verify(self.d, "NBA", now=NOW)["failures"]))

    def test_ids_conflicting_with_the_receipt_fail(self):
        self.ready(receipt_ids=(8, 9))
        r = verify(self.d, "NBA", now=NOW)
        self.assertEqual(r["checks"]["receipt_ids"], "FAIL")

    def test_stale_ids_from_an_older_link_run_fail(self):
        self.ready(rows=[r[:6] + ["8"] for r in ROWS], receipt_ids=(8, 9))   # sheet link run 8, receipt link run 9
        self.assertIn("differs from the receipt", " ".join(verify(self.d, "NBA", now=NOW)["failures"]))

    def test_unavailable_cash_with_blank_ids_is_legitimate(self):
        rows = [r[:3] + ["", "", "", ""] for r in ROWS]
        self.ready(rows=rows)
        r = verify(self.d, "NBA", now=NOW)
        self.assertEqual(r["checks"]["cash_ids"], "NOT_APPLICABLE")
        self.assertEqual(r["status"], "PASS", r["failures"])

    # P0-3 Drive replacement
    def test_locked_drive_copy_fails(self):
        run = make_run(self.d)
        real = current_copy._swap
        locked = lambda src, dest, wait: "LOCKED" if str(self.drive) in str(dest) and dest.suffix == ".xlsx" \
            else real(src, dest, wait)
        with mock.patch.object(current_copy, "_swap", side_effect=locked):
            self.publish(run)
        receipt(self.d, "R1")
        r = verify(self.d, "NBA", now=NOW)
        self.assertEqual((r["status"], r["checks"]["drive_copy"]), ("FAIL", "FAIL"))
        self.assertIn("Drive mirror reported PARTIAL", " ".join(r["failures"]))

    def test_failed_drive_pointer_is_reported(self):
        run = make_run(self.d)
        real = current_copy._write
        fail = lambda dest, text, wait: "LOCKED" if str(self.drive) in str(dest) else real(dest, text, wait)
        with mock.patch.object(current_copy, "_write", side_effect=fail):
            rep = self.publish(run)
        self.assertEqual((rep["drive_mirror"]["status"], rep["drive_mirror"]["pointer"]), ("POINTER_NOT_WRITTEN", "LOCKED"))
        receipt(self.d, "R1")
        self.assertEqual(verify(self.d, "NBA", now=NOW)["checks"]["drive_copy"], "FAIL")

    # P1-1 health
    def test_health_is_not_ok_without_a_passed_check_of_this_publication(self):
        self.ready("R1")
        health.write(self.d, drive=self.d / "s", now=NOW, verify_sport="NBA")       # check of R1: PASS
        self.ready("R2")                                                             # newer publication, unchecked
        health.write(self.d, drive=self.d / "s", now=NOW)
        nba = next(x for x in json.loads((self.d / "s" / "health.json").read_text(encoding="utf-8"))["sports"]
                   if x["sport"] == "NBA")
        self.assertEqual(nba["status"], "ATTENTION")
        self.assertIn("publication check is for R1, not the current publication R2", nba["exceptions"])

    def test_health_shows_a_partial_check(self):
        run = self.ready("R1")
        shutil.rmtree(run)
        health.write(self.d, drive=self.d / "s", now=NOW, verify_sport="NBA")
        nba = next(x for x in json.loads((self.d / "s" / "health.json").read_text(encoding="utf-8"))["sports"]
                   if x["sport"] == "NBA")
        self.assertEqual(nba["status"], "ATTENTION")
        self.assertTrue(any(e.startswith("publication PARTIAL") for e in nba["exceptions"]))

    def test_health_ok_needs_the_pass(self):
        self.ready("R1")
        health.write(self.d, drive=self.d / "s", now=NOW)
        nba = next(x for x in json.loads((self.d / "s" / "health.json").read_text(encoding="utf-8"))["sports"]
                   if x["sport"] == "NBA")
        self.assertIn("publication not verified yet", nba["exceptions"])


class RunIdentity(unittest.TestCase):
    # P1-2: the same NCAAFB publication has one identity everywhere, old receipts included
    def test_daily_betsheet_resolves_to_its_run(self):
        from gambling.ops import run_identity
        self.assertEqual(run_identity(r"C:\data\daily\NCAAFB\2026-12-28\20261228T133004Z_7271d82f\daily_betsheet"),
                         "20261228T133004Z_7271d82f")
        self.assertEqual(run_identity("/x/NBA/runs/R1"), "R1")

    def test_ncaafb_receipt_pointer_check_and_health_agree(self):
        with tempfile.TemporaryDirectory() as d:
            d = Path(d)
            run = d / "daily" / "NCAAFB" / "2026-12-28" / "R7" / "daily_betsheet"
            run.mkdir(parents=True)
            with open(run / "all.csv", "w", newline="", encoding="utf-8") as fh:
                csv.writer(fh).writerows([["game", "YTD bets", "YTD P&L ($)", "Cash import", "Cash link run"],
                                          ["A@B", "3", "1.50", "8", "9"]])
            wb = Workbook()
            wb.active.append(["game", "YTD bets", "YTD P&L ($)", "Cash import", "Cash link run"])
            wb.active.append(["A@B", 3, 1.5, 8, 9])
            wb.save(run / "standardized_betsheet.xlsx")
            with mock.patch.dict(os.environ, {"GAMBLING_DRIVE_DAILY": str(d / "none")}):
                current_copy.publish(d / "daily", "NCAAFB", run, wait=0)
            rdir = d / "reports" / "cash_receipts" / "NCAAFB"
            rdir.mkdir(parents=True)
            (rdir / "latest.json").write_text(json.dumps({"run_folder": "daily_betsheet", "run_id": "R7",   # older form
                                                          "accounts_import_id": 8, "accounts_link_run_id": 9}),
                                              encoding="utf-8")
            r = verify(d, "NCAAFB", now=NOW)
            self.assertEqual((r["published_run"], r["receipt_run"]), ("R7", "R7"))
            self.assertEqual(r["checks"]["workbook_equals_csv"], "PASS")
            self.assertEqual(r["checks"]["receipt_ids"], "PASS")
            self.assertEqual(health.sport_health(d, "NCAAFB", NOW)["published_run"], "R7")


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


class FoundIn20261229Runs(unittest.TestCase):
    """Defects seen in the first unattended runs on a49a4a2 (12/29)."""

    def test_nba_board_slate_folder_and_nhl_scored_folder_resolve_to_their_run(self):
        from gambling.ops import run_identity
        self.assertEqual(run_identity(r"C:\x\data\daily\NBA\runs\2026-12-29\20261229T223010Z\2026-12-29"),
                         "20261229T223010Z")
        self.assertEqual(run_identity(r"data\daily\NHL\runs\2026-12-29\20261229T131321Z\capture\scored"),
                         "20261229T131321Z")
        self.assertEqual(run_identity(r"C:\x\data\daily\NFL\2026-W17\20261229T133107Z"), "20261229T133107Z")

    def test_receipt_stored_with_the_slate_folder_name_matches_its_run(self):
        with tempfile.TemporaryDirectory() as d:
            d = Path(d)
            run = make_run(d, "20261229T223010Z")
            with mock.patch.dict(os.environ, {"GAMBLING_DRIVE_DAILY": str(d / "none")}):
                current_copy.publish(d / "daily", "NBA", run, wait=0)
            r_dir = d / "reports" / "cash_receipts" / "NBA"
            r_dir.mkdir(parents=True)
            (r_dir / "latest.json").write_text(json.dumps({"run_folder": "2026-12-29", "run_id": "20261229T223010Z",
                                                           "accounts_import_id": 8, "accounts_link_run_id": 8}),
                                               encoding="utf-8")
            r = verify(d, "NBA", now=NOW)
            self.assertEqual((r["checks"]["receipt"], r["receipt_run"]), ("PASS", "20261229T223010Z"))

    def test_nhl_positive_ev_workbook_is_compared_with_its_csv(self):
        from gambling.ops.verify_publication import PAIRS
        self.assertEqual(PAIRS["NHL"], ("betsheet_pos_ev_current.xlsx", "betsheet_pos_ev_current.csv"))

    def test_ncaabb_cash_columns_are_written_to_the_published_sheet(self):
        from gambling.betsheets.export import write_csv, write_excel
        from gambling.betsheets.ncaabb.verified_cash import CASH_FIELDS
        from gambling.scoring.sheet import COLUMNS
        row = {c: None for c in COLUMNS}
        row.update(sport="NCAABB", four_bets=2, four_pnl=1.5, year_bets=None, year_pnl=None, cash_as_of="2026-12-29",
                   cash_start="2026-09-20", history_note="Verified cash unavailable: no eligible original V4 row")
        with tempfile.TemporaryDirectory() as d:
            write_csv([row], Path(d) / "betsheet.csv")
            header = (Path(d) / "betsheet.csv").read_text(encoding="utf-8").splitlines()[0].split(",")
            self.assertEqual(header[-len(CASH_FIELDS):], list(CASH_FIELDS))
            write_excel([row], Path(d) / "betsheet.xlsx")
            from openpyxl import load_workbook
            ws = load_workbook(Path(d) / "betsheet.xlsx", read_only=True).worksheets[0]
            cells = [str(v) for r in ws.iter_rows(values_only=True, max_row=5) for v in r if v is not None]
            self.assertIn("four_bets", cells)
            self.assertIn("history_note", cells)
