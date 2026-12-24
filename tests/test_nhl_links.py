"""NHL account linker (build item D): sealed V11 rows, ticket classification, cash columns and Bet Status."""
import csv
import json
import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path

from gambling.accounts import nhl_cash, nhl_rows
from gambling.accounts.sheet_links import classify
from gambling.betsheets.nhl import master_sheet

FIELDS = ["tip_ct", "start_utc", "game", "market", "selection", "line", "american_odds", "model", "role", "tier",
          "internal_ev", "p_win", "p_push", "full_kelly_diagnostic", "quote_status"]


def v11(model="Week 8 Structural", market="PL", selection="CGY +1.5", line="1.5", odds="-125", ev="0.0371",
        tier="Lean", role="RESEARCH_CHALLENGER", p_win="0.6", p_push="0.0"):
    return dict(tip_ct="6:00 PM CT", start_utc="2026-12-18T00:00:00Z", game="CGY @ TBL", market=market,
                selection=selection, line=line, american_odds=odds, model=model, role=role, tier=tier,
                internal_ev=ev, p_win=p_win, p_push=p_push, full_kelly_diagnostic="0.01", quote_status="LIVE")


def ticket(**kw):
    leg = {"event_id": 555, "event_date": "2026-12-18T00:00:00Z", "period": "Game"}
    t = dict(bovada_reference="N1", placed_utc="2026-12-17T20:00:00+00:00", settled_utc="2026-12-18T03:00:00+00:00",
             ticket_status="SETTLED", bet_type="Single", sport="NHL", market="Spread", is_live=0,
             away="Calgary Flames", home="Tampa Bay Lightning", selection="Calgary Flames +1.5", direction="Away",
             price_american=-125.0, risk_cents=12500, net_pnl_cents=10000, result="WIN", period="Game",
             legs_json=json.dumps([leg]))
    t.update(kw)
    return t


