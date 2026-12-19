"""Independent checks of manual NFL quote timing, with the archived Week 11 and 12 inputs."""
import csv
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from gambling.models.nfl import live
from gambling.pipeline import nfl_board as nb
from gambling.pipeline.common import PipelineError
from gambling.pipeline.nfl import run_nfl_week
from tests.test_nfl_board import FIX, TABLE
from tests.test_nba_adapter import MODEL_ENV


class ManualTimingTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.paste = self.root / "board.md"
        self.paste.write_text(TABLE, encoding="utf-8")
        self.games = live.read_games(FIX / "history.csv")

    def test_no_future_read_even_without_receipt(self):
        from datetime import datetime
        with self.assertRaisesRegex(PipelineError, "quote after run start"):
            run_nfl_week(12, self.paste, self.root, None, FIX / "history.csv",
                         as_of_utc="2026-11-28T14:00:01Z", now=datetime.fromisoformat("2026-11-28T14:00:00Z"))

    def test_received_only_keeps_evidence_and_does_not_call_scorer(self):
        with patch.object(live, "run_week_scorer") as scorer:
            with self.assertRaisesRegex(PipelineError, "MISSING_PREGAME_RECEIPT"):
                run_nfl_week(12, self.paste, self.root, None, FIX / "history.csv",
                             received_at_utc="2026-11-28T08:00:00-06:00")
            scorer.assert_not_called()
        blocked, = self.root.rglob("blocked.json")
        record = json.loads(blocked.read_text(encoding="utf-8"))
        b = record["board"]
        self.assertEqual(b["received_at_utc"], "2026-11-28T14:00:00+00:00")
        self.assertIsNone(b["user_asserted_as_of_utc"])
        self.assertEqual(b["excluded_started"], [])
        self.assertEqual(b["exclusion_counts"], {"MISSING_PREGAME_RECEIPT": 2,
                                                "KICKOFF_NOT_INDEPENDENTLY_VERIFIED": 1})
        for game in b["games"].values():
            self.assertEqual(game["freshness"], nb.FRESH_UNVERIFIED)
            self.assertIsNone(game["quote_as_of_utc"])
            self.assertIsNone(game["started"])
        for filename, digest in record["audit_files"].items():
            self.assertEqual(nb.sha(blocked.parent / "inputs" / filename), digest)
        with (blocked.parent / "inputs/board_capture.csv").open(newline="") as f:
            sides = list(csv.DictReader(f))
        self.assertEqual(len(sides), 12)
        self.assertFalse(any(r["snapshot_as_of_utc"] for r in sides))

    def test_received_after_kickoff_preserves_earlier_read_time(self):
        b = nb.load_board(self.paste, games=self.games, week=12, as_of_utc="2026-11-28T14:00:00Z",
                          received_at_utc="2026-12-01T16:00:00Z")
        self.assertTrue(all(g["started"] is False for g in b["per_game"].values()))
        self.assertEqual({r["snapshot_as_of_utc"] for r in b["rows"]}, {"2026-11-28T14:00:00+00:00"})

    def test_conflicts_and_naive_receipt_are_refused(self):
        for read, received in [("2026-11-28T14:00:01Z", "2026-11-28T14:00:00Z"),
                               (None, "2026-11-28T14:00:00")]:
            with self.subTest(received=received), self.assertRaises(PipelineError):
                nb.load_board(self.paste, games=self.games, week=12, as_of_utc=read, received_at_utc=received)
        with self.assertRaisesRegex(PipelineError, "conflicting"):
            nb.load_board(FIX / "n17_quotes.csv", games=self.games, week=11, as_of_utc="2026-11-17T14:00:00Z")
        with self.assertRaisesRegex(PipelineError, "conflicting"):
            nb.load_board(FIX / "n17_quotes.csv", games=self.games, week=11, received_at_utc="2026-11-17T13:00:00Z")

    @unittest.skipUnless(MODEL_ENV, "requires frozen scoring environment")
    def test_partial_board_preserves_distinct_times_and_excludes_only_affected_game(self):
        with (FIX / "n17_quotes.csv").open(newline="") as f:
            rows = [r for r in csv.DictReader(f) if r["model"] == "CHAMPION"]
        event = rows[0]["event_id"]
        rows[0]["quote_observed_utc"] = ""
        rows[1]["quote_observed_utc"] = "2026-11-17T13:50:00Z"
        path = self.root / "mixed.csv"
        with path.open("w", newline="") as f:
            w = csv.DictWriter(f, fieldnames=list(rows[0]))
            w.writeheader()
            w.writerows(rows)
        m = run_nfl_week(11, path, self.root, None, FIX / "history.csv",
                         received_at_utc="2026-11-17T14:00:00Z")
        b = m["inputs"]["board"]
        self.assertEqual(b["excluded_started"], [])
        self.assertEqual(b["excluded_missing_receipt"], [event])
        with (Path(m["run_dir"]) / "betsheet_v1.csv").open(newline="") as f:
            sheet = list(csv.DictReader(f))
        affected = [r for r in sheet if r["event_id"] == event]
        self.assertEqual(len(affected), 24)
        self.assertEqual(sum(not r["quote_as_of_utc"] for r in affected), 4)
        self.assertEqual(sum(r["quote_as_of_utc"] == "2026-11-17T13:50:00+00:00" for r in affected), 4)
        self.assertTrue(all(r["status"] == "UNSCORED" and "MISSING_PREGAME_RECEIPT" in r["status_reason"]
                            and not any(r[k] for k in ("p_win", "ev", "full_kelly", "adjusted_kelly")) for r in affected))
        self.assertTrue(any(r["ev"] for r in sheet if r["event_id"] != event))
