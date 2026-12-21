"""NBA betsheet authoritative fields (2026-12-08): qualification, actual wager status, signal status, explicit
external-baseline status. Three statuses, never conflated."""
import json
import sqlite3
import tempfile
import unittest
from pathlib import Path

from gambling.betsheets import contract as c
from gambling.pipeline.nba_v1 import (DUNKS_NOT_SUPPLIED, bet_status, load_wager_tickets,
                                      mark_signal_status, qualification)


def r(**kw):
    base = dict(event_id="100", away="Boston Celtics", home="Atlanta Hawks", market="Spread", side="Away", line="-5",
                american_odds="-110", model_release_id="NBA_R4_V27_20261030", release_role="CHAMPION",
                status="PASS", ev="", research_ev="", quote_as_of_utc="2026-12-08T23:10:39+00:00")
    return {**base, **kw}


class Qualification(unittest.TestCase):
    def test_vocabulary(self):
        cases = [
            (r(status="PRODUCTION_QUALIFIED", ev="0.06"), "Production-qualified"),
            (r(release_role="CHALLENGER", status="QUALIFIED_NOT_WAGER_AUTHORIZED", ev="0.06"), "Challenger"),
            (r(release_role="SHADOW", status="QUALIFIED_NOT_WAGER_AUTHORIZED", ev="0.06"), "Shadow"),
            (r(status="NOT_EVALUATED_BY_MODEL", research_ev="0.02"), "Research"),
            (r(status="PASS", research_ev="-0.03"), "Pass"),
            (r(status="NOT_EVALUATED_BY_MODEL", research_ev="-0.03"), "Not evaluated"),
            (r(status="BLOCKED"), "Not evaluated"),
        ]
        for row, want in cases:
            with self.subTest(want=want):
                self.assertEqual(qualification(row), want)
                self.assertIn(want, c.QUALIFICATIONS)

    def test_research_signal_on_champion_is_not_production(self):
        self.assertEqual(qualification(r(status="PASS", research_ev="0.04")), "Research")


TICKET = dict(event_id="100", market="Spread", side="Away", line=-5.0, price=-110.0, status="SETTLED", result="WIN",
              placed_utc="2026-12-08T20:00:00+00:00")


class BetStatus(unittest.TestCase):
    def actual(self, tickets, export_to="2026-12-09T05:00:00+00:00"):
        return {"tickets": tickets, "exposure": {"coverage_to": export_to}}

    def test_no_accounts(self):
        self.assertEqual(bet_status(r(), None), "ACCOUNTS_DB_NOT_SUPPLIED")

    def test_exact_contract(self):
        self.assertEqual(bet_status(r(), self.actual([TICKET])), "SETTLED_WIN")
        self.assertEqual(bet_status(r(), self.actual([{**TICKET, "status": "OPEN", "result": None}])), "OPEN")

    def test_other_side_or_market_is_not_this_contract(self):
        self.assertEqual(bet_status(r(side="Home"), self.actual([TICKET])), "NOT_BET")
        self.assertEqual(bet_status(r(market="Total", side="Over"), self.actual([TICKET])), "NOT_BET")

    def test_different_line_or_price_is_stated(self):
        got = bet_status(r(line="-4.5"), self.actual([TICKET]))
        self.assertEqual(got, "SETTLED_WIN (bet at -5 -110)")

    def test_export_older_than_the_quote_names_the_export_date(self):
        # weekly exports: the status says how old the evidence is (export date in Central time) instead of UNKNOWN
        got = bet_status(r(), self.actual([], export_to="2026-12-07T04:31:08+00:00"))
        self.assertEqual(got, "NOT_BET as of the 12/06 export")

    def test_several_tickets(self):
        two = [TICKET, {**TICKET, "result": "LOSS", "placed_utc": "2026-12-08T21:00:00+00:00"}]
        self.assertEqual(bet_status(r(), self.actual(two)), "2 tickets: SETTLED_WIN; SETTLED_LOSS")

    def test_load_tickets_keeps_full_game_singles(self):
        with tempfile.TemporaryDirectory() as d:
            db = Path(d) / "a.sqlite"
            con = sqlite3.connect(db)
            con.execute("CREATE TABLE c_raw_tickets (run_id, sport, bovada_reference, placed_utc, ticket_status, "
                        "bet_type, market, is_live, selection, direction, price_american, result, legs_json)")
            con.execute("CREATE VIEW latest_passed_run AS SELECT 6 AS run_id")
            leg = lambda period="Game": json.dumps([{"event_id": 100, "period": period}])
            rows = [(6, "NBA", "a", "t", "SETTLED", "Single", "Spread", 0, "Boston Celtics -5", "Away", -110, "WIN", leg()),
                    (6, "NBA", "b", "t", "SETTLED", "Single", "Spread", 1, "Boston Celtics -5", "Away", -110, "WIN", leg()),
                    (6, "NBA", "c", "t", "SETTLED", "Parlay", "Spread", 0, "x", "Away", -110, "WIN", leg() + ""),
                    (6, "NBA", "d", "t", "OPEN", "Single", "Total", 0, "Over 217.5", "Over", -110, None,
                     leg("1st Half")),
                    (6, "NBA", "e", "t", "OPEN", "Single", "Total", 0, "Over 217.5", "Over", -110, None, leg())]
            con.executemany("INSERT INTO c_raw_tickets VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)", rows)
            con.commit()
            con.close()
            got = load_wager_tickets(db)
        self.assertEqual([(t["market"], t["side"], t["line"], t["status"]) for t in got],
                         [("Spread", "Away", -5.0, "SETTLED"), ("Total", "Over", 217.5, "OPEN")])


