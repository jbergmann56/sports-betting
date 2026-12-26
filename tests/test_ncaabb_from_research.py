"""Synthetic tests for the Phase 4 board -> shared-contract translator (no scoring, data or DB)."""
from __future__ import annotations

import copy
import csv
import tempfile
import unittest
from pathlib import Path

from gambling.betsheets.ncaabb import from_research as fr
from gambling.betsheets.ncaabb import master_sheet as ms
from gambling.betsheets.ncaabb.running_cash import BASE_HEADERS
from gambling.scoring.sheet import COLUMNS

PERIOD = ["4W bets", "4W P&L ($)", "YTD bets from 2026-09-19", "YTD P&L ($) from 2026-09-19"]
BOARD_FIELDS = ["game_id", "espn_game_id", "game_date", "start_time_utc", "tip", "away_team", "home_team",
                "season_week", "neutral_site", "tip_source", "capture_state", "away_spread", "home_spread",
                "spread_away_odds", "spread_home_odds", "away_moneyline", "home_moneyline", "total_line",
                "over_odds", "under_odds", "block_reason", "spread_source", "spread_time_status",
                "moneyline_source", "moneyline_time_status", "total_source", "total_time_status"]
SRC = "User pasted Bovada prices; original quote time unknown"


def game(n, away, home, block="", ml=("-150", "130")):
    return dict(game_id=f"ESPN_40{n}", espn_game_id=f"40{n}", game_date="2026-12-18",
                start_time_utc="2026-12-19T00:00:00Z", tip="6:00 PM", away_team=away, home_team=home,
                season_week="7", neutral_site="False", tip_source="ESPN schedule", capture_state="unverified",
                away_spread="-3", home_spread="3", spread_away_odds="EVEN", spread_home_odds="-120",
                away_moneyline=ml[0], home_moneyline=ml[1], total_line="150.5", over_odds="-115",
                under_odds="-105", block_reason=block, spread_source=SRC, spread_time_status="Unverified",
                moneyline_source=SRC, moneyline_time_status="Unverified", total_source=SRC,
                total_time_status="Unverified")


def contracts(g, history=True):
    """Twelve payload rows in export order for one board game; V4 evaluates only Away/Over."""
    rows = []
    gid, away, home = g["game_id"], g["away_team"], g["home_team"]
    for market, sides, lines, odds in [
        ("Spread", ("Away", "Home"), (-3.0, 3.0), (100.0, -120.0)),
        ("Moneyline", ("Away", "Home"), (None, None), tuple(float(g[k]) if g[k] else None for k in
                                                              ("away_moneyline", "home_moneyline"))),
        ("Total", ("Over", "Under"), (150.5, 150.5), (-115.0, -105.0)),
    ]:
        for i, side in enumerate(sides):
            team = away if i == 0 else home
            bet = f"{side} {lines[i]:g}" if market == "Total" else (
                f"{team} ML" if market == "Moneyline" else f"{team} {lines[i]:+g}")
            for model in ("V4", "V5"):
                tier = seg = p = push = ev = full = adj = basis = new = tr = level = None
                if odds[i] is None:
                    status = "NOT OFFERED"
                elif g["block_reason"]:
                    status = "BLOCKED - " + g["block_reason"]
                elif model == "V4" and i == 1:
                    status = "NOT EVALUATED BY MODEL"
                elif model == "V4":
                    status, tier, seg, p, push, ev, full, adj = (
                        "RESEARCH ONLY - quote timing unverified", "Lean", "SEG_A", 0.6, 0.0, 0.05, 0.03, 0.0)
                    basis, new = "Refund-adjusted", "New positive"
                elif market == "Total":
                    status, tier, seg, p, full = "UNSCORED - push estimate missing", "Shadow", "S5", 0.55, 0.01
                else:
                    status, tier, seg, p, push, ev, full = ("RESEARCH ONLY - shadow", "Shadow", "S5", 0.52, 0.0,
                                                            -0.01, 0.0)
                    basis = "Refund-adjusted"
                if market == "Moneyline" and odds[i] is not None and model == "V4":
                    tr = 0.02
                row = [g["tip"], f"{away} / {home}", market, side, bet, lines[i], odds[i], model, tier, p, push,
                       ev, basis, full, adj, status, new, seg, tr, level, None, None, None, None, gid, None]
                if history:
                    row += [3, 12.5, 7, -4.25] if model == "V4" and ev is not None else [None] * 4
                rows.append(row)
    return rows


