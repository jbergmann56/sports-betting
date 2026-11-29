"""Offline daily pipeline integration tests; synthetic fixture only."""
import csv
import hashlib
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from gambling.betsheets import ncaafb_daily as daily

class DailyTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        base = dict(date="2026-12-04", tip="2026-12-04 19:00 CT",
                    market="Spread", selection="Test Team", line="16.5",
                    model_version="NCAAFB-KEYAWARE-COHERENT-SLOPE-MLE-SHADOW-v3-20261119",
                    tier="Research only", ev=".0175", full_kelly=".0197",
                    adjusted_kelly="", cash_pnl="", cash_pnl_per_bet="",
                    production="NO", period="Full Game", baseline_status="NO_FORECAST_MATCH")
        self.rows = [base, dict(base, ev="-.01", selection="Opponent", line="-16.5"),
                     dict(base, ev="", selection="Unpriced")]

    def write(self, path):
        with path.open("w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=list(self.rows[0]))
            w.writeheader()
            w.writerows(self.rows)

    def test_render_preserves_ledger(self):
        p = self.root / "all.csv"
        self.write(p)
        before = p.read_bytes()
        chat, export, receipt = daily.render_ledger(p)
        self.assertEqual(receipt["input_records"], 3)
        self.assertEqual(receipt["export_records"], 3)
        self.assertEqual(receipt["positive_records"], 1)
        self.assertEqual(len(chat["rows"]), 1)
        self.assertEqual(receipt["ledger_sha256"], hashlib.sha256(before).hexdigest())
        self.assertEqual(p.read_bytes(), before)
        for source, rendered in zip(self.rows, export["rows"]):
            for k, v in source.items():
                self.assertEqual(rendered[k], v)
        self.assertIsNone(export["rows"][2]["EV"])
        self.assertIsNone(chat["rows"][0]["Hist. P&L"])

    def test_reject_production(self):
        self.rows[0]["production"] = "YES"
        p = self.root / "all.csv"
        self.write(p)
        with self.assertRaisesRegex(ValueError, "authority"):
            daily.render_ledger(p)

    def test_daily_output(self):
        out = self.root / "run"
        def fake_run(archive, **options):
            self.assertEqual(archive, "pinned.zip")
            self.assertEqual(options["output"], out)
            out.mkdir()
            self.write(out / "all.csv")
            return {"production": "NO", "status": "COMPLETE_RESEARCH_ONLY"}
        with patch.object(daily, "run", side_effect=fake_run):
            result = daily.build_daily("pinned.zip", output=out)
        self.assertEqual(result["scoring"]["production"], "NO")
        for name in ("chat_display.json", "complete_export.json", "presentation_receipt.json"):
            self.assertTrue((out / name).is_file())
        self.assertEqual(json.loads((out / "presentation_receipt.json").read_text()),
                         result["presentation"])
        self.assertEqual(len(json.loads((out / "complete_export.json").read_text())["rows"]), 3)
        self.assertEqual(len(json.loads((out / "chat_display.json").read_text())["rows"]), 1)
