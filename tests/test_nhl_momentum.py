import json
import tempfile
import unittest
from pathlib import Path

from gambling.betsheets.nhl import momentum as m

PAGE = """<html><body><h1>Today's NHL Predictions</h1><div>Dec 19, 2026</div><div>Updated Dec 18, 12:00 PM EST</div>
<div>9:00 AM PT</div><div>Boston Bruins</div><div>Away</div><div>New Jersey Devils</div><div>Home</div>
<div>Pregame win probability</div><div><span>BOS 37.8%</span><span>NJD 62.2%</span></div>
<div>Calgary Flames</div><div>Florida Panthers</div><div>Final win probability</div><div>CGY 0.0%FLA 100.0%</div>
<script>var x="Pregame win probability TOR 1% MTL 99%";</script></body></html>"""


class Momentum(unittest.TestCase):
    def test_parses_pregame_cards_only(self):
        spec = m.parse(m.page_text(PAGE), "2026-12-19")
        self.assertEqual(spec["slate_date"], "2026-12-19")
        self.assertEqual(spec["published_utc"], "2026-12-18T17:00:00Z")
        self.assertEqual(spec["source_url"], "https://www.renenunez.dev/nhl/games")
        self.assertEqual(spec["forecasts"], [{"away": "BOS", "home": "NJD", "market": "ML", "home_p": 0.622}])

    def test_refusals(self):
        with self.assertRaisesRegex(ValueError, "not 2026-12-20"):
            m.parse(m.page_text(PAGE), "2026-12-20")
        with self.assertRaisesRegex(ValueError, "non-complementary"):
            m.parse(m.page_text(PAGE.replace("62.2%", "70.2%")), "2026-12-19")
        with self.assertRaisesRegex(ValueError, "publication"):
            m.parse(m.page_text(PAGE.replace("Updated", "Posted")), "2026-12-19")

    def test_cli_writes_spec(self):
        with tempfile.TemporaryDirectory() as d:
            html, out = Path(d) / "p.html", Path(d) / "spec.json"
            html.write_text(PAGE, encoding="utf-8")
            self.assertEqual(m.main(["--html", str(html), "--date", "2026-12-19", "--output", str(out)]), 0)
            self.assertEqual(len(json.loads(out.read_text())["forecasts"]), 1)


if __name__ == "__main__":
    unittest.main()
