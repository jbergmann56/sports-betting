"""NFL rules from the ChatGPT Nov 18 workbook audit (docs/handoff/NFL_ARTIFACT_RECONCILIATION_2026-12-24.md).

Synthetic values only. Each test names the historical rule it pins. Rules already covered elsewhere are listed in that
document (exact handicap: test_nfl_v1 / test_nfl_v5_sheet; cash windows and duplicates: test_nba_cash_windows).
"""
import unittest

from gambling.pipeline import nfl_v1 as v1


class OddsConversion(unittest.TestCase):
    def test_american_to_decimal(self):
        self.assertEqual(v1._decimal("+100"), 2.0)
        self.assertEqual(v1._decimal("150"), 2.5)
        self.assertAlmostEqual(v1._decimal("-110"), 1 + 100 / 110)
        for bad in (None, "", "0", "x"):
            self.assertIsNone(v1._decimal(bad))      # missing is missing, never a price of zero


class BaselineEv(unittest.TestCase):
    """nfelo EV at the Bovada price: display only; N/A (None), not zero, when the rule does not allow a value."""

    def row(self, **kw):
        return dict(dict(market="Moneyline", american_odds="+150", line="", nfl_baseline_p_win="0.45"), **kw)

    def test_moneyline_and_half_point_spread(self):
        self.assertAlmostEqual(v1.baseline_ev(self.row()), 0.45 * 1.5 - 0.55)
        self.assertAlmostEqual(v1.baseline_ev(self.row(american_odds="-150", nfl_baseline_p_win="0.6")), 0.0)
        self.assertAlmostEqual(v1.baseline_ev(self.row(market="Spread", line="-3.5", american_odds="-110",
                                                       nfl_baseline_p_win="0.55")), 0.55 * 100 / 110 - 0.45, 6)

    def test_no_value_where_the_historical_rules_forbid_one(self):
        cases = [self.row(market="Spread", line="-3"),        # integer line: push mass not supplied
                 self.row(market="Spread", line=""),          # no line, no exact-handicap match possible
                 self.row(market="Total", line="44.5"),       # nfelo has no totals forecast
                 self.row(nfl_baseline_p_win=""),             # missing calibrated value: N/A, not zero
                 self.row(american_odds="")]
        for r in cases:
            self.assertIsNone(v1.baseline_ev(r), r)


class OpeningPrice(unittest.TestCase):
    def test_move_from_open_uses_decimal_odds_and_signed_line(self):
        opening = {("e1", "Spread", "Home"): dict(line=-3.0, odds=-110, as_of="2026-12-20T15:00:00Z")}
        out = v1._opening(dict(event_id="e1", market="Spread", side="Home", line="-3.5", american_odds="+100"), opening)
        self.assertEqual(out["nfl_open_line_change"], -0.5)
        self.assertAlmostEqual(out["nfl_open_decimal_change"], 2.0 - (1 + 100 / 110), 6)
        self.assertEqual(v1._opening(dict(event_id="e2", market="Spread", side="Home"), opening), {})


if __name__ == "__main__":
    unittest.main()