class SignalStatus(unittest.TestCase):
    def test_statuses(self):
        now_rows = [r(side="Away", ev="0.05"), r(side="Home", ev="0.02", american_odds="-105"),
                    r(market="Total", side="Over", ev="0.03"), r(market="Total", side="Under", ev="-0.01")]
        positive = c.positive_ev_view(now_rows)
        previous = [{**r(side="Away"), "ev_signal_basis": "ORIGINAL_MODEL"},
                    {**r(side="Home", american_odds="-110"), "ev_signal_basis": "ORIGINAL_MODEL"},
                    {**r(market="Total", side="Under"), "ev_signal_basis": "ORIGINAL_MODEL"},
                    {**r(away="Utah Jazz", home="Phoenix Suns"), "ev_signal_basis": "ORIGINAL_MODEL"}]
        off = mark_signal_status(now_rows, positive, previous)
        self.assertEqual([x["nba_signal_status"] for x in now_rows], ["EXISTING", "CHANGED", "NEW", "REMOVED"])
        self.assertEqual([(x["away"], x["nba_signal_status"]) for x in off], [("Utah Jazz", "REMOVED")])
        self.assertTrue(all(x["nba_signal_status"] in c.SIGNAL_STATUSES for x in now_rows))

    def test_no_previous_sheet_is_not_new(self):
        rows = [r(ev="0.05"), r(side="Home", ev="-0.05")]
        mark_signal_status(rows, c.positive_ev_view(rows), None)
        self.assertEqual([x["nba_signal_status"] for x in rows], ["NO_PREVIOUS_SHEET", "NOT_A_SIGNAL"])


class Contract(unittest.TestCase):
    def test_columns_and_validation(self):
        for col in ("nba_qualification", "nba_bet_status", "nba_signal_status"):
            self.assertIn(col, c.V1_COLUMNS)
        bad = {**r(), "nba_qualification": "Qualified", "nba_dunks_threes_ev": 0.01}
        problems = c.validate_v1([bad])
        self.assertTrue(any(p.startswith("QUALIFICATION_VOCABULARY") for p in problems))
        self.assertTrue(any(p.startswith("BASELINE_EV_WITHOUT_STATUS") for p in problems))

    def test_unsupplied_baselines_say_why(self):
        self.assertTrue(DUNKS_NOT_SUPPLIED.startswith("NOT_SUPPLIED"))

    def test_removed_fields_2026_12_08(self):
        """Hoops (provider unidentified) and the hypothetical-unit backtest/paper columns are not in the sheet."""
        gone = [x for x in c.V1_COLUMNS if x.startswith(("nba_hoops", "nba_hist_", "nba_paper_"))]
        self.assertEqual(gone, [])
        removed = {k for k, (kind, _) in c.RUNTIME_COLUMN_MAP.items() if kind == "removed"}
        self.assertEqual(removed, {"Hoops EV", "Hoops Status", "Historical Sample Size",
                                   "Historical Backtest Cash P&L ($)", "Historical Backtest Cash P&L per Bet ($)",
                                   "Historical Hypothetical Bet Count", "Historical Evidence Basis",
                                   "Prospective Paper Bets (settled)", "Prospective Paper Cash P&L ($)",
                                   "Prospective Paper Basis"})
        from gambling.pipeline.nba_master import COLUMNS
        self.assertNotIn("Hoops EV", COLUMNS)


if __name__ == "__main__":
    unittest.main()


