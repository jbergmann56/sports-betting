"""Offline history and chronology controls for NHL V3."""
import unittest
from datetime import date
from xml.etree.ElementTree import fromstring

from v3_history_inputs import components, date_week, formula_text, ledger, rating, shadow_tag, team_fields


class HistoryInputsTest(unittest.TestCase):
    def test_disconnected_prior(self):
        games = [dict(home_team_abbr=a, away_team_abbr=b, home_score=h, away_score=1)
                 for a, b, h in (("A", "B", 3), ("C", "D", 5))]
        teams = list("ABCD")
        self.assertEqual(len(components(games, teams)), 2)
        v = rating(games, teams)
        for team, expected in zip(teams, (1., -1., 2., -2.)):
            self.assertAlmostEqual(v[team], expected)
        current = rating([], teams, [1., -1., 2., -2.])
        self.assertAlmostEqual(current["D"], -2.)

    def test_same_date_and_rolling_cutoffs(self):
        today = date(2023, 1, 12)
        previous = [(date(2023, 1, day), day, 5) for day in range(1, 12)]
        f = team_fields(previous, today)
        self.assertEqual((f["gf_last5"], f["gf_last10"], f["back_to_back"]), (9., 6.5, 1))
        self.assertIsNone(team_fields([], today)["win_pct_before"])
        with self.assertRaises(AssertionError):
            team_fields(previous + [(today, 5, 1)], today)

    def test_shared_formula_relative_and_fixed_dates(self):
        c = fromstring('<c><f t="shared" si="4"/></c>')
        expr = formula_text(c, {"4": (531, "TRUNC(1+(C529-$C$496)/7,0)")}, 532)
        self.assertEqual(expr, "TRUNC(1+(C530-$C$496)/7,0)")
        dates = {"C530": fromstring("<c><v>44485</v></c>"), "C496": fromstring("<c><v>44479</v></c>")}
        self.assertEqual(date_week(expr, dates), 1)
        with self.assertRaises(AssertionError):
            date_week("IF(D159>0,1,0)", dates)

    def test_source_and_clock_exceptions(self):
        rows = ledger("v3_history_issues")
        by_row = {r["source_row"]: r["issue"] for r in rows}
        self.assertEqual(by_row["159"], "pregame_week_unverified")
        self.assertEqual(by_row["731"], "elapsed_week_fallback")
        self.assertEqual(by_row["1460"], "same_row_date_missing")
        self.assertEqual(sum(r["hypothetical_same_row"] == "0" for r in rows), 2)
        detail = ledger("v3_history_detail")
        self.assertEqual(sum(r["input_status"] == "CLOCKS_CLEAR_ONLY" for r in detail), 8)
        self.assertTrue(all(r["enrollment"] == "BLOCKED" for r in detail))

    def test_annual_checks(self):
        rows = ledger("v3_history_annual")
        self.assertEqual(sum(int(r["games"]) for r in rows), 6551)
        self.assertTrue(all(int(r["checks"]) == 46 * int(r["games"]) and float(r["max_error"]) < 1e-8
                            for r in rows))
        self.assertEqual([int(r["prior_groups"]) for r in rows], [1, 4, 1, 1, 1])
        self.assertEqual([int(r["switch"]) for r in rows], [339, 10, 21, 0, 0])
        changes = ledger("v3_history_diagnostics")
        self.assertEqual(len({r["game_id"] for r in changes}), 370)
        self.assertEqual(sum(int(r["sign_flip"]) for r in changes), 88)
        self.assertFalse({r["game_id"] for r in changes} & {r["game_id"] for r in ledger("selected_game_boards")})

    def test_shadow_membership_only(self):
        for margin in (-.25, .25):
            self.assertTrue(shadow_tag(False, 8, margin))
            self.assertFalse(shadow_tag(True, 91, margin))
            self.assertFalse(shadow_tag(False, 7, margin))
            self.assertFalse(shadow_tag(False, 8, margin * 1.01))
        rows = ledger("v3_history_shadow")
        self.assertEqual([int(r["tagged"]) for r in rows], [204, 234, 228])
        self.assertEqual(sum(int(r["gap_only"]) for r in rows), 1256)
        self.assertEqual(sum(int(r["same_prices_clocks_clear"]) for r in rows), 4)
