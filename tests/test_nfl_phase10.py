"""Offline Phase 10 checks. No scheduler or database mutations."""
from datetime import date, datetime, timedelta, timezone
from importlib.util import find_spec
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch


@unittest.skipUnless(find_spec("numpy") and find_spec("pandas"), "research dependencies")
class Monitoring(unittest.TestCase):
    def setUp(self):
        from scripts.research import nfl_phase10
        self.m = nfl_phase10
        self.day = date(2026, 12, 19)
        self.log = ""
        for slot in self.m.slots(self.day):
            stamp = (slot + timedelta(hours=6, minutes=1)).strftime("%Y%m%dT%H%M%SZ")
            self.log += (f"==== {slot:%a %m/%d/%Y %H:%M:%S}.00 NFL scheduled ====\n"
                         f"NFL 2026-W15 run {stamp} (test)\n"
                         f"recorded NFL:2026-W15:{stamp}: 24 sheet rows\n"
                         f"pinned NFL_LIVE_{stamp}_2026-W15: 7 pins\nexit 0\n")

    def test_slots(self):
        self.assertEqual(len(self.m.launches(self.log, self.day)), 3)
        for bad in ("", self.log*2, self.log.replace("scheduled", "manual", 1),
                    self.log.replace("exit 0", "exit 1", 1), self.log.replace("pinned", "absent")):
            with self.assertRaises(ValueError):
                self.m.launches(bad, self.day)

    def test_drift_requires_identical_basis_and_price(self):
        row = dict(model_status="SCORED", p_win=".51", p_win_given_decisive="", event_id="1",
                   market="Total", side="Over", line="42", american_odds="-110",
                   model_release_id="release", probability_basis="original")
        before, _ = self.m.inventory([row])
        for change in (dict(american_odds="-112"), dict(probability_basis="conditional"),
                       dict(side="Under"), dict(model_release_id="other"), dict(line="41")):
            after, _ = self.m.inventory([dict(row, **change)])
            self.assertIsNone(self.m.drift(before, after)["max_abs_change"])
        after, _ = self.m.inventory([dict(row, p_win=".52")])
        self.assertEqual(self.m.drift(before, after)["changed"], 1)
        for bad in ([row, row], [dict(row, p_win="nan")], [dict(row, p_win="")],
                    [dict(row, p_win="", model_status="CONDITIONAL_SCORED")]):
            with self.assertRaises(ValueError):
                self.m.inventory(bad)

    def test_quote_receipt(self):
        now = datetime(2026, 12, 19, 14, tzinfo=timezone.utc)
        q = dict(source_attempt_id="a", snapshot_as_of_utc=now.isoformat(), cdn_age_seconds=0,
                 quote_status="OFFERED_PREGAME", market_id="m", price_id="p", outcome_id="o",
                 start_utc=(now+timedelta(hours=1)).isoformat())
        meta = dict(outcome="OK", url="example", attempt_id="a", received_utc=now.isoformat(),
                    snapshot_as_of_utc=now.isoformat(), cdn_age_seconds=0)
        self.assertEqual(self.m.receipt(q, meta, now), 0)
        for when in (now+timedelta(seconds=901), now-timedelta(seconds=1)):
            with self.assertRaises(ValueError):
                self.m.receipt(q, meta, when)
        with self.assertRaises(ValueError):
            self.m.receipt(dict(q, price_id=""), meta, now)

    def test_missing_grade_is_never_imputed(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            folder = root/"pregame-event-lock"
            folder.mkdir()
            (folder/"week15-events.json").write_text(json.dumps(
                {"events":{"game":{"start":"2026-12-19T12:00:00Z"}}}))
            trial = {"audit":{"game":{"status":"PENDING"}}}
            now = datetime(2026, 12, 20, 1, tzinfo=timezone.utc)
            self.assertEqual(self.m.result_gaps(root, trial, now), ["game"])
            self.assertEqual(trial["audit"]["game"]["status"], "PENDING")
            with self.assertRaisesRegex(ValueError, "population drift"):
                self.m.result_gaps(root, {"audit": {}}, now)

    def test_failures_keep_review_open(self):
        with tempfile.TemporaryDirectory() as tmp, patch.object(self.m, "datetime", wraps=datetime) as clock:
            clock.now.return_value = datetime(2026, 12, 20, 1, tzinfo=timezone.utc)
            root = Path(tmp)
            (root/"logs").mkdir()
            (root/"logs/morning_nfl.log").write_text(self.log)
            with patch.object(self.m, "verify_board", side_effect=ValueError("broken seal")), \
                    patch.object(self.m, "evaluate", side_effect=ValueError("missing lock")):
                report = self.m.monitor(root, self.day, root)
            self.assertEqual(len(report["issues"]), 4)
            self.assertEqual(report["status"], "REVIEW_REQUIRED")
            self.assertFalse(report["acceptance"])
            self.assertFalse(report["authority_change"])