def comparison(rows, values=(1, 2.5, 4, -3.0, 5, 6.0, 9, 1.5)):
    """Like the real comparer: unscored or blocked contracts get eight Nones, never zeros."""
    return [list(values) if r[11] is not None else [None] * 8 for r in rows]


def make_payload(games, history=True, comparisons=False):
    rows = [r for g in games for r in contracts(g, history)]
    headers = list(BASE_HEADERS) + (PERIOD if history else [])
    payload = dict(boardDate="2026-12-18", headers=headers, allContracts=rows, cashAsOf="2026-12-17",
                   positiveSignals=[r for r in rows if r[11] is not None and r[11] > 0], receipts=[
                       [g["game_id"], g["start_time_utc"], "ESPN schedule", "2026-12-18T15:00:00Z",
                        "Pre-tip forecast • pasted quote time unverified"] for g in games])
    if history:
        payload["cashCoverage"] = dict(first="2026-11-20", stopExclusive="2026-12-18", yearStart="2026-09-19",
                                       yearComplete=True, cutoff="2026-12-17T23:59:00-06:00")
    if comparisons:
        payload["comparisons"] = comparison(rows)
        payload["comparisonHeaders"] = [g + " " + f for g in ("Retro segment", "Similar") for f in headers[26:30]]
    return payload


