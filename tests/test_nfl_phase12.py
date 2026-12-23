"""Offline price history, including gaps, revisions and retrospective closing comparisons."""
import hashlib
from pathlib import Path
import sqlite3
import tempfile
import unittest
from unittest.mock import patch
from dataclasses import replace
from datetime import datetime, timedelta, timezone

from scripts.nfl_history import Tick, annotate, describe, load_offers, transition, verify_receipt


class PriceHistory(unittest.TestCase):
    def setUp(self):
        self.start = datetime(2026, 12, 20, 18, tzinfo=timezone.utc)
        self.now = self.start - timedelta(hours=2)
        self.first = Tick(self.now - timedelta(hours=5), self.now - timedelta(hours=5),
                          self.start, 3.5, -115, "A", "q1")
        self.prior = replace(self.first, stamp=self.now-timedelta(hours=1),
                             receipt=self.now-timedelta(hours=1), line=3, price=-110, quote="q2")
        self.current = replace(self.prior, stamp=self.now, receipt=self.now, price=105, quote="q3")
        self.close = replace(self.current, stamp=self.start-timedelta(minutes=4),
                             receipt=self.start-timedelta(minutes=3), price=-120, quote="q4")
        self.ticks = [self.close, self.current, self.first, self.prior]
        self.scores = {self.prior: (-.01, "same"), self.current: (.02, "same")}

    def view(self, cutoff=None):
        return "\n".join(describe(self.ticks, self.scores, self.current, self.now, cutoff))

    def test_time_order_and_no_leak(self):
        result = self.view()
        self.assertIn("Opening observed", result)
        self.assertIn("+3.00 pp", result)
        self.assertIn("Newly positive", result)
        self.assertIn("line -0.5", result)
        self.assertNotIn("-120", result)
        self.assertLess(result.index("q1"), result.index("q2"))
        self.assertEqual(self.view(self.start-timedelta(seconds=1)), result)

    def test_closing_comparable_only(self):
        result = self.view(self.start)
        self.assertIn("CLV +11.82%", result)
        self.assertIn("observed", result)
        self.ticks[0] = replace(self.close, line=4)
        self.assertIn("line changed", self.view(self.start))
        self.ticks[0] = replace(self.close, receipt=self.start)
        self.assertIn("no fresh", self.view(self.start))

    def test_stale_unknown_and_conflict(self):
        self.assertIn("Stale", str(describe(self.ticks, {}, self.current,
                                             self.now+timedelta(minutes=16), None)))
        self.assertIn("Missing", str(describe([], {}, None, self.now, None)))
        self.ticks.append(replace(self.prior, price=125))
        with self.assertRaises(ValueError):
            self.view()

    def test_basis_line_and_missing_are_distinct(self):
        self.assertIn("Lost edge", transition((.02,"a"), (0,"a")))
        self.assertIn("unavailable", transition((.02,"a"), (None,"a")))
        self.assertIn("basis", transition((.02,"a"), (.03,"b")))
        self.assertIn("Remains positive", transition((.02,"a"), (.03,"a")))
        self.assertIn("Nonpositive", transition((0,"a"), (-.03,"a")))
        self.scores.pop(self.prior)
        self.assertNotIn("Newly positive", self.view())

    def test_no_synthetic_close_or_repeated_quote(self):
        self.ticks = [self.current, self.current]
        self.assertEqual(self.view().count("q3"), 1)
        self.assertIn("no fresh", self.view(self.start))
        self.ticks = [replace(self.first, kickoff=self.now), self.current, self.close]
        self.assertIn("kickoff", self.view(self.start))

    def test_missing_archive_and_integrity_are_distinct(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            sqlite3.connect(root/"gambling.sqlite").close()
            rows = [{}]
            args = root, {"started_utc": self.now.isoformat()}, [{"event_id":"x"}], rows
            with patch("scripts.nfl_history.capture_history", side_effect=FileNotFoundError):
                self.assertIn("missing", annotate(*args))
                self.assertEqual(rows[0]["history"]["ticks"], [])
            with patch("scripts.nfl_history.capture_history", side_effect=ValueError("drift")):
                with self.assertRaisesRegex(ValueError, "drift"):
                    annotate(*args)

    def test_response_digest_source_and_age(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            (root/"book.body").write_bytes(b"[]")
            meta = dict(body_file="book.body", sport="NFL", outcome="OK", http_status=200,
                        snapshot_as_of_utc=self.now.isoformat(), received_utc=self.now.isoformat(),
                        url="https://www.bovada.lv/test", body_sha256=hashlib.sha256(b"[]").hexdigest(),
                        cdn_age_seconds=901)
            self.assertEqual(load_offers(root, meta), {})
            for change in (dict(url="https://example.org/test"), dict(body_sha256="bad"),
                           dict(body_file="../book.body")):
                with self.assertRaises(ValueError):
                    load_offers(root, dict(meta, **change))

    def test_kickoff_revision_only_after_receipt(self):
        revised = self.start - timedelta(minutes=30)
        self.ticks[0] = replace(self.close, kickoff=revised, stamp=revised-timedelta(minutes=6),
                                receipt=revised-timedelta(minutes=5))
        self.assertIn("pending", self.view(revised-timedelta(minutes=7)))
        self.assertIn("CLV +11.82%", self.view(revised))

    def test_sqlite_receipt_drift(self):
        receipt = dict(attempt_id="B:1", run_id="B", snapshot_as_of_utc="2026-12-19T14:00:00Z",
                       received_utc="2026-12-19T14:01:01Z", cdn_age_seconds=60, variant="league")
        q = dict(source_attempt_id="B:1", snapshot_as_of_utc=receipt["snapshot_as_of_utc"],
                 cdn_age_seconds="60", source_variant="league")
        with sqlite3.connect(":memory:") as db:
            db.row_factory = sqlite3.Row
            db.execute("CREATE TABLE fetch_attempts(attempt_id,received_utc)")
            db.execute("INSERT INTO fetch_attempts VALUES (?,?)", ("B:1",receipt["received_utc"]))
            verify_receipt(db, receipt, q, False)
            with self.assertRaisesRegex(ValueError, "SQLite receipt"):
                verify_receipt(db, dict(receipt,received_utc="2026-12-19T14:02:00Z"), q, False)
