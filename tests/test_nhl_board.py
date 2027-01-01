"""NHL shared board (decision 2026-12-26-nhl-betsheet-parity): one projection for the workbook and inline views."""
import csv
import json
import tempfile
import unittest
from pathlib import Path

from gambling.accounts import nhl_cash
from gambling.betsheets.nhl import board, master_sheet

FIELDS = ["tip_ct", "start_utc", "game", "market", "selection", "line", "american_odds", "model", "role", "tier",
          "internal_ev", "p_win", "p_push", "full_kelly_diagnostic", "adjusted_kelly", "momentum_ev", "puckcast_ev",
          "scoring_status", "authorized_stake_usd", "quote_source", "forecast_version", "quote_status", "segment",
          "actual_pnl_usd", "actual_bets", "actual_pnl_per_bet", "paper_pnl_units", "paper_bets",
          "paper_pnl_per_bet", "paper_coverage"]


def v(model="Week 8 Structural", game="CGY @ TBL", market="OU", selection="Over", line="6.5", odds="-110",
      ev="0.05", start="2026-12-22T00:00:00Z", tip="6:00 PM CT", role="RESEARCH_CHALLENGER", tier="Lean", **kw):
    r = dict.fromkeys(FIELDS, "")
    r.update(tip_ct=tip, start_utc=start, game=game, market=market, selection=selection, line=line,
             american_odds=odds, model=model, role=role, tier=tier, internal_ev=ev, p_win="0.55", p_push="0.0",
             full_kelly_diagnostic="0.02", scoring_status="RESEARCH_NO_PROSPECTIVE_PRICE_VALIDATION",
             authorized_stake_usd="0", quote_status="OFFERED_PREGAME")
    r.update(kw)
    return r


def by_model(proj):
    return {x["model"]: x for x in proj}


class Roles(unittest.TestCase):
    def test_week8_lead_and_original_roles_preserved(self):
        rows = [v(), v(model="Day-0 Champion", role="CHAMPION", tier="Pass / Not scored"),
                v(model="V15 Conditional Count", role="FROZEN_RESEARCH_CHALLENGER"),
                v(model="GS Moneyline Day-0 V1", game="Away Goals @ Home Goals", market="GS ML",
                  selection="Away Goals", line="", role="RESEARCH")]
        late = by_model(board.project(rows, slate_date="2026-12-21"))
        self.assertEqual((late["Week 8 Structural"]["display_role"], late["Day-0 Champion"]["display_role"],
                          late["V15 Conditional Count"]["display_role"], late["GS Moneyline Day-0 V1"]["display_role"]),
                         ("Champion", "Challenger", "Challenger", "Research"))
        self.assertEqual(late["Day-0 Champion"]["source_role"], "CHAMPION")
        self.assertEqual(late["Day-0 Champion"]["tier"], "Pass / Not scored")
        early = by_model(board.project(rows, slate_date="2026-12-19"))
        self.assertEqual((early["Day-0 Champion"]["display_role"], early["Week 8 Structural"]["display_role"]),
                         ("Champion", "Challenger"))
        sheet = master_sheet.build(rows, slate_date="2026-12-21")
        self.assertEqual({r["Model"]: r["Model Role"] for r in sheet}["Day-0 Champion"], "CHAMPION")
        self.assertEqual({r["Model"]: r["Display Role"] for r in sheet}["Day-0 Champion"], "Challenger")


class Order(unittest.TestCase):
    def test_start_instant_not_text(self):
        rows = [v(game="LAK @ SEA", start="2026-12-22T04:00:00Z", tip="10:00 PM CT"),
                v(game="CGY @ TBL", start="2026-12-22T00:00:00Z", tip="6:00 PM CT")]
        for order in (rows, rows[::-1]):
            proj = board.project(order, slate_date="2026-12-21")
            self.assertEqual([x["row"]["game"] for x in proj], ["CGY @ TBL", "LAK @ SEA"])
            sheet = master_sheet.build(order, slate_date="2026-12-21")
            self.assertEqual([r["Matchup"] for r in sheet], ["CGY @ TBL", "LAK @ SEA"])


