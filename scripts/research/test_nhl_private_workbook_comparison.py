import csv
import unittest
from collections import Counter, defaultdict
from pathlib import Path

DATA = Path(__file__).resolve().parents[2] / "docs/research/reproduction/nhl-2026-12-04"
FIELDS = set("pl_line pl_away_price pl_home_price ml_away ml_home total over_price under_price".split())


class PrivateWorkbookComparisonTests(unittest.TestCase):
    def test_coupon_accounting_and_candidate_multiplicity(self):
        with (DATA / "private_nhl_workbook_comparison.csv").open(newline="") as f:
            rows = list(csv.DictReader(f))
        with (DATA / "private_nhl_html_inventory.csv").open(newline="") as f:
            counts = {r["sha256"]: int(r["coupons"]) for r in csv.DictReader(f)}
        grouped = defaultdict(list)
        for r in rows:
            grouped[r["page_sha256"], int(r["coupon"])].append(r)
            if r["status"].startswith("compared_"):
                fields = [k for col in ("matching_fields","differing_fields","unusable_workbook_fields")
                          for k in r[col].split("|") if k]
                self.assertCountEqual(fields, FIELDS)
        self.assertEqual(set(grouped), {(sha,i) for sha,n in counts.items() for i in range(1,n+1)})
        for group in grouped.values():
            if group[0]["status"] == "excluded_identity_or_aggregate":
                self.assertEqual(len(group),1)
                continue
            n_by_book = Counter(r["workbook"] for r in group)
            self.assertEqual(len(n_by_book),2)
            for r in group:
                if r["status"].startswith("compared_"):
                    self.assertEqual(n_by_book[r["workbook"]] > 1, r["status"]=="compared_multiple")