class LinkedCash(unittest.TestCase):
    """Actual cash from ticket_sheet_links (attribution spec): signal links settled by the row's quote time."""

    def test_old_link_run_blocks_cash_even_with_legacy_totals(self):
        from gambling.pipeline.nba_v1 import _cash
        actual = dict(run_id=6, sheet_links=dict(blocked="RELINK_REQUIRED"), attribution_status="STRICT_PREBET_LINKS")
        self.assertEqual(_cash(r(original_tier="B"), actual), {"cash_coverage": "BLOCKED: RELINK_REQUIRED"})

    def test_segment_sum_and_cutoff(self):
        from gambling.pipeline.nba_v1 import _cash
        seg = dict(release_id="NBA_R4_V27_20261030", market="Spread", segment="B")
        links = dict(link_run_id=1, accounts_run_id=6, links=[
            dict(seg, settled_utc="2026-12-07T04:00:00+00:00", stake=10.0, pnl=9.09),
            dict(seg, settled_utc="2026-12-08T04:00:00+00:00", stake=10.0, pnl=-10.0),
            dict(seg, segment="A", settled_utc="2026-12-08T04:00:00+00:00", stake=10.0, pnl=9.09),  # other tier
            dict(seg, settled_utc="2026-12-09T20:00:00+00:00", stake=10.0, pnl=9.09)])           # after the quote
        actual = dict(run_id=6, sheet_links=links, exposure=dict(coverage_to="2026-12-08T05:00:00+00:00"))
        got = _cash(r(original_tier="B", quote_as_of_utc="2026-12-09T14:00:00+00:00"), actual)
        self.assertEqual((got.get("cash_n_bets"), got.get("cash_pnl")), (2, -0.91))
        none = _cash(r(original_tier="A", market="Total", quote_as_of_utc="2026-12-09T14:00:00+00:00"), actual)
        self.assertTrue(none["cash_coverage"].startswith("NO_LINKED_BETS"))


class ResearchLookback(unittest.TestCase):
    """Attribution spec 5: a research row's look-back is broad-V3 tickets in its EV bucket, labelled research."""

    def test_bucket_and_cutoff(self):
        from gambling.pipeline.nba_v1 import _retro
        T = dict(market="Spread", model="R4", release_id="NBA_R4_V27_20261030", retro_tier="Pass",
                 retro_status="EVALUATED_PASS", stake=10.0)
        retro = dict(accounts_run_id=6, report="retro-nba-x", tickets=[
            dict(T, research_segment="EV_5_10", settled_utc="2026-12-07T04:00:00+00:00", pnl=9.09),
            dict(T, research_segment="EV_5_10", settled_utc="2026-12-08T04:00:00+00:00", pnl=-10.0),
            dict(T, research_segment="EV_5_10", model="R3", settled_utc="2026-12-08T04:00:00+00:00", pnl=5.0),
            dict(T, research_segment="EV_2_5", settled_utc="2026-12-08T04:00:00+00:00", pnl=9.09),
            dict(T, research_segment="EV_5_10", settled_utc="2026-12-10T04:00:00+00:00", pnl=9.09)])
        row = r(status="NOT_EVALUATED_BY_MODEL", model_status="NOT_EVALUATED_BY_MODEL", original_tier="NONE",
                research_ev="0.07", research_release_id="NBA_V3_FULL_MARKET_20261122",
                quote_as_of_utc="2026-12-09T14:00:00+00:00")
        got = _retro(row, retro)
        self.assertEqual((got.get("cash_retro_n_bets"), got.get("cash_retro_pnl")), (2, -0.91))
        self.assertIn("broad V3 EV", got["cash_retro_basis"])
        self.assertIn("RETROSPECTIVE", got["cash_retro_basis"])


class LookbackSegments(unittest.TestCase):
    """retro_nba research segments: every champion row bucketed once, with observed W/L/P and predicted sums."""

    def test_buckets_include_negative_and_unavailable(self):
        from gambling.performance.retro_nba import V3_RELEASE, by_research_segment
        base = dict(market="Spread", stake=10.0)
        rows = [dict(base, research_segment="EV_2_5", broad_p_win=0.55, broad_p_push=0.02, broad_ev=0.03,
                     result="WIN", pnl=9.09),
                dict(base, research_segment="EV_2_5", broad_p_win=0.52, broad_p_push=0.04, broad_ev=0.04,
                     result="PUSH", pnl=0.0),
                dict(base, research_segment="EV_NEGATIVE", broad_p_win=0.45, broad_p_push=0.0, broad_ev=-0.1,
                     result="LOSS", pnl=-10.0),
                dict(base, research_segment="EV_UNAVAILABLE", result="LOSS", pnl=-10.0),
                dict(base, research_segment=None, result="WIN", pnl=9.09)]        # an R3 row: not bucketed
        seg = by_research_segment({"rows": rows})
        a = seg[(V3_RELEASE, "Spread", "EV_2_5")]
        self.assertEqual((a["n"], a["wins"], a["pushes"], a["prob_bets"], a["sum_p_win"], a["sum_p_push"],
                          a["expected_pnl"]), (2, 1, 1, 2, 1.07, 0.06, 0.7))
        u = seg[(V3_RELEASE, "Spread", "EV_UNAVAILABLE")]
        self.assertEqual((u["n"], u["prob_bets"], u["expected_pnl"], u["sum_p_win"]), (1, 0, None, None))  # null, not 0
        self.assertIn((V3_RELEASE, "Spread", "EV_NEGATIVE"), seg)
