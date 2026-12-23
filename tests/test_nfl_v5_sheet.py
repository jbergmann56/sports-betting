"""nfl/5 scheduled-sheet data points (2026-12-22): bet status, 4W/YTD cash windows, nfelo EV, opening price.

Also pins two historical nfelo rules recovered from the November 18 ChatGPT workbooks that had no direct test:
moneyline tie mass is labelled unspecified, and an integer spread (push possible) gets no nfelo EV.
"""
import sqlite3
import tempfile
import unittest
from contextlib import closing
from pathlib import Path

from gambling.betsheets import contract as c
from gambling.models.nfl import nfelo as nf
from gambling.modeldata import nfl_exchange as ex
from gambling.pipeline import nfl_v1, nfl_view


def row(**kw):
    base = dict(event_id="29514792", market="Moneyline", side="Away", line=None, american_odds="475",
                quote_as_of_utc="2026-12-19T01:10:00+00:00")
    return base | kw


class BetStatus(unittest.TestCase):
    def setUp(self):
        self.actual = dict(exposure=dict(coverage_to="2026-12-22T16:11:45+00:00"),
                           nfl_tickets_cutoff="2026-12-22T16:11:45+00:00",
                           nfl_tickets={("29514792", "Moneyline", "Away"): [
                               dict(ticket_status="SETTLED", result="WIN", line_placed=None, price_placed=475.0)],
                               ("29514008", "Spread", "Home"): [
                               dict(ticket_status="OPEN", result=None, line_placed=16.5, price_placed=-105.0),
                               dict(ticket_status="SETTLED", result="LOSS", line_placed=17.0, price_placed=-110.0)]})

    def test_ticket_states(self):
        self.assertEqual(nfl_v1.bet_status(self.actual, row()), "SETTLED_WIN")
        self.assertEqual(nfl_v1.bet_status(self.actual, row(american_odds="450")), "SETTLED_WIN (bet at +475)")
        self.assertEqual(nfl_v1.bet_status(self.actual, row(event_id="29514008", market="Spread", side="Home",
                                                            line="17", american_odds="-110")),
                         "2 tickets: OPEN (bet at +16.5 -105); SETTLED_LOSS")

    def test_not_bet_depends_on_export_coverage(self):
        self.assertEqual(nfl_v1.bet_status(self.actual, row(side="Home")), "NOT_BET")
        self.assertEqual(nfl_v1.bet_status(self.actual, row(side="Home", quote_as_of_utc="2026-12-23T13:30:00Z")),
                         "NOT_BET as of the 12/22 export")

    def test_no_link_run_or_accounts_is_unknown_never_not_bet(self):
        self.assertTrue(nfl_v1.bet_status(None, row()).startswith("UNKNOWN"))
        self.assertTrue(nfl_v1.bet_status(dict(exposure={}), row()).startswith("UNKNOWN"))

    def test_loads_primary_single_ticket_links_of_one_run(self):
        with tempfile.TemporaryDirectory() as tmp:
            db = Path(tmp) / "accounts.sqlite"
            cols = ("link_run_id", "sport", "is_primary", "attribution_class", "event_id", "market", "side",
                    "ticket_status", "result", "line_placed", "price_placed", "placed_utc")
            with closing(sqlite3.connect(db)) as con:
                con.execute(f"CREATE TABLE ticket_sheet_links({','.join(cols)})")
                con.executemany(f"INSERT INTO ticket_sheet_links VALUES ({','.join('?' * len(cols))})", [
                    (4, "NFL", 1, "NOT_ON_SHEET", "1", "Spread", "Home", "SETTLED", "WIN", 3.0, -110.0, "a"),
                    (4, "NFL", 0, "SHEET_SCORED_NOT_SIGNAL", "1", "Spread", "Home", "SETTLED", "WIN", 3.0, -110.0, "a"),
                    (4, "NFL", 1, "MULTI_LEG", "1", "Spread", "Home", "OPEN", None, 3.0, -110.0, "b"),
                    (3, "NFL", 1, "NOT_ON_SHEET", "1", "Total", "Over", "OPEN", None, 40.0, -110.0, "c"),
                    (4, "NBA", 1, "NOT_ON_SHEET", "1", "Total", "Over", "OPEN", None, 40.0, -110.0, "d")])
                con.commit()
            tickets = nfl_v1.load_nfl_tickets(db, 4)
            self.assertEqual(list(tickets), [("1", "Spread", "Home")])
            self.assertEqual(len(tickets[("1", "Spread", "Home")]), 1)


class Columns(unittest.TestCase):
    def test_new_fields_stay_out_of_the_93_model_fields(self):
        self.assertEqual(len(ex.MODEL_ONLY_V1_COLUMNS), 93)
        for f in c.NFL_V1_COLUMNS:
            if f.startswith(("nfl_cash_", "nfl_open_")) or f == "nfl_baseline_ev":
                self.assertNotIn(f, ex.MODEL_ONLY_V1_COLUMNS, f)


