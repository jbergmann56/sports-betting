"""Import -> link -> weekly P&L package, on a synthetic accounts DB and scoring DB (attribution spec 4-6)."""
import csv
import json
import sqlite3
import tempfile
import unittest
from datetime import date, datetime, timezone
from pathlib import Path

from gambling.accounts.importer import open_accounts_db
from gambling.accounts.sheet_links import link_tickets, signal_links
from gambling.accounts.weekly_report import report_week, weekly_report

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
             status="PRODUCTION_QUALIFIED", ev=0.05, p_win=0.56, p_push=0.03, research_ev="",
             quote_id="BOVADA:1", quote_as_of_utc="2026-12-09T14:00:00+00:00",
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
        tickets = [_ticket("S1", 1000, settled_utc="2026-12-13T03:00:00+00:00"),         # signal; Sat 12/12 CT
                   _ticket("S2", -1100, direction="Home", selection="Atlanta Hawks +5"),    # against model (D4)
                   _ticket("M1", 900, market="Total", direction="Over", selection="Over 220"),  # not evaluated
                   _ticket("P1", 5000, bet_type="Parlay", legs=2, legs_json="[{},{}]"),     # multi-leg
                   _ticket("N1", -500, sport="NHL"),                                        # other sport (D5)
                   _ticket("O1", None, ticket_status="OPEN", result="OPEN")]                # open: no P&L
        cols = list(tickets[0])
        con.executemany(f"INSERT INTO c_raw_tickets ({','.join(cols)}) VALUES ({','.join('?' * len(cols))})",
                        [tuple(t[c] for c in cols) for t in tickets])
        con.commit()
        con.close()
        self._coverage()
        s = sqlite3.connect(self.scoring)
        s.execute("CREATE TABLE pipeline_runs (run_key TEXT PRIMARY KEY, sport TEXT, run_dir TEXT, started_utc TEXT)")
        s.execute("CREATE TABLE pipeline_sheet_rows (run_key TEXT, row_no INTEGER, quote_id TEXT, model_release_id TEXT, "
                  "row_json TEXT)")
        s.execute("INSERT INTO pipeline_runs VALUES ('NBA:2026-12-10:A', 'NBA', ?, '2026-12-09T14:00:00+00:00')",
                  (str(self.data / "daily/NBA/runs/A"),))
        rows = [_row(), _row(side="Home", line=5.0, original_tier="Pass", ev=-0.04, status="PASS", quote_id="BOVADA:2"),
                _row(market="Total", side="Over", line=220.0, original_tier="NONE", ev="", p_win="", p_push="",
                     model_status="NOT_EVALUATED_BY_MODEL", status="NOT_EVALUATED_BY_MODEL", quote_id="BOVADA:3")]
        s.executemany("INSERT INTO pipeline_sheet_rows VALUES ('NBA:2026-12-10:A', ?, ?, ?, ?)",
                      [(i, r["quote_id"], R4, json.dumps(r)) for i, r in enumerate(rows, 1)])
        s.commit()
        s.close()

    def _coverage(self):
        """Export cutoff Tue 2026-12-15 05:00 UTC (Mon 12/14 23:00 CT) -> report week Mon 12/7 - Sun 12/13."""
        con = sqlite3.connect(self.acct)
        cols = [r[1] for r in con.execute("PRAGMA table_info(export_runs)")]
        notnull = {r[1]: r[2] for r in con.execute("PRAGMA table_info(export_runs)") if r[3]}
        vals = {c: ("e1" if c == "stem" else 0 if "INT" in notnull[c].upper() else "x") for c in notnull}
        vals["stem"] = "e1"
        if "status" in vals:
            vals["status"] = "COMPLETE"
        con.execute(f"INSERT INTO export_runs ({','.join(vals)}) VALUES ({','.join('?' * len(vals))})", tuple(vals.values()))
        con.execute("INSERT INTO coverage_windows VALUES ('e1', '2026-11-01T00:00:00+00:00', "
                    "'2026-12-15T05:00:00+00:00', 1, 'COMPLETE')")
        con.commit()
        con.close()

    def tearDown(self):
        self.tmp.cleanup()

    def test_lookback_basis(self):
        from gambling.accounts.weekly_report import _lookback_basis
        roles = {R4: "CHAMPION", "NBA_R3_20261029": "CHALLENGER"}
        self.assertEqual([_lookback_basis(R4, {}, roles), _lookback_basis("NBA_R3_20261029", {}, roles),
                          _lookback_basis("slate_champion", {}, roles), _lookback_basis("stale_champion", {}, roles),
                          _lookback_basis("x", {"attribution_basis": "retrospective_champion"}, roles),
                          _lookback_basis("x", {}, roles)],
                         ["retrospective_champion", "retrospective_challenger", "retrospective_champion",
                          "retrospective_shadow", "retrospective_champion", "retrospective_unlabelled"])

    def test_report_week_is_last_complete_monday_to_sunday_ct(self):
        self.assertEqual(report_week(datetime(2026, 12, 15, 5, tzinfo=timezone.utc)),     # Mon 12/14 23:00 CT
                         (date(2026, 12, 7), date(2026, 12, 13)))
        self.assertEqual(report_week(datetime(2026, 12, 14, 6, tzinfo=timezone.utc)),     # Mon 12/14 00:00 CT
                         (date(2026, 12, 7), date(2026, 12, 13)))

    def test_link_then_package(self):
        now = datetime(2026, 12, 15, 12, tzinfo=timezone.utc)
        res = link_tickets(self.acct, self.scoring, self.data, now=now)
        self.assertEqual(res["counts"], {"SHEET_SIGNAL_EXACT": 2, "SHEET_SCORED_NOT_SIGNAL": 2, "MULTI_LEG": 1,
                                         "NOT_ON_SHEET": 1})                 # S1 and the open O1 both signal
        self.assertEqual(link_tickets(self.acct, self.scoring, self.data, now=now)["status"], "UNCHANGED")
        sl = signal_links(self.acct)                                         # settled signal links only
        self.assertEqual([(lk["release_id"], lk["segment"]) for lk in sl["links"]], [(R4, "B")])

        w = weekly_report(self.acct, self.data, Path(self.tmp.name) / "out", now=now)
        rec = w["reconciliation"]
        self.assertTrue(rec["balanced"], rec["checks"])
        self.assertEqual((rec["tickets"], rec["settled_pnl_usd"], rec["signal_primary_pnl_usd"]), (6, 53.0, 10.0))
        self.assertEqual((w["report_week"]["start_ct"], w["report_week"]["end_ct"]), ("2026-12-07", "2026-12-13"))
        self.assertEqual(w["to_date"]["through_cutoff_ct"], "12/14/2026 11:00 PM CT")
        out = Path(w["dir"])
        self.assertEqual(out.name, "2026-12-14")                             # export cutoff date, Central
        self.assertEqual(sorted(p.name for p in out.iterdir()),
                         ["MANIFEST.json", "lookback_pnl.csv", "segment_pnl.csv", "ticket_sheet_links.csv",
                          "tickets.csv", "unattributed.csv"])
        with open(out / "segment_pnl.csv", encoding="utf-8") as f:
            seg = {(r["segment"], r["kind"]): r for r in csv.DictReader(f)}
        self.assertEqual(set(seg), {("B", "signal"), ("Pass", "against_model")})   # not-evaluated M1 is not here
        b = seg[("B", "signal")]
        self.assertEqual((b["week_bets"], b["week_pnl_usd"], b["to_date_wins"], b["to_date_prob_bets"]),
                         ("1", "10.0", "1", "1"))
        self.assertEqual((b["to_date_sum_p_win"], b["to_date_sum_p_push"]), ("0.56", "0.03"))
        self.assertAlmostEqual(float(b["to_date_expected_pnl_usd"]), 11 * (0.56 * 100 / 110 - 0.41), places=2)
        self.assertEqual(seg[("Pass", "against_model")]["to_date_pnl_usd"], "-11.0")
        with open(out / "unattributed.csv", encoding="utf-8") as f:
            codes = {r["bovada_reference"]: r["reason_code"] for r in csv.DictReader(f)}
        self.assertEqual(codes, {"S2": "AGAINST_MODEL_EV", "M1": "MISSING_PROBABILITY", "P1": "MULTI_LEG",
                                 "N1": "UNSUPPORTED_SPORT"})
        m = json.loads((out / "MANIFEST.json").read_text(encoding="utf-8"))
        self.assertEqual(set(m["files"]), {"lookback_pnl.csv", "segment_pnl.csv", "ticket_sheet_links.csv",
                                           "tickets.csv", "unattributed.csv"})
        self.assertEqual(m["partial_week_after_report_week"]["settled_tickets"], 0)
        self.assertFalse(m["views"]["segment_pnl_additive_across_releases"])

if __name__ == "__main__":
    unittest.main()
