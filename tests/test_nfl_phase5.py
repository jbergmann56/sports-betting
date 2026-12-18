"""Offline checks for NFL reconciliation and scheduled evidence."""
import unittest
from datetime import date, timedelta
from pathlib import Path
from unittest.mock import patch
from itertools import product

from gambling.core.quotes import SIDES
from gambling.pipeline.nfl import SHEET_RELEASES
from scripts.verify_nfl_run import check_rows
from scripts.verify_nfl_schedule import check, inspect_log, slots


class NFLChecks(unittest.TestCase):
    def setUp(self):
        self.q = [dict(event_id="1", market=m, side=s, quote_id=m+s, line=None, american_odds=-110,
                       quote_as_of_utc="2026-12-18T12:00:00Z") for m in SIDES for s in SIDES[m]]
        self.rows = [dict(q, model_release_id=rid, model_status="EVALUATED", status="PASS", release_role="SHADOW")
                     for q, rid in product(self.q, SHEET_RELEASES)]

    def test_exact_release_population(self):
        self.assertEqual(check_rows(self.q, self.rows, 1)["rows"], 24)
        self.rows[-1] = self.rows[0]
        with self.assertRaises(ValueError):
            check_rows(self.q, self.rows)

    def test_changed_price(self):
        self.rows[0]["american_odds"] = -115
        with self.assertRaises(ValueError):
            check_rows(self.q, self.rows)

    def test_special_days(self):
        self.assertEqual(len(slots(date(2026, 12, 19))), 3)
        self.assertEqual(len(slots(date(2026, 12, 25))), 4)

    def test_scheduled_proof_requires_every_slot(self):
        end = date(2026, 12, 24)
        records = []
        for i in range(7):
            for slot in slots(end - timedelta(days=i)):
                stamp = (slot + timedelta(hours=6, minutes=1)).strftime("%Y%m%dT%H%M%SZ")
                records.append(f"==== {slot:%a %m/%d/%Y %H:%M:%S}.00 NFL scheduled ====\n"
                               f"NFL 2026-W15 run {stamp} (test)\n"
                               f"recorded NFL:2026-W15:{stamp}: 24 sheet rows\n"
                               f"pinned NFL_LIVE_{stamp}_2026-W15: 7 pins\nexit 0\n")
        full = "".join(records)
        runs, issues = inspect_log(full, end)
        self.assertFalse(issues)
        self.assertEqual(len(runs), 14)
        for bad in (full + records[0], "".join(records[1:]), full.replace("exit 0", "exit 2", 1),
                    full.replace("pinned", "absent", 1),
                    full.replace(" NFL scheduled ", " NFL manual ", 1),
                    full.replace(" NFL scheduled ", " NFL ", 1),
                    full.replace("20261218T133100Z", "20261217T133100Z"),
                    full.replace("20261218T133100Z", "20261219T133100Z")):
            self.assertTrue(inspect_log(bad, end)[1])

    def test_archive_must_match_logged_identity(self):
        pair = ("2026-W15", "20261218T133100Z")
        result = dict(run="NFL:2026-W15:20261217T133100Z", source="PUBLIC_FEED_CAPTURE",
                      pipeline="gambling.pipeline.nfl/4")
        with patch.object(Path, "read_text", return_value=""), patch.object(Path, "is_file", return_value=True), \
                patch("scripts.verify_nfl_schedule.inspect_log", side_effect=lambda *_: ([pair], [])), \
                patch("scripts.verify_nfl_schedule.verify_saved", return_value=result):
            report = check(Path("."), date(2026, 12, 18))
            self.assertEqual(report["status"], "REVIEW_REQUIRED")
            self.assertIn("identity", report["issues"][0])
            result["run"] = "NFL:" + ":".join(pair)
            self.assertEqual(check(Path("."), date(2026, 12, 18))["status"], "READY_FOR_OWNER_REVIEW")