class Base(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.dir = Path(tmp.name)
        self.games = [game(1, "Alpha", "Beta"), game(2, "Gamma", "Delta", block="Missing rating", ml=("", ""))]

    def board(self, games=None, fields=None):
        path = self.dir / "board.csv"
        with path.open("w", newline="", encoding="utf-8") as fh:
            w = csv.DictWriter(fh, fieldnames=fields or BOARD_FIELDS, extrasaction="ignore")
            w.writeheader()
            w.writerows(games or self.games)
        return path

    def run_translate(self, payload=None, games=None, **kw):
        payload = payload or make_payload(self.games, **kw)
        return fr.translate(payload, self.board(games))


class Translation(Base):
    def test_one_to_one_in_payload_order_with_every_contract_key(self):
        payload = make_payload(self.games)
        out = fr.translate(payload, self.board())
        self.assertEqual(len(out), 24)
        self.assertEqual([r["event_id"] for r in out], [r[24] for r in payload["allContracts"]])
        self.assertEqual([r["model_label"] for r in out], [r[7] for r in payload["allContracts"]])
        for r in out:
            self.assertTrue(set(COLUMNS) <= set(r))
            self.assertTrue(set(fr.EXTRA_KEYS) <= set(r))
            self.assertIs(r["release_wager_authorized"], False)
            self.assertEqual(r["original_authorization"], "MANUAL_UNVERIFIED")
        self.assertEqual({r["model_release_id"] for r in out}, set(fr.RELEASES.values()))

    def test_scored_v4_row_fields(self):
        r = next(x for x in self.run_translate() if x["event_id"] == "ESPN_401" and x["market"] == "Spread"
                 and x["side"] == "Away" and x["model_label"] == "V4")
        self.assertEqual((r["sport"], r["away"], r["home"], r["selection"], r["line"], r["american_odds"]),
                         ("NCAABB", "Alpha", "Beta", "Alpha", -3, 100))
        self.assertEqual(r["start_time_utc"], "2026-12-19T00:00:00Z")
        self.assertEqual(r["start_time_ct"], "2026-12-18 06:00 PM CT")
        self.assertEqual((r["model_release_id"], r["release_role"], r["status"], r["model_status"]),
                         ("NCAABB_V4_PROD_THROUGH2025", "CHAMPION", "RESEARCH_ONLY", "CONDITIONAL_SCORED"))
        self.assertEqual((r["original_tier"], r["structural_segment"], r["probability_basis"]),
                         ("Lean", "SEG_A", "conditional"))
        self.assertEqual((r["p_win"], r["p_push"], r["ev"], r["ev_basis"], r["full_kelly"], r["adjusted_kelly"]),
                         (0.6, 0.0, 0.05, "Refund-adjusted", 0.03, 0.0))
        self.assertEqual((r["new_vs_previous"], r["quote_status"], r["bookmaker"]),
                         ("New positive", "UNVERIFIED_PASTED", "Bovada"))
        self.assertIsNone(r["quote_as_of_utc"])
        self.assertEqual(r["bet"], "Alpha -3")

    def test_every_status_kept_explicit(self):
        out = self.run_translate()
        by = {}
        for r in out:
            by.setdefault(r["status"], []).append(r)
        self.assertEqual(set(by), {"RESEARCH_ONLY", "NOT_EVALUATED_BY_MODEL", "UNSCORED", "BLOCKED",
                                   "QUOTE_NOT_OFFERED"})
        for r in by["NOT_EVALUATED_BY_MODEL"]:
            self.assertEqual((r["original_tier"], r["model_label"], r["ev"], r["p_win"]), ("NONE", "V4", None, None))
        for r in by["BLOCKED"] + by["QUOTE_NOT_OFFERED"]:
            self.assertIsNone(r["ev"])
            self.assertIsNone(r["p_win"])
            self.assertIsNone(r["probability_basis"])
        self.assertTrue(all(r["event_id"] == "ESPN_402" for r in by["BLOCKED"]))
        self.assertTrue(all(r["status_reason"] == "Missing rating" for r in by["BLOCKED"]))
        # A V5 row with a probability but no push estimate stays UNSCORED, never assumed.
        unscored = by["UNSCORED"][0]
        self.assertEqual((unscored["model_label"], unscored["market"], unscored["ev"]), ("V5", "Total", None))
        self.assertEqual(unscored["p_win"], 0.55)
        self.assertEqual(unscored["status_reason"], "push estimate missing")

    def test_v5_shadow_release_and_role(self):
        v5 = [r for r in self.run_translate() if r["model_label"] == "V5" and r["status"] == "RESEARCH_ONLY"]
        self.assertTrue(v5)
        for r in v5:
            self.assertEqual((r["model_release_id"], r["release_role"]),
                             ("NCAABB_V5_PROSPECTIVE_SHADOW", "SHADOW"))
            self.assertEqual(r["adjusted_kelly_null_reason"], "V5 adjusted Kelly unavailable")
            self.assertIn("Shadow only", r["history_note"])
            self.assertIsNone(r["four_pnl"])

    def test_external_ev_and_cash_labels_from_verified_history_only(self):
        out = self.run_translate(comparisons=True)
        v4 = next(r for r in out if r["model_label"] == "V4" and r["ev"] is not None and r["market"] == "Spread")
        self.assertEqual((v4["four_bets"], v4["four_pnl"], v4["year_bets"], v4["year_pnl"]), (3, 12.5, 7, -4.25))
        self.assertEqual((v4["cash_as_of"], v4["cash_start"]), ("2026-12-17", "2026-09-19"))
        self.assertIn("Tracked YTD from 2026-09-19", v4["history_note"])
        self.assertIn("through 2026-12-17", v4["history_note"])
        ml = next(r for r in out if r["model_label"] == "V4" and r["market"] == "Moneyline" and r["side"] == "Away"
                  and r["event_id"] == "ESPN_401")
        self.assertEqual(ml["external_ev"], 0.02)
        self.assertEqual(next(r for r in out if r["market"] == "Total")["external_ev"], None)

    def test_comparison_note_is_research_only_and_never_becomes_cash(self):
        out = self.run_translate(comparisons=True)
        # A row with no verified history carries comparison cohorts only as note text.
        v5 = next(r for r in out if r["model_label"] == "V5" and r["status"] == "RESEARCH_ONLY")
        self.assertEqual((v5["four_bets"], v5["four_pnl"], v5["year_bets"], v5["year_pnl"]), (None,) * 4)
        note = v5["comparison_note"]
        self.assertIn("Research only", note)
        self.assertIn("Retro segment 4W: 1 bets +$2.50; YTD: 4 bets -$3.00", note)
        self.assertIn("Similar 4W: 5 bets +$6.00; YTD: 9 bets +$1.50", note)
        blocked = next(r for r in out if r["status"] == "BLOCKED")
        self.assertIn("comparison unavailable", blocked["comparison_note"])
        self.assertIn("History unavailable", blocked["history_note"])

    def test_no_history_no_comparisons(self):
        out = self.run_translate(history=False)
        for r in out:
            self.assertEqual((r["four_bets"], r["four_pnl"], r["year_bets"], r["year_pnl"]), (None,) * 4)
            self.assertEqual((r["cash_as_of"], r["cash_start"], r["comparison_note"]), (None, None, None))
            self.assertIn("No verified original account history", r["history_note"])

    def test_incomplete_year_coverage_is_labeled(self):
        payload = make_payload(self.games)
        payload["cashCoverage"]["yearComplete"] = False
        v4 = next(r for r in self.run_translate(payload) if r["model_label"] == "V4" and r["ev"] is not None)
        self.assertIn("Incomplete reporting coverage", v4["history_note"])

    def test_feeds_master_sheet_unchanged(self):
        out = self.run_translate()
        sheet = ms.build([{k: ("" if v is None else v) for k, v in r.items()} for r in out])
        # Positive EV contracts only (V4 Away/Over on the unblocked game, one per market).
        self.assertEqual(len(sheet), 3)
        self.assertEqual({r["Model"] for r in sheet}, {"NCAABB_V4_PROD_THROUGH2025"})
        self.assertTrue(all(r["Qualification"] != "Production-qualified" for r in sheet))


class Rejections(Base):
    def assert_rejects(self, payload=None, games=None, fields=None, text=""):
        payload = payload or make_payload(self.games)
        with self.assertRaisesRegex(ValueError, text):
            fr.translate(payload, self.board(games, fields))

    def test_duplicate_side(self):
        p = make_payload(self.games)
        p["allContracts"][1] = list(p["allContracts"][0])
        self.assert_rejects(p, text="duplicate side")

    def test_missing_contract_rows(self):
        p = make_payload(self.games)
        del p["allContracts"][-1]
        self.assert_rejects(p, text="expected 24 contracts")

    def test_unknown_game_id(self):
        p = make_payload(self.games)
        for r in p["allContracts"][:12]:
            r[24] = "ESPN_999"
        self.assert_rejects(p, text="not in board.csv")

    def test_price_differs_from_board(self):
        p = make_payload(self.games)
        p["allContracts"][0][6] = -110.0
        self.assert_rejects(p, text="line/odds differ")

    def test_line_differs_from_board(self):
        p = make_payload(self.games)
        p["allContracts"][0][5] = -4.0
        self.assert_rejects(p, text="line/odds differ|bet text")

    def test_matchup_differs_from_board(self):
        p = make_payload(self.games)
        p["allContracts"][0][1] = "Alpha / Other"
        self.assert_rejects(p, text="matchup or tip")

    def test_duplicate_game_in_board_csv(self):
        self.assert_rejects(games=self.games + [self.games[0]], text="duplicate game_id")

    def test_board_csv_header_schema(self):
        self.assert_rejects(fields=[f for f in BOARD_FIELDS if f != "start_time_utc"], text="lacks required columns")

    def test_espn_id_must_match_game_id(self):
        bad = [dict(self.games[0], espn_game_id="777"), self.games[1]]
        self.assert_rejects(games=bad, text="is not ESPN_777")

    def test_tip_must_match_utc(self):
        bad = [dict(self.games[0], tip="7:00 PM"), self.games[1]]
        self.assert_rejects(games=bad, text="differ from UTC tip")

    def test_payload_header_schema(self):
        p = make_payload(self.games)
        p["headers"][4] = "Pick"
        self.assert_rejects(p, text="26 Phase 4 board headers")
        p = make_payload(self.games)
        p["headers"][-1] = "Mystery"
        self.assert_rejects(p, text="unexpected period header")

    def test_ytd_header_start_must_match_coverage(self):
        p = make_payload(self.games)
        p["cashCoverage"]["yearStart"] = "2026-01-01"
        self.assert_rejects(p, text="differs from verified coverage start")

    def test_row_width_must_match_headers(self):
        p = make_payload(self.games)
        p["allContracts"][0] = p["allContracts"][0][:-1]
        self.assert_rejects(p, text="header width")

    def test_scored_row_needs_probability(self):
        p = make_payload(self.games)
        row = next(r for r in p["allContracts"] if r[11] is not None)
        row[9] = None
        self.assert_rejects(p, text="lacks EV or a valid conditional probability")

    def test_unscored_row_cannot_carry_ev(self):
        p = make_payload(self.games)
        row = next(r for r in p["allContracts"] if r[15].startswith("UNSCORED"))
        row[11] = 0.1
        self.assert_rejects(p, text="carries an EV")

    def test_unknown_status(self):
        p = make_payload(self.games)
        p["allContracts"][0][15] = "PASS"
        self.assert_rejects(p, text="unknown status")

    def test_comparisons_must_align(self):
        p = make_payload(self.games, comparisons=True)
        p["comparisons"].pop()
        self.assert_rejects(p, text="one 8-value list per contract")

    def test_positive_signals_must_match(self):
        p = make_payload(self.games)
        p["positiveSignals"] = copy.deepcopy(p["positiveSignals"])[:-1]
        self.assert_rejects(p, text="positiveSignals")

    def test_inputs_not_mutated(self):
        p = make_payload(self.games, comparisons=True)
        before = copy.deepcopy(p)
        fr.translate(p, self.board())
        self.assertEqual(p, before)


if __name__ == "__main__":
    unittest.main()
