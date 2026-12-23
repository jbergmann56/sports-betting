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
             quote_status="OFFERED_PREGAME", release_wager_authorized="TRUE",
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
                   _ticket("N1", -500, sport="NHL"),         # NHL (linker /7): no NHL run recorded, so PRE_ARCHIVE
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
        import hashlib
        capture = self.data / "captures" / "test"
        capture.mkdir(parents=True)
        self.body = capture / "book.body"
        self.body.write_bytes(b"synthetic response")
        s.execute("CREATE TABLE fetch_attempts (attempt_id, sport, received_utc, url, run_id, body_file, "
                  "body_sha256, outcome, http_status)")
        s.execute("INSERT INTO fetch_attempts VALUES (1,'NBA',?,'https://www.bovada.lv/test','test',"
                  "'book.body',?,'OK',200)", (rows[0]["quote_as_of_utc"], hashlib.sha256(self.body.read_bytes()).hexdigest()))
        s.execute("CREATE TABLE observed (attempt_id, sport, event_id, price_id, market, side, "
                  "line, odds_american, quote_captured_utc, start_utc, received_utc, pregame_quote, period, quote_status)")
        s.execute("CREATE VIEW quote_observations AS SELECT * FROM observed")
        for r in rows:
            s.execute("INSERT INTO observed VALUES (1,'NBA','100',?,?,?,?,?,?,?,?,1,'Game','OFFERED_PREGAME')",
                      (r["quote_id"].split(":")[1], r["market"], r["side"], r["line"], r["american_odds"],
                       r["quote_as_of_utc"], r["start_time_utc"], r["quote_as_of_utc"]))
        s.execute("CREATE TABLE saved AS SELECT * FROM observed")
        s.commit()
        s.close()
        self.run_dir = self.data / "daily/NBA/runs/A"         # the sealed run folder (linker /3: INTACT only)
        self.run_dir.mkdir(parents=True)
        cols = list(dict.fromkeys(k for r in rows for k in r)) + ["model_release_id"]
        with open(self.run_dir / "betsheet_v1.csv", "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=list(dict.fromkeys(cols)), lineterminator="\n")
            w.writeheader()
            w.writerows({**r, "model_release_id": R4} for r in rows)
        from gambling.pipeline import run_archive
        run_archive.seal(self.run_dir, now=datetime(2026, 12, 9, 14, 5, tzinfo=timezone.utc))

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

    def test_observation_must_be_the_right_contract_received_before_scoring(self):
        from gambling.accounts.sheet_links import load_sheet_rows
        from contextlib import closing
        for field, value in (("side", "Home"), ("line", 8.5), ("price_id", "other"),
                             ("odds_american", -115), ("event_id", "999"), ("pregame_quote", 0),
                             ("start_utc", "2026-12-11T00:00:00Z")):
            with self.subTest(field=field), closing(sqlite3.connect(self.scoring)) as con:
                con.execute(f"UPDATE observed SET {field}=? WHERE price_id='1'", (value,))
                con.commit()
                rows, _ = load_sheet_rows(self.scoring, self.data)
                self.assertFalse(rows[0]["_receipt_sha"])
                con.execute("DELETE FROM observed")
                con.execute("INSERT INTO observed SELECT * FROM saved")
                con.commit()
        with closing(sqlite3.connect(self.scoring)) as con:
            for table in ("observed", "fetch_attempts"):
                con.execute(f"UPDATE {table} SET received_utc='2026-12-09T14:01:00Z'")
            con.commit()
        self.assertFalse(load_sheet_rows(self.scoring, self.data)[0][0]["_receipt_sha"])

    def test_incomplete_link_batch_is_never_published(self):
        from contextlib import closing
        link_tickets(self.acct, self.scoring, self.data)
        with closing(sqlite3.connect(self.acct)) as con:
            con.execute("""CREATE TRIGGER fail_link BEFORE INSERT ON ticket_sheet_links
                           WHEN NEW.bovada_reference='S2'
                           BEGIN SELECT RAISE(ABORT,'injected failure'); END""")
            con.commit()
        self.body.write_bytes(b"changed receipt")
        with self.assertRaisesRegex(sqlite3.IntegrityError, "injected failure"):
            link_tickets(self.acct, self.scoring, self.data)
        with closing(sqlite3.connect(self.acct)) as con:
            self.assertEqual(con.execute("SELECT count(*) FROM link_runs").fetchone()[0], 1)
            self.assertEqual(con.execute("SELECT count(*) FROM ticket_sheet_links WHERE link_run_id<>1").fetchone()[0], 0)
        self.assertEqual(len(signal_links(self.acct)["links"]), 1)

    def test_shared_history_revision_preserves_nba_and_still_detects_changes(self):
        from unittest.mock import patch
        from gambling.accounts.sheet_links import current_linker, LINKER
        self.assertFalse(current_linker(LINKER + "0"))
        self.assertFalse(current_linker(LINKER + "/invalid"))
        self.assertTrue(current_linker(LINKER + "/NCAABB-BLOCKED"))
        history = dict(dq=1, rows=[], fingerprint="a"*64)
        with patch("gambling.accounts.ncaabb_history.configured", return_value=history):
            self.assertEqual(link_tickets(self.acct, self.scoring, self.data)["status"], "LINKED")
            self.assertEqual(link_tickets(self.acct, self.scoring, self.data)["status"], "UNCHANGED")
            self.assertEqual(len(signal_links(self.acct)["links"]), 1)
            self.assertTrue(weekly_report(self.acct, self.data, self.data / "out")["reconciliation"]["balanced"])
            history["fingerprint"] = "b"*64
            self.assertEqual(link_tickets(self.acct, self.scoring, self.data)["status"], "LINKED")

    def test_old_version_and_tampered_receipt_cannot_supply_cash(self):
        from unittest.mock import patch
        with patch("gambling.accounts.sheet_links.LINKER", "legacy"):
            link_tickets(self.acct, self.scoring, self.data)
        self.assertEqual(signal_links(self.acct)["blocked"], "RELINK_REQUIRED")
        with self.assertRaisesRegex(RuntimeError, "stale attribution"):
            weekly_report(self.acct, self.data, self.data / "out")
        self.assertEqual(link_tickets(self.acct, self.scoring, self.data)["status"], "LINKED")
        self.body.write_bytes(b"changed")
        self.assertEqual(link_tickets(self.acct, self.scoring, self.data)["status"], "LINKED")
        self.assertFalse(signal_links(self.acct)["links"])
        self.assertEqual(link_tickets(self.acct, self.scoring, self.data)["status"], "UNCHANGED")

    def test_link_then_package(self):
        now = datetime(2026, 12, 15, 12, tzinfo=timezone.utc)
        res = link_tickets(self.acct, self.scoring, self.data, now=now)
        self.assertEqual(res["counts"], {"SHEET_SIGNAL_EXACT": 2, "SHEET_SCORED_NOT_SIGNAL": 2, "MULTI_LEG": 1,
                                         "PRE_ARCHIVE": 1})                  # S1 and the open O1 both signal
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
                          "tickets.csv", "unattributed.csv", "user_paste_links.csv",
                          "user_paste_segment_pnl.csv"])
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
                                 "N1": "PRE_ARCHIVE"})
        self.assertEqual((b["to_date_prob_pnl_usd"], b["to_date_uncovered_bets"]), ("10.0", "0"))
        self.assertAlmostEqual(float(b["to_date_residual_pnl_usd"]),
                               10.0 - 11 * (0.56 * 100 / 110 - 0.41), places=2)
        m = json.loads((out / "MANIFEST.json").read_text(encoding="utf-8"))
        self.assertEqual(m["data_quality"]["links_by_archive_status"], {"INTACT": 4})
        self.assertEqual(set(m["files"]), {"lookback_pnl.csv", "segment_pnl.csv", "ticket_sheet_links.csv",
                                           "tickets.csv", "unattributed.csv", "user_paste_links.csv",
                                           "user_paste_segment_pnl.csv"})
        self.assertEqual(m["partial_week_after_report_week"]["settled_tickets"], 0)
        self.assertFalse(m["views"]["segment_pnl_additive_across_releases"])
    def test_unsealed_run_gives_no_strict_links_but_cash_still_balances(self):
        (self.run_dir / "run_archive.json").unlink()
        now = datetime(2026, 12, 15, 12, tzinfo=timezone.utc)
        res = link_tickets(self.acct, self.scoring, self.data, now=now)
        self.assertEqual(res["counts"], {"NOT_ON_SHEET": 4, "PRE_ARCHIVE": 1, "MULTI_LEG": 1})
        self.assertEqual(res["runs_by_evidence_status"], {"UNSEALED": 1})
        w = weekly_report(self.acct, self.data, Path(self.tmp.name) / "out", now=now)
        self.assertTrue(w["reconciliation"]["balanced"])
        with open(Path(w["dir"]) / "unattributed.csv", encoding="utf-8") as f:
            codes = {r["bovada_reference"]: r["reason_code"] for r in csv.DictReader(f)}
        self.assertEqual({codes[k] for k in ("S1", "S2", "M1", "O1")}, {"SEAL_BROKEN"})


