import hashlib
import json
import sqlite3
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from gambling.betsheets.nhl import completed_results
from gambling.db import official_results as store

DATE = "2026-11-30"
CAPTURED = "2026-12-01T08:00:00Z"

def body(state="FINAL"):
    return json.dumps({
        "currentDate": DATE,
        "games": [{
            "id": 2026020001, "gameDate": DATE,
            "startTimeUTC": "2026-12-01T02:30:00Z",
            "gameState": state, "gameScheduleState": "OK",
            "awayTeam": {"abbrev": "MTL", "score": 3},
            "homeTeam": {"abbrev": "UTA", "score": 2},
        }],
    }).encode()

class OfficialResultsTests(unittest.TestCase):
    def make_capture(self, root):
        raw = body()
        normalized = completed_results.normalize(raw, DATE, CAPTURED)
        root.mkdir()
        (root / "official_results_raw.json").write_bytes(raw)
        normalized_path = root / "official_results.json"
        normalized_path.write_text(json.dumps(normalized, indent=2), encoding="utf-8")
        (root / "official_results_receipt.json").write_text(json.dumps({
            "status": "CAPTURED", "endpoint": normalized["source_url"],
            "response_url": normalized["source_url"], "http_status": 200,
            "date_ct": DATE, "captured_utc": CAPTURED,
            "raw_sha256": hashlib.sha256(raw).hexdigest(),
            "games": 1,
        }), encoding="utf-8")

    def test_normalize_rejects_nonfinal_and_preserves_scores(self):
        result = completed_results.normalize(body(), DATE, CAPTURED)
        self.assertEqual(result["games"][0]["away_score"], 3)
        self.assertEqual(result["games"][0]["result_status"], "AWAY_WIN")
        with self.assertRaisesRegex(ValueError, "non-final"):
            completed_results.normalize(body("LIVE"), DATE, CAPTURED)

    def test_import_is_idempotent_and_append_only(self):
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
            self.assertEqual(con.execute("SELECT COUNT(*) FROM official_result_rows").fetchone()[0], 1)
            with self.assertRaises(sqlite3.IntegrityError):
                con.execute("UPDATE official_result_rows SET home_score=9")
            con.close()

if __name__ == "__main__":
    unittest.main()
