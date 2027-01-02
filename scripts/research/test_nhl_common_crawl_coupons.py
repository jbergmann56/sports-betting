import csv
import json
import unittest
from datetime import datetime, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

DATA = Path(__file__).resolve().parents[2] / "docs/research/reproduction/nhl-2026-12-04"


def rows(name):
    with (DATA / name).open(newline="") as source:
        return list(csv.DictReader(source))


class CommonCrawlCouponTests(unittest.TestCase):
    def test_capture_identity_and_nominal_timing(self):
        blocks = json.loads((DATA / "cc_nhl_cluster_blocks.json").read_text())
        self.assertEqual(len(blocks), 30)
        self.assertEqual(sum(r["total_domain_rows"] for r in blocks), 58204)
        manifest = rows("cc_nhl_warc_manifest.csv")
        self.assertEqual(len(manifest), 164)
        captures = {(r["timestamp"], r["url"], r["warc_sha256"]) for r in manifest}
        coupons = rows("cc_nhl_rendered_coupon_timing.csv")
        future = []
        for c in coupons:
            self.assertIn((c["capture"], c["url"], c["warc_sha256"]), captures)
            day = datetime.strptime(c["event_link"][-12:], "%Y%m%d%H%M").replace(tzinfo=ZoneInfo("America/New_York"))
            ts = datetime.strptime(c["capture"], "%Y%m%d%H%M%S").replace(tzinfo=timezone.utc)
            self.assertEqual(int((day-ts).total_seconds()), int(c["seconds_to_nominal_start"]))
            if day > ts:
                future.append(c["event_link"])
        self.assertEqual((len(coupons), len(future), len(set(future))), (603, 400, 272))
