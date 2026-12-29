"""MomentumNHL automated pregame capture (owner decision 2026-12-28)."""
import io
import json
import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path

from gambling.betsheets.nhl import momentum

FIX = Path(__file__).parent / "fixtures" / "nhl_momentum_server_20261228" / "games_server_html_stripped.html"


class _Resp(io.BytesIO):
    def __init__(self, raw, status=200):
        super().__init__(raw)
        self.status, self.url = status, momentum.SOURCE_URL

    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False


class Fetch(unittest.TestCase):
    def test_raw_bytes_and_receipt_are_kept(self):
        raw = FIX.read_bytes()
        seen = {}

        def opener(req, timeout=None):
            seen.update(url=req.full_url, ua=req.get_header("User-agent"))
            return _Resp(raw)
        with tempfile.TemporaryDirectory() as d:
            out = Path(d) / "momentum"
            r = momentum.fetch(out, opener=opener, clock=lambda: datetime(2026, 12, 28, 22, 30, tzinfo=timezone.utc))
            self.assertEqual((out / "games.html").read_bytes(), raw)
            self.assertEqual(json.loads((out / "capture.json").read_text())["sha256"], r["sha256"])
            self.assertEqual((seen["url"], r["http_status"], r["retrieved_utc"]),
                             (momentum.SOURCE_URL, 200, "2026-12-28T22:30:00+00:00"))
            self.assertIn("Sports-Betting", seen["ua"])
            spec = Path(d) / "spec.json"
            momentum.main(["--html", str(out / "games.html"), "--date", "2026-12-28", "--output", str(spec)])
            s = json.loads(spec.read_text())
            self.assertEqual((len(s["forecasts"]), s["published_utc"]), (7, "2026-12-28T17:00:00Z"))
            self.assertEqual(s["forecasts"][-1], {"away": "LAK", "home": "VAN", "market": "ML", "home_p": 0.325})

    def test_http_error_keeps_the_receipt_and_raises(self):
        with tempfile.TemporaryDirectory() as d:
            out = Path(d) / "m"
            with self.assertRaises(ValueError):
                momentum.fetch(out, opener=lambda req, timeout=None: _Resp(b"blocked", status=403))
            self.assertEqual(json.loads((out / "capture.json").read_text())["http_status"], 403)

    def test_wrong_slate_date_is_refused(self):
        with tempfile.TemporaryDirectory() as d, self.assertRaises(ValueError):
            momentum.main(["--html", str(FIX), "--date", "2026-12-29", "--output", str(Path(d) / "s.json")])


if __name__ == "__main__":
    unittest.main()
