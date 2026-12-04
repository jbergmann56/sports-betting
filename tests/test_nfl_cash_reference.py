import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from gambling.betsheets.nfl.cash_reference import settled_rows, source_manifest, write_csv


class CashReferenceTests(unittest.TestCase):
    def test_preserves_settlement_facts_without_model_join(self):
        payload = {
            "created_at_from": "2026-11-24T06:00:00Z",
            "transaction_count": 2,
            "transactions": [
                {"id": "PLACED", "aggregate": {"sports": {"txType": "Placed"}}},
                {"id": "SETTLED", "productGroupId": "GROUP", "timestamp": "2026-11-30T04:22:52Z",
                 "aggregate": {"sports": {"txType": "Settled", "outcome": "Win", "risk": 20.0,
                   "win": 39.0, "price": "-110", "selections": [{"description": "Team", "market": {"description": "Head To Head"},
                   "event": {"id": 123, "date": "2026-11-30T01:20:00Z", "path": "Football - NFL", "description": "A @ B"}}]},
                   "wallet": {"delta": {"total": 59.0, "byType": {"LockedFunds": {"total": 59.0}}}}}},
            ],
        }
        rows = settled_rows(payload)
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["ticket_id"], "SETTLED")
        self.assertEqual(rows[0]["model_attribution_status"], "NOT_INFERRED")
        self.assertEqual(rows[0]["cash_pnl_status"], "SOURCE_SETTLEMENT_FACTS_ONLY")

    def test_manifest_and_csv_are_deterministic(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            source = root / "export.json"
            source.write_text(json.dumps({"created_at_from": "x", "transaction_count": 1}), encoding="utf-8")
            manifest = source_manifest(source)
            self.assertEqual(manifest["transaction_count"], 1)
            output = write_csv(root / "settled.csv", [{"ticket_id": "T", "outcome": "Win"}])
            self.assertEqual(output.read_text(encoding="utf-8").splitlines()[0], "ticket_id,outcome")

    def test_cli_filters_realistic_sport_path(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            source = root / "export.json"
            source.write_text(json.dumps({
                "transactions": [{"id": "T", "aggregate": {"sports": {"txType": "Settled", "selections": [{"event": {"path": "Football - NFL"}}]}}}],
            }), encoding="utf-8")
            output = root / "nfl.csv"
            result = subprocess.run([sys.executable, "-m", "gambling.betsheets.nfl.cash_reference", "--source", str(source), "--output", str(output), "--sport", "NFL"], capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn("ticket_id", output.read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
