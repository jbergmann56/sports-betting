import json
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
from gambling.betsheets.nhl import puckcast

BODY = {"generatedAt":"2026-12-01T15:00:00Z","modelVersion":"v2.0",
        "games":[{"gameId":"2026020436","gameDate":"2026-12-01",
        "startTimeUtc":"2026-12-02T00:00:00Z","homeTeam":"DET","awayTeam":"CGY",
        "homeWinProb":0.55,"awayWinProb":0.45,"grade":"B"}],"count":1}

class Response:
    status=200; url=puckcast.ENDPOINT
    def __enter__(self): return self
    def __exit__(self,*args): pass
    def read(self,n): return json.dumps(BODY).encode()

class PuckCastTests(unittest.TestCase):
    def test_validate_normalizes_and_preserves_model_metadata(self):
        rows=puckcast.validate(json.dumps(BODY).encode(),captured_utc="2026-12-01T16:00:00Z")
        self.assertEqual(rows[0]["game_id"],"2026020436")
        self.assertEqual(rows[0]["model_version"],"v2.0")

    def test_validate_accepts_live_data_envelope(self):
        wrapped = {"data": BODY}
        rows = puckcast.validate(json.dumps(wrapped).encode(),
                                 captured_utc="2026-12-01T16:00:00Z")
        self.assertEqual(rows[0]["game_id"], "2026020436")

    def test_rejects_bad_probability_duplicate_and_future(self):
        for change in ({"homeWinProb":0.7},{"grade":"D"}):
            game=dict(BODY["games"][0]);game.update(change)
            with self.assertRaises(ValueError):puckcast.validate(json.dumps({**BODY,"games":[game]}).encode(),captured_utc="2026-12-01T16:00:00Z")
        with self.assertRaises(ValueError):puckcast.validate(json.dumps({**BODY,"generatedAt":"2026-12-01T17:00:00Z"}).encode(),captured_utc="2026-12-01T16:00:00Z")

    def test_capture_writes_raw_normalized_and_redacted_receipt(self):
        with TemporaryDirectory() as d:
            receipt=puckcast.capture(Path(d)/"capture",api_key="secret",opener=lambda *a,**k:Response())
            self.assertEqual(receipt["status"],"CAPTURED")
            self.assertFalse(receipt["api_key_recorded"])
            self.assertTrue((Path(d)/"capture"/"puckcast_raw.json").exists())
            self.assertNotIn("secret",(Path(d)/"capture"/"puckcast_receipt.json").read_text())

    def test_capture_requires_key(self):
        with TemporaryDirectory() as d, patch.dict("os.environ",{},clear=True):
            with self.assertRaises(ValueError):puckcast.capture(Path(d)/"capture")

    def test_capture_preserves_blocked_response_and_receipt(self):
        bad = Response()
        bad.read = lambda n: b'{"error":"forecast feed unavailable"}'
        with TemporaryDirectory() as d:
            with self.assertRaisesRegex(ValueError,"missing games array"):
                puckcast.capture(Path(d)/"capture",api_key="secret",
                                 opener=lambda *a,**k: bad)
            root=Path(d)/"capture"
            self.assertTrue((root/"puckcast_raw.json").exists())
            receipt=json.loads((root/"puckcast_receipt.json").read_text())
            self.assertEqual(receipt["status"],"BLOCKED_VALIDATION")
            self.assertNotIn("secret",(root/"puckcast_receipt.json").read_text())
