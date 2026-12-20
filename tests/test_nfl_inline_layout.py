"""Guard the in-chat presentation against drift from the v4 review payload."""
import json
import unittest
from pathlib import Path

from gambling.pipeline.nfl_view import render
from tests.test_nfl_phase4 import board

ROOT = Path(__file__).resolve().parents[1]


class InlineLayout(unittest.TestCase):
    def test_entry_points(self):
        for path in ("AGENTS.md", "CLAUDE.md", "docs/engineering-policy.md",
                     "docs/sports/nfl.md", "docs/betsheets/shared-contract.md"):
            self.assertIn("nfl-inline-layout.md", (ROOT / path).read_text(encoding="utf8"))
        spec = ROOT / "docs/betsheets/nfl-inline-layout.md"
        self.assertIn("nfl-inline.html", spec.read_text(encoding="utf8"))

    def test_review_contract(self):
        template = (ROOT / "docs/betsheets/nfl-inline.html").read_text(encoding="utf8")
        for key in ("__WEEK__", "__BOARD__", "__QUALIFIED__", "__PAYLOAD__"):
            self.assertEqual(template.count(key), 1)
        self.assertIn('["Positive EV","All rows"]', template)
        self.assertIn('["Kickoff","EV"', template)
        self.assertIn("Number(r.EV)>0", template)
        payload, _ = json.JSONDecoder().raw_decode(render(board(), None).split("const data=", 1)[1])
        rows = payload["rows"]
        self.assertEqual(len(rows), 4)
        positives = [r for r in rows if (r["EV"] or 0) > 0]
        self.assertEqual(len(positives), 2)
        self.assertEqual(len({r["Contract"] for r in positives}), 1)
        for field in ("Role", "Model", "Market", "Tier", "Signal", "Movement",
                      "Bet status", "Qualification", "Scoring", "Full Kelly",
                      "Adjusted Kelly", "Segment P&L / bet", "nfelo EV"):
            self.assertIn(json.dumps(field), template)
            self.assertTrue(all(field in r for r in rows))
        self.assertTrue(all(r["Segment P&L / bet"] is None for r in rows))
