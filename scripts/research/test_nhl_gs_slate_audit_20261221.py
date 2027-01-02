import unittest
from pathlib import Path
import json
import hashlib

ROOT = Path(__file__).resolve().parents[2]/"docs/research"
DATA = json.loads((ROOT/"results/2026-12-21-nhl-gs-slate-audit.json").read_text())


class SlateAudit(unittest.TestCase):
    def test_coverage(self):
        self.assertEqual(len(set(DATA["ids"])),5)
        self.assertEqual(DATA["direct_total_sides"]+DATA["constituent_total_sides"],12)
        self.assertEqual(DATA["original_quote_times"],0)
        self.assertIn("five_minute_prepuck_window",DATA["unverified"])
        self.assertIs(DATA["eligibility"],False)
        self.assertEqual(DATA["primary_admissions"],0)

    def test_receipts(self):
        index = json.loads((ROOT/"nhl-grand-salami-source-index.json").read_text())
        pins = index["gs_20261221_manual_recovery"]["sha256"]
        self.assertEqual(len(pins),3)
        for name,digest in pins.items():
            self.assertEqual(hashlib.sha256((ROOT.parents[1]/name).read_bytes()).hexdigest(), digest)