def write_run(root: Path, rows, seal=True, day="2026-12-17", run_id="20261217T150000Z"):
    folder = root / "daily" / "NHL" / "runs" / day / run_id / "capture" / "scored"
    folder.mkdir(parents=True)
    with (folder / "betsheet_v1.csv").open("w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=FIELDS)
        w.writeheader()
        w.writerows(rows)
    if seal:
        nhl_rows.write_receipt(folder, quote_as_of_utc="2026-12-17T14:59:00Z",
                               score_as_of_utc="2026-12-17T15:00:00Z", run_id=run_id)
    return folder


class Contract(unittest.TestCase):
    def test_mapping(self):
        self.assertEqual(nhl_rows.contract(v11()), dict(away="Calgary Flames", home="Tampa Bay Lightning",
                                                        market="Spread", side="Away", line=1.5))
        self.assertEqual(nhl_rows.contract(v11(selection="TBL -1.5", line="-1.5"))["line"], -1.5)
        self.assertEqual(nhl_rows.contract(v11(selection="TBL -1.5"))["side"], "Home")
        ml = nhl_rows.contract(v11(market="ML", selection="TBL", line=""))
        self.assertEqual((ml["market"], ml["side"], ml["line"]), ("Moneyline", "Home", None))
        ou = nhl_rows.contract(v11(market="OU", selection="Under", line="6.5"))
        self.assertEqual((ou["market"], ou["side"], ou["line"]), ("Total", "Under", 6.5))
        self.assertIsNone(nhl_rows.contract(v11(market="GS ML", selection="Away Goals")))
        self.assertIsNone(nhl_rows.contract({**v11(), "game": "XXX @ TBL"}))


class Rows(unittest.TestCase):
    def test_seal_states(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            write_run(root, [v11(), v11(market="GS ML", selection="Away Goals")])
            rows, seals = nhl_rows.load_rows(root)
            self.assertEqual(len(rows), 1)                       # Grand Salami skipped
            self.assertEqual(set(seals.values()), {"INTACT"})
            self.assertEqual(rows[0]["model_release_id"], "NHL_V11:Week 8 Structural")
            self.assertEqual(rows[0]["quote_as_of_utc"], "2026-12-17T14:59:00Z")
            folder = write_run(root, [v11()], run_id="20261217T160000Z")
            with (folder / "betsheet_v1.csv").open("a", encoding="utf-8") as fh:
                fh.write("tampered\n")
            write_run(root, [v11()], seal=False, run_id="20261217T170000Z")
            _, seals = nhl_rows.load_rows(root)
            self.assertEqual(sorted(seals.values()), ["INTACT", "MODIFIED", "UNSEALED"])

    def test_receipt_is_never_overwritten(self):
        with tempfile.TemporaryDirectory() as d:
            folder = write_run(Path(d), [v11()])
            self.assertIsNone(nhl_rows.write_receipt(folder, quote_as_of_utc="x", score_as_of_utc="y", run_id="z"))


class Linking(unittest.TestCase):
    def _rows(self, seal=True):
        with tempfile.TemporaryDirectory() as d:
            write_run(Path(d), [v11(), v11(model="Day-0 Champion", role="CHAMPION", tier="Pass / Not scored",
                                           ev="-0.016")], seal=seal)
            return nhl_rows.load_rows(Path(d))[0]

    def test_signal_and_against_model_links(self):
        first = {"NHL": datetime(2026, 12, 1, tzinfo=timezone.utc)}
        links = classify(ticket(), self._rows(), first)
        self.assertEqual(links[0]["attribution_class"], "SHEET_SIGNAL_EXACT")
        self.assertEqual(links[0]["release_id"], "NHL_V11:Week 8 Structural")
        self.assertEqual(links[0]["segment"], "Lean")
        self.assertIn("AGAINST_MODEL_EV", {lk["reason_code"] for lk in links})

    def test_unsealed_run_gives_no_strict_link(self):
        first = {"NHL": datetime(2026, 12, 1, tzinfo=timezone.utc)}
        (link,) = classify(ticket(), self._rows(seal=False), first)
        # no receipt: no quote or score time, so never a strict pre-bet link
        self.assertEqual((link["attribution_class"], link["reason_code"]), ("NOT_ON_SHEET", "CHRONOLOGY_UNVERIFIED"))

    def test_other_side_is_not_linked(self):
        first = {"NHL": datetime(2026, 12, 1, tzinfo=timezone.utc)}
        (link,) = classify(ticket(direction="Home", selection="Tampa Bay Lightning -1.5"), self._rows(), first)
        self.assertEqual(link["reason_code"], "MISMATCHED_LINE_OR_SIDE")


def actual(links=(), blocked=None, tickets=None):
    sl = dict(link_run_id=7, accounts_run_id=3, links=list(links),
              spans=[("2026-09-19T05:00:00+00:00", "2026-12-20T06:00:00+00:00")])
    if blocked:
        sl["blocked"] = blocked
    return dict(run_id=3, sheet_links=sl, tickets=tickets, tickets_cutoff="2026-12-20T06:00:00+00:00")


class Cash(unittest.TestCase):
    LINKS = [dict(release_id="NHL_V11:Week 8 Structural", market="Spread", segment="Lean",
                  settled_utc="2026-12-10T04:00:00+00:00", cents=1000, stake=10.0, pnl=10.0),
             dict(release_id="NHL_V11:Week 8 Structural", market="Spread", segment="Lean",
                  settled_utc="2026-12-12T04:00:00+00:00", cents=-1250, stake=12.5, pnl=-12.5)]

    def test_ytd_cohort_cash(self):
        c = nhl_cash.cash(actual(self.LINKS), v11(), "2026-12-17T15:00:00Z")
        self.assertEqual((c["pnl"], c["bets"], c["per_bet"]), (-2.5, 2, -1.25))
        self.assertTrue(c["status"].startswith("VERIFIED"))
        other = nhl_cash.cash(actual(self.LINKS), v11(tier="B"), "2026-12-17T15:00:00Z")
        self.assertEqual((other["pnl"], other["status"]), (None, "NO_VERIFIED_LINKS"))
        self.assertEqual(nhl_cash.cash(actual(blocked="RELINK_REQUIRED"), v11(), "2026-12-17T15:00:00Z")["status"],
                         "RELINK_REQUIRED")
        self.assertEqual(nhl_cash.cash(None, v11(), None)["status"], "ACCOUNTS_DB_NOT_SUPPLIED")

    def test_bet_status(self):
        key = ("Calgary Flames", "Tampa Bay Lightning", "Spread", "Away")
        t = dict(ticket_status="SETTLED", result="WIN", line_placed=1.5, price_placed=-130.0,
                 placed_utc="2026-12-17T20:00:00+00:00")
        a = actual(tickets={key: [t]})
        self.assertEqual(nhl_cash.bet_status(a, v11(), "2026-12-17T15:00:00Z"), "SETTLED_WIN (bet at 1.5 -130)")
        self.assertEqual(nhl_cash.bet_status(a, v11(selection="TBL -1.5", line="-1.5"), "2026-12-17T15:00:00Z"),
                         "NOT_BET")
        old = dict(t, placed_utc="2026-12-01T20:00:00+00:00")     # same teams, an earlier game
        self.assertEqual(nhl_cash.bet_status(actual(tickets={key: [old]}), v11(), "2026-12-17T15:00:00Z"), "NOT_BET")
        self.assertEqual(nhl_cash.bet_status(actual(blocked="RELINK_REQUIRED"), v11(), None),
                         "UNKNOWN: RELINK_REQUIRED")

    def test_master_sheet_columns(self):
        sheet = master_sheet.build([v11()], actual=actual(self.LINKS, tickets={}),
                                   score_time_utc="2026-12-17T15:00:00Z")
        (r,) = sheet
        self.assertEqual((r["Actual Cash P&L"], r["Cash P&L per Bet"], r["Historical Bet Count"]), (-2.5, -1.25, 2))
        self.assertEqual(r["Bet Status"], "NOT_BET")
        self.assertNotEqual(r["P&L Current To"], master_sheet.DASH)
        (blank,) = master_sheet.build([v11()], score_time_utc="2026-12-17T15:00:00Z")
        self.assertEqual((blank["Actual Cash P&L"], blank["Bet Status"]), (master_sheet.DASH, master_sheet.DASH))


if __name__ == "__main__":
    unittest.main()
