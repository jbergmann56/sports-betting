"""Descriptive NFL model-health notes on synthetic databases (no account data)."""
import sqlite3
import tempfile
import unittest
from pathlib import Path

from scripts.research import nfl_weekly_health as h


def scoring_db(path):
    con = sqlite3.connect(path)
    con.execute("CREATE TABLE pipeline_runs (run_key, sport, run_id, pipeline)")
    con.execute("CREATE TABLE pipeline_sheet_rows (run_key, event_id, away, home, market, side, model_release_id, "
                "release_role, original_tier, ev)")
    for key, run in (("k1", "20261223T133107Z"), ("k2", "20261224T133106Z"), ("k3", "20261225T133107Z")):
        con.execute("INSERT INTO pipeline_runs VALUES (?,?,?,?)", (key, "NFL", run, "gambling.pipeline.nfl/5"))
    rows = [("k1", "e1", "WAS", "MIN", "Moneyline", "Away", "R", "CHAMPION", "A", 0.20),   # before --since
            ("k2", "e1", "WAS", "MIN", "Moneyline", "Away", "R", "CHAMPION", "A", 0.15),
            ("k3", "e1", "WAS", "MIN", "Moneyline", "Away", "R", "CHAMPION", "A", 0.14),   # same contract again
            ("k3", "e2", "TEN", "LV", "Spread", "Home", "R", "CHAMPION", "B", 0.05),
            ("k3", "e3", "JAX", "DAL", "Spread", "Away", "R", "CHAMPION", "B", -0.01),     # not positive
            ("k3", "e4", "X", "Y", "Total", "Over", "R", "CHAMPION", "", None)]             # unscored
    con.executemany("INSERT INTO pipeline_sheet_rows VALUES (?,?,?,?,?,?,?,?,?,?)", rows)
    con.commit()
    con.close()


def accounts_db(path, with_link=True):
    con = sqlite3.connect(path)
    con.execute("CREATE TABLE link_runs (link_run_id, accounts_run_id, created_utc, linker)")
    con.execute("CREATE TABLE ticket_sheet_links (link_run_id, sport, is_primary, attribution_class, release_id, "
                "release_role, segment, risk_cents, net_pnl_cents, ev_placed, result)")
    if with_link:
        con.execute("INSERT INTO link_runs VALUES (7, 8, '2026-12-23T20:01:03Z', 'sheet_links/8')")
        con.execute("INSERT INTO link_runs VALUES (6, 7, '2026-12-16T00:00:00Z', 'sheet_links/6')")
        con.executemany("INSERT INTO ticket_sheet_links VALUES (?,?,?,?,?,?,?,?,?,?,?)", [
            (7, "NFL", 1, "SHEET_SIGNAL_EXACT", "R", "CHAMPION", "A", 1000, 909, 0.10, "WIN"),
            (7, "NFL", 1, "SHEET_SIGNAL_PRICE_DIFF", "R", "CHAMPION", "A", 500, -500, 0.04, "LOSS"),
            (7, "NFL", 1, "PRE_ARCHIVE", None, None, None, 2000, -2000, None, "LOSS"),
            (7, "NFL", 0, "SHEET_SIGNAL_EXACT", "R", "CHAMPION", "A", 1000, 1000, 0.10, "WIN"),   # not primary
            (7, "NBA", 1, "SHEET_SIGNAL_EXACT", "R", "CHAMPION", "A", 1000, 1000, 0.10, "WIN"),   # other sport
            (6, "NFL", 1, "SHEET_SIGNAL_EXACT", "R", "CHAMPION", "A", 9999, 9999, 0.10, "WIN")])  # older run
    con.commit()
    con.close()


class WeeklyHealth(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.scoring = Path(self.tmp.name) / "g.sqlite"
        self.accounts = Path(self.tmp.name) / "a.sqlite"
        scoring_db(self.scoring)
        accounts_db(self.accounts)

    def tearDown(self):
        self.tmp.cleanup()

    def test_signals_are_distinct_positive_contracts_since_the_date(self):
        s = h.signals(self.scoring, "2026-12-24")
        self.assertEqual((s["runs"], s["first_run"], s["last_run"]), (2, "20261224T133106Z", "20261225T133107Z"))
        by = {(g["market"], g["tier"]): g for g in s["groups"]}
        self.assertEqual(set(by), {("Moneyline", "A"), ("Spread", "B")})
        ml = by[("Moneyline", "A")]
        self.assertEqual((ml["contracts"], ml["mean_first_ev"]), (1, 0.15))
        d = ml["contracts_detail"][0]
        self.assertEqual((d["first_run"], d["latest_run"], d["latest_ev"], d["runs"]),
                         ("20261224T133106Z", "20261225T133107Z", 0.14, 2))
        self.assertEqual(h.signals(self.scoring)["runs"], 3)

    def test_linked_cash_uses_the_latest_link_run_primary_nfl_tickets(self):
        c = h.linked_cash(self.accounts)
        self.assertEqual((c["status"], c["link_run"], c["accounts_run"]), ("OK", 7, 8))
        self.assertEqual(c["by_class"]["PRE_ARCHIVE"], dict(tickets=1, net_pnl=-20.0))
        self.assertEqual(sum(v["tickets"] for v in c["by_class"].values()), 3)
        [g] = c["sheet_linked"]
        self.assertEqual((g["tickets"], g["stake"], g["net_pnl"], g["mean_ev_placed"], g["results"]),
                         (2, 15.0, 4.09, 0.07, {"LOSS": 1, "WIN": 1}))

    def test_no_link_run_and_markdown(self):
        empty = Path(self.tmp.name) / "e.sqlite"
        accounts_db(empty, with_link=False)
        self.assertEqual(h.linked_cash(empty), {"status": "NO_LINK_RUN"})
        text = h.markdown(dict(signals=h.signals(self.scoring, "2026-12-24"), linked_cash=h.linked_cash(self.accounts)))
        self.assertIn("descriptive only", text)
        self.assertIn("| R | CHAMPION | Spread | B | 1 | +0.0500 |", text)
        self.assertIn("$4.09", text)
        self.assertNotIn("recommend ", text)

    def test_databases_are_opened_read_only(self):
        con = h._ro(self.scoring)
        with self.assertRaises(sqlite3.OperationalError):
            con.execute("CREATE TABLE x (a)")
        con.close()


if __name__ == "__main__":
    unittest.main()
