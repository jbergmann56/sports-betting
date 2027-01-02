import json
from pathlib import Path
import unittest

from nhl_gs_oct25_20261220 import reconcile, NAMES, TEAMS


class EvidenceChecks(unittest.TestCase):
    def setUp(self):
        self.games = json.loads(Path("docs/research/results/2026-12-20-nhl-gs-oct25-inputs.json").read_text())["games"]
        self.controls = [dict(slate_date="2026-10-25", qualifies_for_bovada_slate="UNKNOWN",
                              away_team=NAMES[2*i], home_team=NAMES[2*i+1],
                              scheduled_time_et=f"2026-10-25 {h}:00 ET")
                         for i,h in enumerate([15,18,19,20,22])]
        self.inputs = [dict(away=a,home=b) for a,b in zip(TEAMS[::2],TEAMS[1::2])]

    def test_margins_and_timing(self):
        planned,start,margins = reconcile(self.games,self.controls,self.inputs)
        self.assertEqual(margins,[1,-3,1,-4,2])
        self.assertEqual((start-planned).total_seconds(),960)

    def reject(self):
        with self.assertRaises(ValueError):
            reconcile(self.games,self.controls,self.inputs)

    def test_missing(self):
        self.games.pop()
        self.reject()

    def test_duplicate(self):
        self.games[1] = self.games[0]
        self.reject()

    def test_live(self):
        self.games[0]["status"] = "Live"
        self.reject()

    def test_wrong_side(self):
        self.inputs[0]["away"] = "CHI"
        self.reject()

    def test_unverified_override(self):
        self.controls[0]["qualifies_for_bovada_slate"] = "YES"
        self.reject()
