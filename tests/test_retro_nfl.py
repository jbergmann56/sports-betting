"""Retrospective NFL attribution (migration step F4)."""
import sqlite3
import tempfile
import unittest
from pathlib import Path

from gambling.models.nfl import live
from gambling.performance import retro_nfl as rn
from tests.test_nba_adapter import MODEL_ENV  # noqa: F401  (model environment present)

FIX = Path(__file__).parent / "fixtures" / "chatgpt_nfl_authority_v1"
LEG = ('[{"away":"Atlanta Falcons","home":"Minnesota Vikings","event_date":"2026-11-29T18:00:00Z","period":"Game",'
       '"market":"Spread"}]')


def ticket_db(path: Path):
    c = sqlite3.connect(path)
    c.executescript("""
    create table latest_passed_run(run_id); insert into latest_passed_run values (3);
    create table c_raw_tickets(run_id, sport, bovada_reference, placed_utc, settled_utc, ticket_status, bet_type, market,
        market_scope, is_live, away, home, selection, direction, price_american, risk_cents, net_pnl_cents, result,
        legs_json, period);""")
    rows = [("A", "Single", 0, "SETTLED", "Spread"), ("B", "Parlay", 0, "SETTLED", "Spread"), ("C", "Single", 1, "SETTLED", "Spread"),
            ("D", "Single", 0, "OPEN", "Spread"), ("E", "Single", 0, "SETTLED", "Winning Margin")]
    for ref, bt, live_, st, mk in rows:
        c.execute("insert into c_raw_tickets values (3,'NFL',?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
                  (ref, "2026-11-28T10:00:00Z", None, st, bt, mk, "MODEL_MARKET", live_, "Atlanta Falcons", "Minnesota Vikings",
                   "Minnesota Vikings -6.5", "Home", -110.0, 1000, -1000, "LOSS", LEG, "THROUGH_BASELINE"))
    c.commit()
    c.close()


