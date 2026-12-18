import csv
import json
import unittest
from collections import defaultdict
from datetime import datetime
from pathlib import Path

DATA = Path(__file__).resolve().parents[2] / "docs/research/reproduction/nhl-2026-12-04"


class CompanionEvidenceTests(unittest.TestCase):
    def test_all_capture_dates_and_request_links(self):
        dates = defaultdict(set)
        with (DATA / "cc_nhl_schedule_audit.csv").open(newline="") as f:
            captures = {(r["capture"], r["warc_sha256"]) for r in csv.DictReader(f)
                        if r["status"] == "matched_before_start"}
        for ts, _ in captures:
            dates[ts[:8]].add(ts)
        reqs = json.loads((DATA / "cc_nhl_companion_requests.json").read_text())
        self.assertCountEqual(captures, [(r["capture"], r["response_sha256"]) for r in reqs])
        self.assertTrue(all(r["same_url"] and r["request_type"] == "request" for r in reqs))
        index = json.loads((DATA / "cc_nhl_bovada_companion_index.json").read_text())
        self.assertCountEqual(dates, [r["day"] for r in index if r["captures"]])
        offsets = []
        def timestamp(s):
            return datetime.strptime(s, "%Y%m%d%H%M%S")
        for r in index:
            if not r["captures"]:
                self.assertEqual(r["day"], "20231128")
                self.assertTrue(any("hockey/nhl?" in url and "preMatchOnly=true" in url
                                    for _, url, _, _ in r["same_day_records"]))
                continue
            self.assertEqual(set(r["captures"]), dates[r["day"]])
            for ts, _, code, _ in r["same_day_records"]:
                self.assertEqual((ts[:8], code), (r["day"], "200"))
                offsets.extend(abs((timestamp(ts)-timestamp(c)).total_seconds()) for c in r["captures"])
        self.assertEqual(min(offsets), 850)
