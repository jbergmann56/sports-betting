"""Guard the in-chat presentation against drift from the v4 review payload."""
import json
import shutil
import subprocess
import unittest
from pathlib import Path

from gambling.pipeline.nfl_view import render
from tests.test_nfl_phase4 import board

ROOT = Path(__file__).resolve().parents[1]


class InlineLayout(unittest.TestCase):
    def test_entry_points(self):
        for path in ("AGENTS.md", "CLAUDE.md", "docs/engineering-policy.md",
                     "docs/betsheets/shared-contract.md",
                     *(f"docs/sports/{sport}.md" for sport in ("nfl", "nhl", "nba", "ncaabb", "ncaafb"))):
            self.assertIn("all-sports-inline.md", (ROOT / path).read_text(encoding="utf8"))
        spec = ROOT / "docs/betsheets/all-sports-inline.md"
        self.assertIn("all-sports-inline.html", spec.read_text(encoding="utf8"))

    @unittest.skipUnless(shutil.which("node"), "Node.js required for widget behavior")
    def test_two_board_state(self):
        subprocess.run(["node", "tests/inline_boards.cjs"], cwd=ROOT, check=True)

    def test_review_contract(self):
        template = (ROOT / "docs/betsheets/all-sports-inline.html").read_text(encoding="utf8")
        self.assertEqual(template.count("__PAYLOAD__"), 1)
        header = template.split("<thead>")[1].split("</thead>")[0]
        self.assertEqual(header.count("<th "), 8)
        names = ("Matchup · CT", "Bet", "Model / Tier", "Model EV", "External EV",
                 "Full Kelly", "4W Bets/P&amp;L", "YTD Bets/P&amp;L")
        positions = [header.index(">" + name + "<") for name in names]
        self.assertEqual(positions, sorted(positions))
        self.assertIn("position:sticky", template)
        self.assertIn("aria-expanded", template)
        self.assertIn('Status:"status"', template)
        self.assertIn('Role:"role"', template)
        self.assertIn('["Positive EV","All rows"]', template)
        self.assertIn('"Start time":"utc"', template)
        self.assertIn("r.ev>0", template)
        payload, _ = json.JSONDecoder().raw_decode(render(board(), None).split("const data=", 1)[1])
        rows = payload["rows"]
        self.assertEqual(len(rows), 4)
        positives = [r for r in rows if (r["EV"] or 0) > 0]
        self.assertEqual(len(positives), 2)
        self.assertEqual(len({r["Contract"] for r in positives}), 1)
        for field in ("Role", "Model", "Market", "Tier", "Signal", "Movement",
                      "Bet status", "Qualification", "Scoring", "Full Kelly",
                      "Adjusted Kelly", "nfelo EV", "Prior odds", "Prior EV"):
            self.assertTrue(all(field in r for r in rows))
        self.assertTrue(all(r["Segment P&L / bet"] is None for r in rows))
