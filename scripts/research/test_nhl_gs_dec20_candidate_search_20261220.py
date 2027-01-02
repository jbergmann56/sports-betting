import json
import importlib.util
import tempfile
import unittest
from pathlib import Path


HERE = Path(__file__).resolve().parent
SPEC = importlib.util.spec_from_file_location(
    "candidate_search", HERE / "nhl_gs_dec20_candidate_search_20261220.py"
)
MOD = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MOD)
compare, inspect = MOD.compare, MOD.inspect


class CandidateSearchTest(unittest.TestCase):
    def _write(self, doc: dict) -> tuple[tempfile.TemporaryDirectory, Path, str]:
        import hashlib

        tmp = tempfile.TemporaryDirectory()
        path = Path(tmp.name) / "candidate.json"
        raw = json.dumps(doc, sort_keys=True).encode()
        path.write_bytes(raw)
        return tmp, path, hashlib.sha256(raw).hexdigest()

    def test_historical_segments_do_not_count_as_current_quote(self):
        doc = {
            "info": {"contracts": 6, "account": {"secret": "must-not-escape"}},
            "board": [{"game_id": "bad-id", "start_utc": "2026-12-20T18:00:00Z"}],
            "all_rows": [{"market": "OU", "cash": "must-not-escape"}],
            "recent_segments": [{"market": "Grand Salami Total", "cash": "must-not-escape"}],
            "grand_salami": None,
        }
        tmp, path, digest = self._write(doc)
        self.addCleanup(tmp.cleanup)
        result = inspect(path, preserved_at_utc="2026-12-20T13:00:00Z", expected_sha256=digest)
        self.assertEqual(result["coverage"]["direct_gs_active_rows"], 0)
        self.assertEqual(result["coverage"]["historical_gs_segment_summaries_ignored"], 1)
        self.assertIn("missing_direct_grand_salami_quote", result["protocol"]["failures"])
        self.assertNotIn("must-not-escape", repr(result))

    def test_complete_current_shape_can_pass(self):
        doc = {
            "info": {"contracts": 1},
            "board": [
                {
                    "game_id": str(2026020000 + i),
                    "start_utc": "2026-12-20T18:00:00Z",
                    "event_last_modified_utc": "2026-12-20T13:00:00Z",
                }
                for i in range(9)
            ],
            "all_rows": [{"market": "Grand Salami Total"}],
            "grand_salami": {"line": 55.5},
        }
        tmp, path, digest = self._write(doc)
        self.addCleanup(tmp.cleanup)
        result = inspect(path, preserved_at_utc="2026-12-20T13:30:00Z", expected_sha256=digest)
        self.assertTrue(result["protocol"]["passed"])
        combined = compare([result])
        self.assertEqual(combined["result"]["eligible_exports"], 1)


if __name__ == "__main__":
    unittest.main()