class MatchedCohort(unittest.TestCase):
    """PR #73 G1 synthetic example: the residual uses only the covered ticket (+85.91, not -14.09)."""

    def test_residual_on_covered_tickets_only(self):
        from gambling.accounts.weekly_report import _segment_rows
        base = dict(sport="NFL", release_id="R", market="Spread", segment="A", attribution_class="SHEET_SIGNAL_EXACT",
                    reason_code="SIGNAL_EXACT", ticket_status="SETTLED", settled_utc="2026-12-10T03:00:00+00:00",
                    risk_cents=10000, p_push_scored=0.0)
        covered = dict(base, bovada_reference="A", net_pnl_cents=9091, result="WIN", p_win_scored=0.55, ev_placed=0.05)
        uncovered = dict(base, bovada_reference="B", net_pnl_cents=-10000, result="LOSS", p_win_scored=None,
                         ev_placed=None, p_win_decisive_scored=0.55)
        [r] = _segment_rows([covered, uncovered, dict(covered)], (date(2026, 12, 7), date(2026, 12, 13)))
        self.assertEqual((r["to_date_bets"], r["to_date_pnl_usd"], r["to_date_expected_pnl_usd"]), (2, -9.09, 5.0))
        self.assertEqual((r["to_date_prob_bets"], r["to_date_prob_pnl_usd"], r["to_date_residual_pnl_usd"]),
                         (1, 90.91, 85.91))
        self.assertEqual((r["to_date_uncovered_bets"], r["to_date_uncovered_pnl_usd"]), (1, -100.0))
        self.assertEqual((r["to_date_decisive_bets"], r["to_date_decisive_wins"]), (1, 0))
        [z] = _segment_rows([uncovered], (date(2026, 12, 7), date(2026, 12, 13)))
        self.assertIsNone(z["to_date_expected_pnl_usd"])
        self.assertIsNone(z["to_date_residual_pnl_usd"])


if __name__ == "__main__":
    unittest.main()