class Movement(unittest.TestCase):
    def test_previous_ev_only_for_same_handicap_and_removed(self):
        prev = [v(odds="-105", ev="0.04"), v(selection="Under", ev="0.02"),
                v(game="CGY @ TBL", market="PL", selection="CGY +1.5", line="1.5", ev="0.03"),
                v(start="2026-12-20T00:00:00Z")]                 # same game string, an earlier date: ignored
        now = [v(), v(selection="Under", ev="-0.01"),
               v(market="PL", selection="CGY +1.5", line="2.5", ev="0.06")]
        proj = board.project(now, slate_date="2026-12-21", previous=prev)
        over = next(x for x in proj if x["row"]["selection"] == "Over" and not x["removed"])
        self.assertEqual((over["signal"], over["prev_odds"], over["prev_ev"], over["movement"]),
                         ("CHANGED", -105.0, 0.04, "odds -105 → -110"))
        pl = next(x for x in proj if x["row"]["market"] == "PL")
        self.assertIsNone(pl["prev_ev"])
        self.assertTrue(pl["movement"].startswith("line moved"))
        removed = [x for x in proj if x["removed"]]
        self.assertEqual([(x["row"]["selection"], x["ev"]) for x in removed], [("Under", None)])

    def test_agreement_and_opposing(self):
        rows = [v(), v(model="Day-0 Champion", role="CHAMPION"), v(model="V15 Conditional Count", selection="Under")]
        x = by_model(board.project(rows, slate_date="2026-12-21"))["Week 8 Structural"]
        self.assertEqual(x["agree"], ["Day-0 Champion"])
        self.assertEqual(x["oppose"], ["V15 Conditional Count: Under"])


def actual(links):
    sl = dict(link_run_id=7, accounts_run_id=3, links=links,
              spans=[("2026-09-19T05:00:00+00:00", "2026-12-20T06:00:00+00:00")])
    return dict(run_id=3, sheet_links=sl, tickets={}, tickets_cutoff="2026-12-20T06:00:00+00:00")


def link(side="Over", line=6.5, cents=1000, when="2026-12-10T04:00:00+00:00"):
    return dict(release_id="NHL_V11:Week 8 Structural", market="Total", segment="Lean", settled_utc=when,
                cents=cents, stake=10.0, pnl=cents / 100, side=side, line=line)


class Labels(unittest.TestCase):
    def test_grand_salami_and_total_lines_in_bet(self):
        rows = [v(), v(model="V15 / independent Poisson sum", game="Away Goals @ Home Goals", market="GS Total",
                       selection="Under", line="31.5", odds="105", role="RESEARCH"),
                v(market="PL", selection="CGY +1.5", line="1.5")]
        bets = {r["bet"] for r in board.inline_rows(board.project(rows, slate_date="2026-12-21"))}
        self.assertEqual(bets, {"Over 6.5 · Total", "Under 31.5 · GS Total", "CGY +1.5 · Puck Line"})