class RetroNflTests(unittest.TestCase):
    def test_scope_filter_keeps_only_settled_pregame_single_model_markets(self):
        with tempfile.TemporaryDirectory() as d:
            db = Path(d) / "a.sqlite"
            ticket_db(db)
            rid, keep, skip = rn.load_tickets(db)
        self.assertEqual((rid, [t["bovada_reference"] for t in keep]), (3, ["A"]))
        self.assertEqual({t["bovada_reference"]: t["skip_reason"] for t in skip},
                         {"B": "NOT_SINGLE", "C": "LIVE_BET", "D": "NOT_SETTLED", "E": "OUT_OF_MODEL_SCOPE"})

    def test_ticket_line_and_spread_row_orientation(self):
        t = dict(market="Spread", selection="Minnesota Vikings -6.5", direction="Home", price_american=-105.0)
        self.assertEqual(rn.ticket_line(t), -6.5)
        self.assertEqual(rn._row("ATL", "MIN", "Spread", t)[2], 6.5)      # away spread line, as the scorer reads it
        t2 = dict(t, selection="Atlanta Falcons +6.5", direction="Away")
        self.assertEqual(rn._row("ATL", "MIN", "Spread", t2)[2], 6.5)
        self.assertIsNone(rn.ticket_line(dict(market="Moneyline", selection="X")))

    @unittest.skipUnless(MODEL_ENV, "model environment not installed (requirements-models.txt)")
    def test_placeholders_do_not_change_the_target_markets_tier(self):
        """Spread rule reads spread line only; Total rule reads total line only (frozen core.score)."""
        games_csv = FIX / "history.csv"
        games = live.read_games(games_csv)
        wi = live.week_inputs(games, 12)
        base = dict(placeholders=None)
        t_sp = dict(market="Spread", selection="Minnesota Vikings -6.5", direction="Home", price_american=-110.0)
        t_to = dict(market="Total", selection="Under 41.5", direction="Under", price_american=-110.0)
        orig = dict(rn.PLACEHOLDER)
        try:
            with tempfile.TemporaryDirectory() as d:
                got = {}
                for tag, ph in (("a", orig), ("b", dict(ml=+240.0, price=+105.0, total=51.5, spread=-9.5))):
                    rn.PLACEHOLDER.update(ph)
                    for t in (t_sp, t_to):
                        rows = rn._score(Path(d) / f"{tag}{t['market']}", 12, games_csv, wi,
                                         rn._row("ATL", "MIN", t["market"], t), live.CUTOFF_SLATE)
                        r = next(x for x in rows if x["market"] == t["market"])
                        got[(tag, t["market"])] = (r["champion_selection"], r["champion_tier"], r["champion_p"])
        finally:
            rn.PLACEHOLDER.update(orig)
        for m in ("Spread", "Total"):
            self.assertEqual(got[("a", m)], got[("b", m)], m)

    def test_summary_counts_only_qualifying_determined_tickets(self):
        res = dict(run_id=1, out_of_scope=[], tickets=[
            dict(status="DETERMINED", market="Spread", week=5, stake=10.0, pnl=9.09, slate_champion_qualifies=True,
                 slate_champion_tier="A", stale_champion_qualifies=False, stale_champion_tier="Pass"),
            dict(status="UNDETERMINED", reason="X", market="Moneyline", week=5, stake=10.0, pnl=-10.0)])
        s = rn.summarize(res)
        self.assertEqual(s["counts"], dict(determined=1, undetermined=1))
        all_ = s["segments"]["NFL_REV2_CAL_SLATE_20261208|ALL|ALL|ALL"]
        self.assertEqual((all_["n"], all_["stake"], all_["pnl"], all_["aggregation_level"], all_["attribution_basis"],
                          all_["legacy_label"], all_["additive"]),
                         (1, 10.0, 9.09, "ALL", "retrospective_champion", "slate_champion", False))
        self.assertEqual(s["segments"]["NFL_REV2_CAL_SLATE_20261208|Spread|A|5"]["aggregation_level"],
                         "MARKET_TIER_WEEK")
        self.assertFalse(any(k.startswith("NFL_REV2_CAL_20261024") for k in s["segments"]))

    def test_matched_cohort_and_conditional_semantics(self):
        """PR #73 G1/G2: expectation only on unconditional rows; decisive calibration on wins and losses only."""
        half = dict(status="DETERMINED", market="Spread", week=14, stake=100.0, pnl=90.91, result="WIN",
                    slate_champion_qualifies=True, slate_champion_tier="A", slate_champion_p=0.55,
                    slate_champion_probability_basis="UNCONDITIONAL_NO_PUSH", slate_champion_ev_unconditional=0.05)
        integer = dict(half, pnl=0.0, result="PUSH", slate_champion_probability_basis="CONDITIONAL_DECISIVE",
                       slate_champion_ev_unconditional=None)
        a = rn.summarize(dict(run_id=1, out_of_scope=[], tickets=[half, integer]))["segments"][
            "NFL_REV2_CAL_SLATE_20261208|ALL|ALL|ALL"]
        self.assertEqual((a["n"], a["prob_bets"], a["prob_pnl"], a["expected_pnl"], a["pushes"]), (2, 1, 90.91, 5.0, 1))
        self.assertEqual((a["decisive_bets"], a["decisive_wins"], a["sum_p_win_decisive"]), (1, 1, 0.55))

    def test_common_consumer_schema(self):
        """PR #79 verification: v1_common._retro reads the NFL retro tickets."""
        from gambling.betsheets.v1_common import _retro
        t = dict(status="DETERMINED", ticket="T1", market="Spread", stake=100.0, pnl=90.91, result="WIN",
                 settled_utc="2026-12-08T04:00:00+00:00", placed_utc="2026-12-07T17:00:00+00:00",
                 slate_champion_qualifies=True, slate_champion_tier="A",
                 slate_champion_probability_basis="UNCONDITIONAL_NO_PUSH")
        common = rn.common_tickets(dict(run_id=1, tickets=[t]))
        self.assertEqual([(c["release_id"], c["retro_tier"]) for c in common], [("NFL_REV2_CAL_SLATE_20261208", "A")])
        row = dict(model_release_id="NFL_REV2_CAL_SLATE_20261208", market="Spread", original_tier="A",
                   model_status="SCORED", quote_as_of_utc="2026-12-10T14:00:00+00:00")
        out = _retro(row, dict(tickets=common, accounts_run_id=1, report="r"))
        self.assertEqual((out["cash_retro_n_bets"], out["cash_retro_pnl"]), (1, 90.91))

    def test_ticket_side_probability_never_complemented(self):
        t = dict(market="Spread", direction="Home", selection="MIN -3", price_american=-110.0)
        game = dict(home_team="MIN", away_team="ATL")
        rows = {"slate_champion": [dict(market="Spread", champion_selection="ATL", champion_tier="A",
                                        champion_p="0.55")]}
        r = rn.evaluate_ticket(t, game, rows)["slate_champion"]
        self.assertEqual((r["same_side"], r["p"], r["ev"], r["model_side_p"], r["qualifies"]),
                         (False, None, None, 0.55, False))
        self.assertEqual(r["probability_basis"], "CONDITIONAL_DECISIVE")
        t2 = dict(t, selection="MIN -3.5")
        self.assertEqual(rn.probability_basis(t2), "UNCONDITIONAL_NO_PUSH")
        self.assertEqual(rn.probability_basis(dict(t, market="Moneyline")), "MONEYLINE_TIE_RULE_UNVERIFIED")


if __name__ == "__main__":
    unittest.main()
