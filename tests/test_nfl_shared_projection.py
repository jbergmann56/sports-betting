"""The compact NFL board must be another projection of the recorded full sheet."""
import copy
import json
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

from gambling import cli
from gambling.pipeline.nfl_view import review_rows
from scripts import nfl_inline
from tests.test_nfl_phase4 import board


def fixture():
    rows = board()
    for r in rows:
        r.update(nfl_bet_status="NOT_BET as of the 12/22 export",
                 nfl_cash_4w_bets=2, nfl_cash_4w_pnl=0, nfl_cash_4w_status="VERIFIED",
                 nfl_cash_ytd_bets=3, nfl_cash_ytd_pnl=-3.5, nfl_cash_ytd_status="VERIFIED_TRACKED",
                 nfl_cash_ytd_start_ct="2026-09-20", nfl_cash_4w_start_ct="2026-11-23",
                 nfl_cash_4w_end_ct="2026-12-20", nfl_cash_cutoff_utc="2026-12-22T16:11:45Z",
                 nfl_cash_link_run_id=8, nfl_cash_import_id=8,
                 nfl_open_odds=185, nfl_open_line=None, nfl_open_as_of_utc="2026-12-18T01:00:00Z",
                 nfl_open_line_change=None, nfl_open_decimal_change=.15)
    return rows


class Projection(unittest.TestCase):
    def test_v5_sealed_projection(self):
        records = fixture()
        view = review_rows(records, None)
        before = copy.deepcopy((records, view))
        compact = nfl_inline.project(records, view[::-1])
        self.assertEqual(before, (records, view))
        for row in compact:
            self.assertEqual(row["four"], {"bets": 2, "pnl": 0})
            self.assertEqual(row["year"], {"bets": 3, "pnl": -3.5})
            self.assertEqual(row["betStatus"], "NOT_BET as of the 12/22 export")
            self.assertIn("+185", str(row["details"]))
            self.assertIn("+0.150", str(row["details"]))

    def test_missing_coverage_is_not_zero(self):
        records = fixture()
        for row in records:
            row.update(nfl_cash_ytd_status="INCOMPLETE_COVERAGE", nfl_cash_ytd_bets=None, nfl_cash_ytd_pnl=None)
        for row in nfl_inline.project(records, review_rows(records, None)):
            self.assertIsNone(row["year"])
            self.assertEqual(row["four"]["pnl"], 0)

    def test_incompatible_cash_refused(self):
        records = fixture()
        view = review_rows(records, None)
        with self.assertRaises(ValueError):
            nfl_inline.project(records, view, four={"old": {}})
        for status, value in (("NO_VERIFIED_LINKS", 0), ("VERIFIED", float("nan"))):
            records[0].update(nfl_cash_4w_status=status, nfl_cash_4w_pnl=value)
            with self.assertRaises(ValueError):
                nfl_inline.v5_cell(records[0], "4w")

    def test_overlay_falls_back_to_sealed_rows(self):
        records = fixture()
        review = review_rows(records, None)
        meta = dict(inputs=dict(capture_quotes_csv=dict(quote_as_of_utc_min="2026-12-25T13:29:00Z")))
        with tempfile.TemporaryDirectory() as tmp:
            result = nfl_inline.restate(tmp, meta, records, review)
            self.assertIn("no accounts database", result[-1])
            db = Path(tmp) / "accounts/accounts.sqlite"
            db.parent.mkdir()
            db.touch()
            actual = dict(run_id=8, sheet_links=dict(accounts_run_id=8, link_run_id=2))
            with patch("gambling.pipeline.nfl_view.account_snapshot", return_value=(actual, dict(link_run_id=1))):
                result = nfl_inline.restate(tmp, meta, records, review)
            self.assertIn("common link run", result[-1])
            self.assertIs(result[0], records)
            self.assertIs(result[1], review)

    def test_review_drift_rejected(self):
        records = fixture()
        for name in ("4W Bets/P&L", "YTD Bets/P&L", "Opening", "From open", "Bet status"):
            view = review_rows(records, None)
            view[0][name] = "wrong"
            with self.subTest(field=name), self.assertRaises(ValueError):
                nfl_inline.project(records, view)


class Companion(unittest.TestCase):
    def test_version_and_phase8_guards_before_output(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            folder = root / "sealed"
            folder.mkdir()
            meta = dict(pipeline=nfl_inline.V5, run_id="R", week=16)
            (folder / "manifest.json").write_text(json.dumps(meta))
            (folder / "betsheet_interactive.html").write_text('const data={"run":"R","week":16}')
            output = root / "board.html"
            with patch.object(nfl_inline, "verify_saved", return_value=meta):
                for rows, message in (([{}], "ledger columns"), (fixture(), "Phase 8")):
                    (folder / "betsheet_v1.json").write_text(json.dumps(dict(run_id="R", rows=rows)))
                    with self.assertRaisesRegex(ValueError, message):
                        nfl_inline.export_inline(folder, root, output, phase8="unused")
                    self.assertFalse(output.exists())

    def test_exact_folder_no_rescoring_no_overwrite(self):
        with tempfile.TemporaryDirectory() as tmp:
            data = Path(tmp)
            folder = data / "daily/NFL/2026-W16/20261225T133107Z"
            folder.mkdir(parents=True)
            manifest = dict(sport="NFL", run_id=folder.name, week=16, slate_date=folder.parent.name,
                            pipeline="gambling.pipeline.nfl/5", outputs={"rows": 4, "v1": {"rows": 4}})
            (folder / "manifest.json").write_text(json.dumps(manifest))
            dest = data / "daily/NFL/inline/2026-W16/20261225T133107Z.html"
            def write(source, root, output):
                self.assertEqual((source, root), (folder, data))
                self.assertNotIn(folder, output.parents)
                output.write_text("verified")
            with patch.object(nfl_inline, "export_inline", side_effect=write):
                cli._publish_nfl_inline(SimpleNamespace(data_dir=data), folder)
                self.assertEqual(dest.read_text(), "verified")
                dest.write_text("earlier")
                cli._publish_nfl_inline(SimpleNamespace(data_dir=data), folder)
                self.assertEqual(dest.read_text(), "earlier")