class Opening(unittest.TestCase):
    def test_first_public_pregame_quote_before_the_run(self):
        with tempfile.TemporaryDirectory() as tmp:
            db = Path(tmp) / "gambling.sqlite"
            with closing(sqlite3.connect(db)) as con:
                con.executescript("""
                CREATE TABLE capture_batches(batch_id, source_name);
                CREATE TABLE market_quotes(quote_id, batch_id, sport, event_id, period, quote_status, market, side,
                                           line, odds_american, quote_captured_utc, received_utc);
                INSERT INTO capture_batches VALUES ('b1','BOVADA_PUBLIC_EVENT_FEED'),('b2','MANUAL_PASTE');
                INSERT INTO market_quotes VALUES
                 ('q0','b2','NFL','7','Game','OFFERED_PREGAME','Spread','Home',-2.5,-120,'2026-12-14T12:00:00Z','2026-12-14T12:00:01Z'),
                 ('q1','b1','NFL','7','Game','OFFERED_PREGAME','Spread','Home',-3.0,-110,'2026-12-14T13:28:37Z','2026-12-14T13:31:04Z'),
                 ('q2','b1','NFL','7','Game','OFFERED_PREGAME','Spread','Home',-3.5,-105,'2026-12-15T13:26:22Z','2026-12-15T13:31:06Z'),
                 ('q3','b1','NFL','7','1H','OFFERED_PREGAME','Spread','Home',-1.5,-110,'2026-12-13T00:00:00Z','2026-12-13T00:00:01Z'),
                 ('q4','b1','NFL','7','Game','OFFERED_PREGAME','Spread','Home',-9.0,-110,'2026-12-25T00:00:00Z','2026-12-25T00:00:01Z');
                """)
                con.commit()
            opening = nfl_v1.opening_prices(db, ["7"], "2026-12-22T13:31:10+00:00")
            self.assertEqual(opening[("7", "Spread", "Home")],
                             dict(line=-3.0, odds=-110, as_of="2026-12-14T13:28:37Z"))
            values = nfl_v1._opening(dict(event_id="7", market="Spread", side="Home", line="-3.5",
                                          american_odds="-105"), opening)
            self.assertEqual(values["nfl_open_line_change"], -0.5)
            self.assertAlmostEqual(values["nfl_open_decimal_change"], (1 + 100 / 105) - (1 + 100 / 110), places=6)
            self.assertEqual(nfl_v1._opening(dict(event_id="8", market="Spread", side="Home"), opening), {})


class HistoricalNfeloRules(unittest.TestCase):
    def test_moneyline_tie_mass_is_labelled_unspecified(self):
        game = dict(nfelo_home_probability_close="0.6", nfelo_home_line_close="-3",
                    nfelo_home_cover_prob_close="0.52", nfelo_away_cover_prob_close="0.48")
        self.assertEqual(nf.baseline(game, "Moneyline", "Away", None)["status"],
                         "WIN_PUBLISHED_TIE_HANDLING_UNSPECIFIED")
        self.assertEqual(nf.baseline(game, "Total", "Over", 41)["status"], "UNSUPPORTED_TOTAL")
        self.assertEqual(nf.baseline(game, "Spread", "Home", -3.5)["status"], "LINE_MISMATCH")

    def test_integer_spread_and_missing_values_get_no_nfelo_ev(self):
        self.assertIsNone(nfl_v1.baseline_ev(dict(market="Spread", line="-3", american_odds="-110",
                                                  nfl_baseline_p_win=0.52)))
        self.assertIsNone(nfl_v1.baseline_ev(dict(market="Total", line="41", american_odds="-110",
                                                  nfl_baseline_p_win=0.5)))
        self.assertIsNone(nfl_v1.baseline_ev(dict(market="Moneyline", american_odds="150", nfl_baseline_p_win=None)))
        self.assertAlmostEqual(nfl_v1.baseline_ev(dict(market="Spread", line="-3.5", american_odds="-110",
                                                       nfl_baseline_p_win=0.55)), 0.55 * (100 / 110) - 0.45, 6)


class Html(unittest.TestCase):
    def test_v5_status_survives_and_windows_render(self):
        r = {k: None for k in c.NFL_V1_COLUMNS} | dict(
            start_time_ct="Sun 12/27 12:00 PM", start_time_utc="2026-12-27T18:00:00+00:00", away="LAC", home="MIA",
            market="Total", side="Under", selection="Under", line="41", american_odds="-110",
            model_release_id="NFL_REV2_CAL_SLATE_20261208", release_role="CHAMPION", original_tier="B+",
            ev="0.004", ev_basis="UNCONDITIONAL", full_kelly="0.004", model_status="SCORED", status="PRODUCTION_QUALIFIED",
            nfl_week=16, run_id="20261222T133110Z", quote_id="BOVADA:1", nfl_bet_status="NOT_BET",
            nfl_cash_4w_bets=1, nfl_cash_4w_pnl=-3.0, nfl_cash_4w_status="VERIFIED",
            nfl_cash_ytd_status="INCOMPLETE_COVERAGE", nfl_open_line=40.5, nfl_open_odds=-110,
            nfl_open_as_of_utc="2026-12-14T13:28:37Z", nfl_open_line_change=0.5, nfl_open_decimal_change=0.0)
        accounts = dict(statuses={}, cash={}, link_run_id=4)
        out = nfl_view.review_rows([r], None, accounts)[0]
        self.assertEqual(out["Bet status"], "NOT_BET")
        self.assertEqual(out["4W Bets/P&L"], "1 / $-3.00")
        self.assertEqual(out["YTD Bets/P&L"], "incomplete coverage")
        self.assertTrue(out["Opening"].startswith("40.5 -110 · "))
        self.assertEqual(out["From open"], "line +0.5")

    def test_v4_rows_keep_their_layout(self):
        r = {k: None for k in c.NFL_V1_COLUMNS if not k.startswith(("nfl_cash_", "nfl_open_"))} | dict(
            start_time_ct="x", start_time_utc="2026-12-27T18:00:00+00:00", away="A", home="B", market="Moneyline",
            side="Away", selection="A", line=None, american_odds="150", model_release_id="R", nfl_week=16,
            run_id="r", quote_id="BOVADA:1", nfl_bet_status="UNKNOWN: x", model_status="SCORED", status="PASS")
        out = nfl_view.review_rows([r], None, None)[0]
        self.assertNotIn("4W Bets/P&L", out)


if __name__ == "__main__":
    unittest.main()
