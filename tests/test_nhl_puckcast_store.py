import datetime as dt
import hashlib
import json
import sqlite3
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from gambling.betsheets.nhl import puckcast
from gambling.db import puckcast as store


class PuckCastStoreTests(unittest.TestCase):
    def make_capture(self, root: Path):
        payload = {
            "generatedAt": "2026-12-01T19:17:25.631683Z",
            "modelVersion": "v2.0",
            "games": [{
                "gameId": "2026020436", "gameDate": "2026-12-01",
                "startTimeUtc": "2026-12-02T00:00:00Z", "homeTeam": "DET",
                "awayTeam": "CGY", "homeWinProb": 0.55,
                "awayWinProb": 0.45, "grade": "B",
            }], "count": 1,
        }
        raw = json.dumps({"data": payload}).encode()
        captured = "2026-12-02T02:00:00+00:00"
        rows = puckcast.validate(raw, captured_utc=captured)
        root.mkdir()
        raw_path = root / "puckcast_raw.json"
        normalized_path = root / "puckcast_predictions.json"
        receipt_path = root / "puckcast_receipt.json"
        raw_path.write_bytes(raw)
        normalized_path.write_text(json.dumps(rows, indent=2), encoding="utf-8")
        receipt_path.write_text(json.dumps({
            "status": "CAPTURED", "endpoint": puckcast.ENDPOINT,
            "response_url": puckcast.ENDPOINT, "http_status": 200,
            "request_started_utc": "2026-12-02T01:59:00Z",
            "captured_utc": captured, "generated_at_utc": rows[0]["generated_at_utc"],
            "model_version": "v2.0", "games": 1,
            "raw_sha256": hashlib.sha256(raw).hexdigest(),
        }), encoding="utf-8")

    def test_import_is_append_only_and_idempotent(self):
        with TemporaryDirectory() as d:
            root = Path(d) / "capture"
            self.make_capture(root)
            db = Path(d) / "modeldata.sqlite"
            sqlite3.connect(db).close()
            first = store.import_capture(root, db)
            second = store.import_capture(root, db)
            self.assertEqual(first["status"], "IMPORTED")
            self.assertEqual(second["status"], "SKIPPED_DUPLICATE")
            con = sqlite3.connect(db)
            self.assertEqual(con.execute("SELECT COUNT(*) FROM external_forecast_captures").fetchone()[0], 1)
            self.assertEqual(con.execute("SELECT COUNT(*) FROM external_forecast_rows").fetchone()[0], 1)
            self.assertEqual(con.execute("SELECT COUNT(*) FROM model_scores").fetchone()[0], 0)
            with self.assertRaises(sqlite3.IntegrityError):
                con.execute("DELETE FROM external_forecast_rows")
            con.close()

    def test_rejects_unvalidated_or_tampered_capture(self):
        with TemporaryDirectory() as d:
            root = Path(d) / "capture"
            self.make_capture(root)
            receipt = json.loads((root / "puckcast_receipt.json").read_text())
            receipt["raw_sha256"] = "0" * 64
            (root / "puckcast_receipt.json").write_text(json.dumps(receipt))
            db = Path(d) / "modeldata.sqlite"
            sqlite3.connect(db).close()
            with self.assertRaisesRegex(ValueError, "checksum"):
                store.import_capture(root, db)


if __name__ == "__main__":
    unittest.main()
