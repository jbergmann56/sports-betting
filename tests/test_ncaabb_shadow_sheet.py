"""Research-only comparison worksheet in master_betsheet_pos_ev.xlsx (synthetic rows, no network/DB).

The worksheet appears only when rows carry a verified ``comparison_bundle_sha256``; the master sheet, its CSV
and its columns are unchanged either way. XLSX checks skip when openpyxl is not installed.
"""
from __future__ import annotations

import csv
import importlib.util
import io
import tempfile
import unittest
from pathlib import Path

from gambling.betsheets.ncaabb import master_sheet as ms

SHA = "a" * 64
BASE = dict(
    sport="NCAABB", start_time_utc="2026-12-30T23:00:00+00:00", start_time_ct="2026-12-30 05:00 PM CT",
    away="Away U", home="Home U", bookmaker="Bovada", quote_status="OFFERED_PREGAME",
    model_release_id="NCAABB_V4_PROD_THROUGH2025", recorded_role="CHAMPION", original_tier="Lean",
    ev_basis="UNCONDITIONAL", status="QUALIFIED_NOT_WAGER_AUTHORIZED", new_vs_previous="NEW",
    quote_as_of_utc="2026-12-30T21:00:00+00:00",
)
# V4 positive, with both comparisons
V4_POS = {**BASE, "event_id": "E1", "quote_id": "BOVADA:E1_Moneyline_Away", "market": "Moneyline", "side": "Away",
          "selection": "Away U", "line": "", "american_odds": "-150", "p_win": "0.6", "ev": "0.005",
          "comparison_bundle_sha256": SHA, "v5_shadow_status": "AVAILABLE_RESEARCH_ONLY",
          "v5_shadow_release": "NCAABB_V5_PROSPECTIVE_SHADOW", "v5_shadow_snapshot_id": "snap1",
          "v5_shadow_model_sha256": "b" * 64, "v5_shadow_data_cutoff_utc": "2026-12-30T20:00:00+00:00",
          "v5_shadow_probability": 0.61, "v5_shadow_tier": "Lean", "v5_shadow_ev": 0.02,
          "v5_shadow_full_kelly": 0.01, "trank_forecast_status": "AVAILABLE_RESEARCH_BENCHMARK",
          "trank_probability": 0.62, "external_ev": 0.033, "trank_forecast_as_of_utc": "2026-12-30T19:00:00+00:00"}
# V4 non-positive but V5-only positive: must appear on the comparison sheet only
V5_ONLY = {**BASE, "event_id": "E2", "quote_id": "BOVADA:E2_Spread_Home", "market": "Spread", "side": "Home",
           "selection": "Home U", "line": "-3.0", "american_odds": "-110", "ev": "-0.01",
           "comparison_bundle_sha256": SHA, "v5_shadow_status": "AVAILABLE_RESEARCH_ONLY",
           "v5_shadow_probability": 0.58, "v5_shadow_tier": "Lean", "v5_shadow_ev": 0.04}
# Bundle supplied but no record for this side
UNAVAILABLE = {**BASE, "event_id": "E3", "quote_id": "BOVADA:E3_Total_Over", "market": "Total", "side": "Over",
               "selection": "Over", "line": "140.5", "american_odds": "-110", "ev": "0.0",
               "comparison_bundle_sha256": SHA, "v5_shadow_status": "UNAVAILABLE"}
# No bundle on this row
PLAIN = {**BASE, "event_id": "E4", "quote_id": "BOVADA:E4_Moneyline_Home", "market": "Moneyline", "side": "Home",
         "selection": "Home U", "line": "", "american_odds": "+120", "ev": "0.01"}
HAS_OPENPYXL = importlib.util.find_spec("openpyxl") is not None


