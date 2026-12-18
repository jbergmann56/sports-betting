import csv
import unittest
from collections import Counter
from pathlib import Path

DATA = Path(__file__).resolve().parents[2] / "docs/research/reproduction/nhl-2026-12-04"


class PrivateNhlPagesTests(unittest.TestCase):
    def test_distinct_sources_and_metadata(self):
        with (DATA / "private_nhl_html_inventory.csv").open(newline="") as source:
            rows = list(csv.DictReader(source))
        copies = Counter(r["sha256"] for r in rows)
        self.assertEqual(Counter(copies.values()), {3: 130, 1: 2})
        unique = {r["sha256"]: r for r in rows}
        self.assertEqual(sum(int(r["coupons"]) for r in unique.values()), 1148)
        self.assertEqual(sum(int(r["nonempty_prices"]) for r in unique.values()), 6768)
        for r in rows:
            self.assertEqual(r["saved_nhl_url"], "1")
            self.assertEqual(r["price_controls"], r["nonempty_prices"])
            self.assertFalse(any(r[k] for k in ("id_attributes", "capture_fields", "api_payload_keys")))
