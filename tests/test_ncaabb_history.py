import sqlite3
import unittest
from datetime import date

from gambling.accounts.ncaabb_attribution import windows


class HistoryCoverage(unittest.TestCase):
    def setUp(self):
        self.db = sqlite3.connect(":memory:")
        self.addCleanup(self.db.close)
        self.db.execute("create table coverage_windows(from_utc,to_utc,covers,status)")

    def add(self, a, b):
        self.db.execute("insert into coverage_windows values(?,?,1,'COMPLETE')", (a, b))

    def test_partial_year(self):
        self.add("2026-09-20T05:00:00Z", "2026-12-15T14:16:00Z")
        first, stop, tracked, _, complete = windows(self.db)
        self.assertEqual(tracked.date(), date(2026, 9, 20))
        self.assertEqual(
            (first, stop, complete), (date(2026, 11, 16), date(2026, 12, 14), True)
        )

    def test_gap(self):
        self.add("2026-01-01T06:00:00Z", "2026-12-02T00:00:00Z")
        self.add("2026-12-03T06:00:00Z", "2026-12-15T14:16:00Z")
        with self.assertRaises(ValueError):
            windows(self.db)

    def test_overlap(self):
        self.add("2026-01-01T06:00:00Z", "2026-10-10T00:00:00Z")
        self.add("2026-09-20T05:00:00Z", "2026-12-15T14:16:00Z")
        self.assertTrue(windows(self.db)[-1])


class SettlementGate(unittest.TestCase):
    def test_new_ticket_needs_an_original_prediction_link(self):
        import json

        from gambling.accounts.ncaabb_attribution import classify

        ticket = {
            "ticket_status": "SETTLED",
            "legs": 1,
            "bet_type": "Single",
            "is_live": 0,
            "market_scope": "MODEL_MARKET",
            "placed_utc": "2026-11-15T18:30:00Z",
            "bovada_reference": "fixture",
        }
        leg = {
            "sport": "NCAABB",
            "market": "Moneyline",
            "direction": "Home",
            "price_american": -120,
            "selection": "Team A",
        }
        ticket.update(leg)
        leg.update(period="Game", event_id=1, event_date="2026-11-15T19:30:00Z")
        ticket["legs_json"] = json.dumps([leg])
        stamp = "2026-11-15T17:30:00Z"
        score = {
            "event_id": "1",
            "market": "Moneyline",
            "side": "Home",
            "selection_side": "Home",
            "score_id": "p1",
            "model_version": "NCAABB_V4_THROUGH2025",
            "model_role": "CHAMPION",
            "action_status": "PRODUCTION_QUALIFIED",
            "quoted_line": None,
            "line": None,
            "quoted_odds": -120,
            "odds_american": -120,
            "period": "Full game",
            "pregame_quote": 1,
            "production_authorized": 1,
            "quote_status": "OFFERED_PREGAME",
            "scored_time_provenance": "RUN_COMPLETION_TIMESTAMP",
            "qt": stamp,
            "quote_captured_utc": stamp,
            "scored_at_utc": "2026-11-15T18:00:00Z",
            "start_utc": leg["event_date"],
            "source_sha256": "0" * 64,
            "tier": "B",
            "batch_id": "run",
            "quote_id": "q",
            "source_row_json": json.dumps(
                {
                    "selected_side": "Home",
                    "quoted_odds": -120,
                    "stake_eligible": True,
                    "tier": "B",
                    "full_segment": "example",
                }
            ),
        }

        def evaluate(links, **changes):
            return classify(ticket, None, {}, {"1": [score | changes]}, links)[1]

        self.assertIsNone(evaluate(set()))
        self.assertIsNone(evaluate({"p1", "p2"}))
        self.assertEqual(evaluate({"p1"})["segment"], "example")
        for update in [
            {"production_authorized": 0},
            {"model_role": "CHALLENGER"},
            {"quoted_odds": -119},
            {"scored_at_utc": "2026-11-15T18:31:00Z"},
            {"quote_status": "CLOSED"},
        ]:
            self.assertIsNone(evaluate({"p1"}, **update))
        for state in ("VOID", "OPEN"):
            ticket["ticket_status"] = state
            self.assertIsNone(evaluate({"p1"}))


class ProvenanceTests(unittest.TestCase):
    def test_duplicate_gate_drift(self):
        from gambling.accounts.ncaabb_attribution import keep_score

        for field in (
            "scored_at_utc",
            "qt",
            "source_row_json",
            "action_status",
            "start_utc",
        ):
            pinned = {field: "original"}
            index = {}
            keep_score(index, "one", pinned)
            keep_score(index, "one", dict(pinned, release_id=None))
            self.assertIs(index["one"], pinned)
            with self.assertRaises(ValueError):
                keep_score(index, "one", {field: "changed"})

    def test_new_import_requires_new_dq(self):
        from gambling.accounts.ncaabb_attribution import require_current

        with sqlite3.connect(":memory:") as db:
            db.executescript("""
            create table dq_runs(run_id,status,started_utc,raw_transactions);
            insert into dq_runs values(1,'PASSED','2026-12-15T00:00:00Z',0);
            create view latest_passed_run as select run_id from dq_runs;
            create table import_runs(import_id,started_utc);
            insert into import_runs values(1,'2026-12-14T00:00:00Z');
            create table raw_transactions(id);
            """)
            self.assertEqual(require_current(db), 1)
            db.execute("insert into import_runs values(2,'2026-12-16T00:00:00Z')")
            with self.assertRaises(ValueError):
                require_current(db)
            db.execute("delete from import_runs where import_id=2")
            db.execute("insert into raw_transactions values(1)")
            with self.assertRaises(ValueError):
                require_current(db)