class BuildComparisonsTests(unittest.TestCase):
    def test_every_side_with_verified_sha_is_listed_without_interpolation(self):
        out = ms.build_comparisons([PLAIN, V4_POS, V5_ONLY, UNAVAILABLE])
        self.assertEqual({r["Quote ID"] for r in out}, {"BOVADA:E1_Moneyline_Away", "BOVADA:E2_Spread_Home",
                                                        "BOVADA:E3_Total_Over"})
        by = {r["Quote ID"]: r for r in out}
        v5 = by["BOVADA:E2_Spread_Home"]
        self.assertEqual((v5["V5 Shadow Probability"], v5["V5 Shadow EV"], v5["V5 Shadow Tier"]), (0.58, 0.04, "Lean"))
        self.assertEqual(v5["V5 Shadow Full Kelly"], ms.DASH)  # absent stays a dash, never derived
        self.assertEqual((v5["T-Rank Status"], v5["T-Rank External EV"], v5["T-Rank Probability"]),
                         (ms.DASH, ms.DASH, ms.DASH))
        both = by["BOVADA:E1_Moneyline_Away"]
        self.assertEqual((both["T-Rank Probability"], both["T-Rank External EV"]), (0.62, 0.033))
        self.assertEqual(by["BOVADA:E3_Total_Over"]["V5 Shadow Status"], "UNAVAILABLE")
        self.assertEqual(by["BOVADA:E3_Total_Over"]["V5 Shadow Probability"], ms.DASH)
        for r in out:
            self.assertEqual(r["Research Only"], "Research only")
            self.assertIn("not wager-authorized", r["Authority"])
            self.assertEqual(r["Comparison Bundle SHA256"], SHA)

    def test_unverified_sha_is_not_a_comparison(self):
        for bad in ("", None, "A" * 64, "a" * 63, "g" * 64):
            self.assertEqual(ms.build_comparisons([{**V4_POS, "comparison_bundle_sha256": bad}]), [])

    def test_external_ev_without_available_trank_status_is_not_shown(self):
        row = {**V4_POS, "trank_forecast_status": "UNAVAILABLE"}
        self.assertEqual(ms.build_comparisons([row])[0]["T-Rank External EV"], ms.DASH)

    def test_master_positive_set_ignores_v5_only_positives(self):
        self.assertEqual([r["Contract ID"] for r in ms.build([V4_POS, V5_ONLY, UNAVAILABLE])],
                         [ms.contract_id(V4_POS)])


@unittest.skipUnless(HAS_OPENPYXL, "openpyxl not installed")
class WorkbookTests(unittest.TestCase):
    def _write(self, rows):
        """Returns ({sheet name: rows of values}, CSV rows); the workbook handle is closed before cleanup."""
        from openpyxl import load_workbook
        with tempfile.TemporaryDirectory() as tmp:
            run = Path(tmp)
            ms.write(run, rows, run_id="r1")
            wb = load_workbook(io.BytesIO((run / "master_betsheet_pos_ev.xlsx").read_bytes()))
            try:
                sheets = {ws.title: list(ws.iter_rows(values_only=True)) for ws in wb.worksheets}
            finally:
                wb.close()
            with open(run / "master_betsheet_pos_ev.csv", newline="", encoding="utf-8") as fh:
                return sheets, list(csv.reader(fh))

    def test_sheet_added_with_every_side_and_master_unchanged(self):
        sheets, csv_rows = self._write([V4_POS, V5_ONLY, UNAVAILABLE, PLAIN])
        self.assertEqual(list(sheets), ["master_betsheet_pos_ev", "Notes", ms.COMPARISON_SHEET])
        cs = sheets[ms.COMPARISON_SHEET]
        self.assertEqual(list(cs[0]), ms.COMPARISON_LABELS)
        self.assertEqual(len(cs) - 1, 3)
        master = sheets["master_betsheet_pos_ev"]
        self.assertEqual(list(master[0]), ms.LABELS)
        self.assertEqual(len(master) - 1, 2)  # V4_POS and PLAIN (positive EV); V5-only is not promoted
        self.assertEqual(len(csv_rows) - 1, 2)

    def test_absent_bundle_leaves_workbook_without_comparison_sheet(self):
        sheets, _ = self._write([PLAIN])
        self.assertEqual(list(sheets), ["master_betsheet_pos_ev", "Notes"])

    def test_csv_identical_with_and_without_comparison_sheet(self):
        def strip(r):
            return {k: v for k, v in r.items() if k != "comparison_bundle_sha256"}
        _, with_bundle = self._write([V4_POS, V5_ONLY])
        _, without = self._write([strip(V4_POS), strip(V5_ONLY)])
        self.assertEqual(with_bundle, without)


if __name__ == "__main__":
    unittest.main()