class Cash(unittest.TestCase):
    def test_cohort_exact_totals_and_gs(self):
        a = actual([link(), link(line=5.5, cents=-1100), link(side="Under", cents=500)])
        c = nhl_cash.cash_views(a, v(), "2026-12-21T15:00:00Z")
        self.assertEqual((c["cohort"]["ytd_bets"], c["cohort"]["ytd_pnl"]), (3, 4.0))
        self.assertEqual((c["exact"]["ytd_bets"], c["exact"]["ytd_pnl"]), (1, 10.0))
        gs = nhl_cash.cash_views(a, v(market="GS Total", game="Away Goals @ Home Goals"), "2026-12-21T15:00:00Z")
        self.assertEqual(gs["cohort"]["ytd_status"], nhl_cash.GS_UNAVAILABLE)

    def test_no_sample_is_not_zero_but_settled_zero_is(self):
        none = nhl_cash.cash_views(actual([]), v(), "2026-12-21T15:00:00Z")["cohort"]
        self.assertEqual((none["ytd_bets"], none["ytd_pnl"], none["ytd_status"]), (None, None, "NO_VERIFIED_LINKS"))
        zero = nhl_cash.cash_views(actual([link(cents=0)]), v(), "2026-12-21T15:00:00Z")["cohort"]
        self.assertEqual((zero["ytd_bets"], zero["ytd_pnl"]), (1, 0.0))
        rows = board.inline_rows(board.project([v()], slate_date="2026-12-21", actual=actual([link(cents=0)]),
                                               quote_time_utc="2026-12-21T15:00:00Z"))
        self.assertEqual(rows[0]["year"], {"bets": 1, "pnl": 0.0})


class Delivery(unittest.TestCase):
    def _run(self, root, rows):
        out = root / "capture" / "scored"
        (out / "native" / "run" / "scored").mkdir(parents=True)
        with open(out / "native" / "run" / "scored" / "all_scored_with_pnl.csv", "w", newline="") as f:
            w = csv.DictWriter(f, fieldnames=FIELDS)
            w.writeheader()
            w.writerows(rows)
        (out / "native" / "daily_receipt.json").write_text(json.dumps(
            {"date": "2026-12-21", "started_utc": "2026-12-21T15:00:00+00:00", "status": "COMPLETE_OFFLINE_RESEARCH"}))
        return out

    def test_one_ledger_for_every_view_verified_and_tamper_evident(self):
        with tempfile.TemporaryDirectory() as d:
            out = self._run(Path(d) / "20261221T150000Z",
                            [v(), v(selection="Under", ev="-0.02"), v(model="Day-0 Champion", role="CHAMPION")])
            res = master_sheet.publish(out)
            self.assertEqual(res["positive_rows"], 2)
            got = board.load_verified(out)
            self.assertEqual(got["status"], "VERIFIED")
            rec = got["receipt"]
            self.assertEqual(rec["ledger_sha256"], board.sha(out / "betsheet_v1.csv"))
            self.assertEqual(rec["products"]["master_betsheet_pos_ev.csv"], board.sha(out / "master_betsheet_pos_ev.csv"))
            inline = json.loads(Path(got["path"], "inline.json").read_text())
            sheet = master_sheet.read_rows(out / "master_betsheet_pos_ev.csv")
            self.assertEqual({(r["game"], r["model"]) for r in inline["rows"] if (r["ev"] or 0) > 0},
                             {(r["Matchup"], r["Model"]) for r in sheet})
            self.assertEqual(len(inline["rows"]), 3)
            again = board.publish(out, slate_date="2026-12-21")       # identical content: same revision
            self.assertEqual(again["revision"], rec["revision"])
            with open(out / "master_betsheet_pos_ev.csv", "a") as f:
                f.write("tampered\n")
            with self.assertRaises(ValueError):
                board.load_verified(out)

    def test_refresh_adds_a_revision_and_keeps_the_first(self):
        with tempfile.TemporaryDirectory() as d:
            out = self._run(Path(d) / "20261221T150000Z", [v()])
            master_sheet.publish(out)
            first = board.load_verified(out)["receipt"]["revision"]
            second = board.publish(out, slate_date="2026-12-21", actual=actual([link()]),
                                   quote_time_utc="2026-12-21T15:00:00Z")["revision"]
            self.assertNotEqual(first, second)
            self.assertEqual(sorted(p.name for p in (out / "board").iterdir()), sorted([first, second]))
            self.assertEqual(board.verify(out / "board" / first)["status"], "VERIFIED")


if __name__ == "__main__":
    unittest.main()
