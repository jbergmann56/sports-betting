"""Import -> link -> weekly P&L package, on a synthetic accounts DB and scoring DB (attribution spec 4-6)."""
import csv
import json
import sqlite3
import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path

from gambling.accounts.importer import open_accounts_db
from gambling.accounts.sheet_links import link_tickets, signal_links
from gambling.accounts.weekly_report import weekly_report

R4 = "NBA_R4_V27_20261030"


def _ticket(ref, pnl, **kw):
    leg = {"event_id": 100, "event_date": "2026-12-10T00:00:00Z", "period": "Game"}
    t = dict(run_id=1, bovada_reference=ref, ticket_status="SETTLED", lifecycle="[]", raw_transaction_ids="[]",
             placed_utc="2026-12-09T20:00:00+00:00", settled_utc="2026-12-10T03:00:00+00:00", bet_type="Single",
             legs=1, legs_json=json.dumps([leg]), sport="NBA", market="Spread", market_scope="MODEL_MARKET",
             is_live=0, away="Boston Celtics", home="Atlanta Hawks", selection="Boston Celtics -5", direction="Away",
             price_american=-110.0, risk_cents=1100, result="WIN" if (pnl or 0) > 0 else "LOSS", net_pnl_cents=pnl,
             net_pnl_basis="RAW_LIFECYCLE", baseline_status="NOT_IN_BASELINE", period="AFTER_BASELINE")
    t.update(kw)
    return t


def _row(**kw):
    r = dict(sport="NBA", event_id="100", market="Spread", side="Away", line=-5.0, american_odds=-110.0,
             away="Boston Celtics", home="Atlanta Hawks", start_time_utc="2026-12-10T00:00:00+00:00",
             model_release_id=R4, release_role="CHAMPION", original_tier="B", model_status="EVALUATED",
             status="PRODUCTION_QUALIFIED", ev=0.05, research_ev="", quote_as_of_utc="2026-12-09T14:00:00+00:00",
             score_as_of_utc="2026-12-09T14:00:00+00:00")
    r.update(kw)
    return r


class WeeklyPackage(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        d = Path(self.tmp.name)
        self.acct, self.scoring, self.data = d / "accounts.sqlite", d / "scoring.sqlite", d / "data"
        self.data.mkdir()
        con = open_accounts_db(self.acct)
        con.execute("INSERT INTO dq_runs VALUES (1, '2026-12-10T12:00:00Z', 't', 'x', 0, 'PASSED', '{}', '{}')")
        tickets = [_ticket("S1", 1000),                                                     # signal, exact
                   _ticket("S2", -1100, direction="Home", selection="Atlanta Hawks +5"),    # against model (D4)
                   _ticket("P1", 5000, bet_type="Parlay", legs=2, legs_json="[{},{}]"),     # multi-leg
                   _ticket("N1", -500, sport="NHL"),                                        # other sport (D5)
                   _ticket("O1", None, ticket_status="OPEN", result="OPEN")]                # open: no P&L
        cols = list(tickets[0])
        con.executemany(f"INSERT INTO c_raw_tickets ({','.join(cols)}) VALUES ({','.join('?' * len(cols))})",
                        [tuple(t[c] for c in cols) for t in tickets])
        con.commit()
        con.close()
        s = sqlite3.connect(self.scoring)
        s.execute("CREATE TABLE pipeline_runs (run_key TEXT PRIMARY KEY, sport TEXT, run_dir TEXT, started_utc TEXT)")
        s.execute("CREATE TABLE pipeline_sheet_rows (run_key TEXT, row_no INTEGER, row_json TEXT)")
        s.execute("INSERT INTO pipeline_runs VALUES ('NBA:2026-12-10:A', 'NBA', ?, '2026-12-09T14:00:00+00:00')",
                  (str(self.data / "daily/NBA/runs/A"),))
        rows = [_row(), _row(side="Home", line=5.0, original_tier="Pass", ev=-0.04, status="PASS")]
        s.executemany("INSERT INTO pipeline_sheet_rows VALUES ('NBA:2026-12-10:A', ?, ?)",
                      [(i, json.dumps(r)) for i, r in enumerate(rows, 1)])
        s.commit()
        s.close()

    def tearDown(self):
        self.tmp.cleanup()

    def test_link_then_package(self):
        now = datetime(2026, 12, 10, 12, tzinfo=timezone.utc)
        res = link_tickets(self.acct, self.scoring, self.data, now=now)
        self.assertEqual(res["counts"], {"SHEET_SIGNAL_EXACT": 2, "SHEET_SCORED_NOT_SIGNAL": 1, "MULTI_LEG": 1,
                                         "NOT_ON_SHEET": 1})                 # S1 and the open O1 both signal
        self.assertEqual(link_tickets(self.acct, self.scoring, self.data, now=now)["status"], "UNCHANGED")
        sl = signal_links(self.acct)                                         # settled signal links only
        self.assertEqual([(lk["release_id"], lk["segment"]) for lk in sl["links"]], [(R4, "B")])

        w = weekly_report(self.acct, self.data, Path(self.tmp.name) / "out", now=now)
        rec = w["reconciliation"]
        self.assertTrue(rec["balanced"])
        self.assertEqual((rec["import_tickets"], rec["settled_total"], rec["signal_primary"]), (5, 44.0, 10.0))
        out = Path(w["dir"])
        self.assertEqual(sorted(p.name for p in out.iterdir()),
                         ["MANIFEST.json", "lookback_pnl.csv", "segment_pnl.csv", "ticket_sheet_links.csv",
                          "tickets.csv", "unattributed.csv"])
        with open(out / "segment_pnl.csv", encoding="utf-8") as f:
            seg = {(r["segment"], r["kind"]): r for r in csv.DictReader(f)}
        self.assertEqual(seg[("B", "signal")]["pnl_to_date"], "10.0")
        self.assertEqual(seg[("Pass", "against model")]["pnl_to_date"], "-11.0")
        m = json.loads((out / "MANIFEST.json").read_text(encoding="utf-8"))
        self.assertEqual(set(m["files"]), {"lookback_pnl.csv", "segment_pnl.csv", "ticket_sheet_links.csv",
                                           "tickets.csv", "unattributed.csv"})


if __name__ == "__main__":
    unittest.main()
