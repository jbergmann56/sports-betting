"""Original ticket windows. All dates and amounts are synthetic."""
import csv
import json
import tempfile
import unittest
from pathlib import Path

from gambling.accounts.cash_windows import windows, distinct_links

KEY = ("NBA_R4", "Spread", "B")
CUT = "2026-12-15T14:16:08Z"
ASOF = "2026-12-21T18:00:00Z"


def ticket(ref, settled="2026-12-09T04:00:00Z", cents=100, key=KEY):
    return dict(bovada_reference=ref, settled_utc=settled, net_pnl_cents=cents, risk_cents=500,
                release_id=key[0], market=key[1], segment=key[2])


def snapshot(*tickets, start="2026-01-01T06:00:00Z", end=CUT):
    return dict(run_id=1, sheet_links=dict(accounts_run_id=1, link_run_id=2,
                spans=[(start,end)], links=distinct_links(tickets)))


class Windows(unittest.TestCase):
    def test_complete_weeks_and_ytd(self):
        x = snapshot(ticket("before","2026-11-16T05:59:59Z"),ticket("a","2026-11-16T06:00:00Z"),
                     ticket("a","2026-11-16T06:00:00Z"),ticket("b","2026-12-14T05:59:59Z",-100),
                     ticket("later","2026-12-14T06:00:00Z"),ticket("end",CUT),
                     ticket("post","2026-12-15T14:16:09Z"),ticket("other",key=("NBA_R3","Spread","B")))
        r = windows(x,KEY,ASOF)
        self.assertEqual((r["4w_bets"],r["4w_pnl"],r["ytd_bets"],r["ytd_pnl"]),(2,0.0,5,3.0))
        self.assertNotIn("bovada_reference",json.dumps(x))
        self.assertEqual(windows(x,KEY,"2026-12-09T16:00:00Z")["ytd_bets"],2)
        self.assertIsNone(windows(x,("NBA_R4","Total","B"),ASOF)["4w_bets"])

    def test_gaps_bad_cash_and_missing_clocks_are_unavailable(self):
        x = snapshot(ticket("a"),start="2026-09-20T05:00:00Z")
        r = windows(x,KEY,ASOF)
        self.assertEqual((r["4w_bets"],r["ytd_status"]),(1,"VERIFIED_TRACKED"))
        self.assertEqual(r["ytd_start_ct"], "2026-09-20")
        x["sheet_links"]["spans"].append(("2026-01-01T06:00:00Z","2026-09-20T05:00:00Z"))
        self.assertEqual(windows(x,KEY,ASOF)["ytd_bets"],1)
        x["sheet_links"]["spans"]=[("2026-01-01T06:00:00Z","2026-12-01T06:00:00Z"),
                                   ("2026-12-01T06:00:01Z",CUT)]
        self.assertIsNone(windows(x,KEY,ASOF)["4w_pnl"])
        self.assertIsNone(windows(x,KEY,ASOF)["ytd_pnl"])
        for bad in [snapshot(ticket("a",cents=None)),snapshot(ticket("a"),ticket("a",cents=50)),
                    snapshot(ticket("b",settled=None)),None,dict(run_id=4,sheet_links=x["sheet_links"])]:
            self.assertIsNone(windows(bad,KEY,ASOF)["4w_pnl"])
        for when in (None,"bad","2026-12-21"):
            self.assertIsNone(windows(snapshot(ticket("a")),KEY,when)["4w_bets"])

    def test_cross_year_and_dst(self):
        x = snapshot(ticket("a","2027-01-01T05:59:59Z"),ticket("b","2027-01-02T06:00:00Z"),
                     start="2026-12-07T06:00:00Z",end="2027-01-06T15:00:00Z")
        r=windows(x,KEY,"2027-01-07T12:00:00Z")
        self.assertEqual((r["4w_bets"],r["ytd_bets"]),(2,1))
        x=snapshot(ticket("a","2026-10-12T05:00:00Z"),ticket("b","2026-11-09T05:59:59Z"),
                   start="2026-10-12T05:00:00Z",end="2026-11-09T06:00:00Z")
        self.assertEqual(windows(x,KEY,ASOF)["4w_bets"],2)

    def test_tracking_floor_and_no_arbitrary_gap_clipping(self):
        x = snapshot(ticket("old","2026-09-19T04:59:59Z"), ticket("start","2026-09-19T05:00:00Z"),
                     ticket("later","2026-09-20T05:00:00Z"))
        r = windows(x, KEY, ASOF)
        self.assertEqual((r["ytd_start_ct"], r["ytd_bets"]), ("2026-09-19", 2))
        x["sheet_links"]["spans"] = [("2026-09-20T05:00:00Z", CUT)]
        self.assertEqual(windows(x, KEY, ASOF)["ytd_bets"], 1)
        for start in ("2026-09-20T05:00:01Z", "2026-10-01T05:00:00Z"):
            self.assertIsNone(windows(snapshot(ticket("a"), start=start), KEY, ASOF)["ytd_bets"])
        self.assertIsNone(windows(x, KEY, "2027-01-02T08:00:00Z")["ytd_bets"])

    def test_missing_link_run_never_uses_legacy_segment(self):
        from gambling.pipeline.nba_v1 import _cash
        actual = dict(run_id=1, sheet_links=None, attribution_status="STRICT_PREBET_LINKS",
                      by_segment={KEY: dict(n=1, stake=1, pnl=1)})
        row = dict(model_release_id=KEY[0], market=KEY[1], original_tier=KEY[2])
        self.assertEqual(_cash(row, actual), dict(cash_coverage="NO_VERIFIED_LINK_RUN"))

    def test_master_and_inline_share_verified_zero(self):
        from tests.test_nba_master_view import row
        from gambling.pipeline.nba_master import write_master, write_inline
        from gambling.pipeline.nba_v1 import window_fields
        r = row(quote_as_of_utc=ASOF, american_odds=125)
        key = (r["model_release_id"], r["market"], r["original_tier"])
        x = snapshot(ticket("private_ref", cents=0, key=key), ticket("other"))
        r.update(window_fields(r, x))
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            write_master(root, [r])
            with (root / "master_betsheet_pos_ev.csv").open(encoding="utf-8-sig") as f:
                record, = csv.DictReader(f)
            for label in ("4W", "YTD"):
                self.assertEqual(int(record[label + " bets"]), 1)
                self.assertEqual(record[label + " P&L ($)"], "$0.00")
            path = root / "nba_inline.html"
            write_inline(path, [r], [r, row(ev=None, research_ev=None, selection=None)])
            html = path.read_text(encoding="utf8")
            self.assertNotIn("private_ref", html)
            self.assertEqual(html.count("<th "), 8)
            items = json.loads(html.split("data-source>")[1].split("</script>")[0])["rows"]
            self.assertEqual(len(items), 2)
            active, = [item for item in items if item["ev"]]
            self.assertEqual(active["four"], dict(bets=1, pnl=0))
            self.assertEqual(active["year"], active["four"])
