import csv
import unittest
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

DATA = Path(__file__).resolve().parents[2] / "docs/research/reproduction/nhl-2026-12-04"


def records(name):
    with (DATA / name).open(newline="") as source:
        return list(csv.DictReader(source))


class ScheduleAuditTests(unittest.TestCase):
    def test_coverage_and_official_clock(self):
        audit = records("cc_nhl_schedule_audit.csv")
        eligible = [r for r in records("cc_nhl_rendered_coupon_timing.csv")
                    if int(r["seconds_to_nominal_start"]) > 0]
        key = lambda r: (r["capture"], r["warc_sha256"], r["event_link"])
        self.assertCountEqual(map(key, audit), map(key, eligible))
        known = {r["game_id"] for name in ("wayback_pregame_boards_v4_selection.csv",
                                           "wayback_pre2023_multisport_side_observations.csv")
                 for r in records(name)}
        self.assertEqual(Counter(r["status"] for r in audit), {
            "matched_before_start": 376, "after_official_start": 1, "aggregate": 6,
            "unresolved_schedule": 17})
        for r in audit:
            self.assertFalse(r["identifier_candidates"])
            if r["game_id"]:
                capture = datetime.strptime(r["capture"], "%Y%m%d%H%M%S").replace(tzinfo=timezone.utc)
                delta = (datetime.fromisoformat(r["official_start"])-capture).total_seconds()
                self.assertEqual(int(r["seconds_to_start"]), int(delta))
                self.assertEqual(r["existing_board"] == "1", r["game_id"] in known)
                self.assertEqual(delta > 0, r["status"] == "matched_before_start")
