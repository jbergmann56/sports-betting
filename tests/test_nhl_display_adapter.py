import unittest
from copy import deepcopy
from gambling.betsheets.nhl.display_adapter import native_display, normalize


def row(**kw):
    r = dict(game="MIN @ CHI", market="ML", selection="CHI", line="",
             model="Day-0 Champion", forecast_version="test-v1", role="CHAMPION",
             tier="Lean", start_utc="2026-11-29T19:07:00Z", tip_ct="1:07 PM CT",
             internal_ev="0.046", full_kelly_diagnostic="0.0225",
             adjusted_kelly="", puckcast_ev="-0.00875", momentum_ev="",
             actual_pnl_usd="39.27", actual_pnl_per_bet="19.635",
             scoring_status="FROZEN_CHAMPION_PROVISIONAL")
    r.update(kw)
    return r


class NativeDisplayTests(unittest.TestCase):
    def test_mapping_and_preservation(self):
        rows = [row()]
        before = deepcopy(rows)
        n = normalize(rows, slate_date="2026-11-29")[0]
        self.assertEqual(n["baseline_name"], "PuckCast")
        self.assertEqual(n["baseline_ev"], -.00875)
        self.assertEqual(n["actual_segment_pnl"], 39.27)
        self.assertIsNone(n["adjusted_kelly"])
        self.assertEqual(n["internal_ev"], "0.046")
        self.assertEqual(n["original_tier"], "Lean")
        self.assertEqual(rows, before)

    def test_baseline_sort_and_contract_count(self):
        rows = [row(), row(model="Week 8 Structural"),
                row(selection="MIN", puckcast_ev="-0.0495"),
                row(market="OU", selection="Over", line="6", puckcast_ev="")]
        v = native_display(rows, slate_date="2026-11-29", sort="baseline")
        self.assertEqual(v["displayed_signals"], 4)
        self.assertEqual(v["unique_contracts"], 3)
        self.assertEqual([r["baseline_ev"] for r in v["rows"]],
                         [-.00875, -.00875, -.0495, None])
        self.assertEqual(native_display(rows, slate_date="2026-11-29",
                                        only_new=True)["displayed_signals"], 0)

    def test_blocked_and_negative(self):
        rows = [row(internal_ev="", scoring_status="BLOCKED_MISSING_INPUT"),
                row(internal_ev="-0.01"), row()]
        self.assertEqual(native_display(rows, slate_date="2026-11-29")
                         ["displayed_signals"], 1)
        with self.assertRaises(ValueError):
            normalize([row(scoring_status="BLOCKED_MISSING_INPUT")],
                      slate_date="2026-11-29")
