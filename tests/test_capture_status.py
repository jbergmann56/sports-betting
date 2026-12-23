"""Capture status page beside each sport's sheets (owner setting 2026-12-22)."""
import json
import tempfile
import unittest
from pathlib import Path

from gambling.pipeline import capture_status


def _capture(root: Path, run_id: str, sport: str, status: str, started: str) -> Path:
    folder = root / run_id
    folder.mkdir(parents=True)
    (folder / "manifest.json").write_text(json.dumps({
        "run_id": run_id, "started_utc": started,
        "config": {"stale_fallback": True, "cache_key": 29928745},
        "sports": {sport: {"status": status, "detail": "STALE: CDN Age 99016s > 900s; 16 events"}}}))
    return folder


class CaptureStatusTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.daily = self.root / "daily"
        run = self.daily / "NFL" / "2026-W15" / "20261218T001606Z"
        run.mkdir(parents=True)
        (run / "manifest.json").write_text("{}")
        (run / "board").mkdir()
        (run / "board" / "betsheet_interactive.html").write_text("<html></html>")

    def tearDown(self):
        self.tmp.cleanup()

    def test_failed_capture_writes_page_json_and_incident(self):
        cap_root = self.root / "captures"
        _capture(cap_root, "20261217T182534Z_0a26e0", "NFL", "FAILED", "2026-12-17T18:25:34+00:00")
        capture = capture_status.newest_capture(cap_root, "NFL", "2026-12-17T18:25:00+00:00")
        self.assertEqual(capture["run_id"], "20261217T182534Z_0a26e0")
        status = capture_status.record(self.daily, "NFL", ok=False, step="capture", exit_code=2,
                                       capture=capture, mode="scheduled", now_utc="2026-12-17T18:25:40+00:00")
        self.assertEqual(status["state"], "FAILED")
        self.assertTrue(status["last_good_run"].endswith("20261218T001606Z"))
        self.assertTrue(status["last_good_sheet"].endswith("betsheet_interactive.html"))
        page = (self.daily / "NFL" / "capture_status.html").read_text()
        self.assertIn("capture FAILED, no new sheet", page)
        self.assertIn("morning_nfl.bat", page)
        self.assertIn("CDN Age 99016s", page)
        lines = (self.daily / "NFL" / "capture_incidents.jsonl").read_text().splitlines()
        self.assertEqual(len(lines), 1)

    def test_ok_capture_rewrites_page_and_keeps_incidents(self):
        capture_status.record(self.daily, "NFL", ok=False, step="capture", exit_code=2)
        status = capture_status.record(self.daily, "NFL", ok=True, step="capture", exit_code=0)
        self.assertEqual(status["state"], "OK")
        self.assertIn("latest capture OK", (self.daily / "NFL" / "capture_status.html").read_text())
        self.assertNotIn("Rerun by hand", (self.daily / "NFL" / "capture_status.html").read_text())
        self.assertEqual(len((self.daily / "NFL" / "capture_incidents.jsonl").read_text().splitlines()), 1)

    def test_newest_capture_ignores_older_runs_and_other_sports(self):
        cap_root = self.root / "captures"
        _capture(cap_root, "20261217T182231Z_97d708", "NBA", "OK", "2026-12-17T18:22:31+00:00")
        self.assertIsNone(capture_status.newest_capture(cap_root, "NFL", "2026-12-17T18:20:00+00:00"))
        _capture(cap_root, "20261216T133107Z_5cd347", "NFL", "FAILED", "2026-12-16T13:31:07+00:00")
        self.assertIsNone(capture_status.newest_capture(cap_root, "NFL", "2026-12-17T18:20:00+00:00"))

    def test_sealed_run_folders_are_not_touched(self):
        before = sorted(p.name for p in (self.daily / "NFL" / "2026-W15" / "20261218T001606Z").rglob("*"))
        capture_status.record(self.daily, "NFL", ok=False, step="capture", exit_code=2)
        after = sorted(p.name for p in (self.daily / "NFL" / "2026-W15" / "20261218T001606Z").rglob("*"))
        self.assertEqual(before, after)


if __name__ == "__main__":
    unittest.main()
