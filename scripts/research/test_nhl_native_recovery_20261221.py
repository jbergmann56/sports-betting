import unittest
import csv
import hashlib
import json
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2] / "docs/research"
DATA = json.loads((ROOT/"results/2026-12-21-nhl-native-first-pairs.json").read_text())
SCHEDULE = ROOT/"reproduction/nhl-2026-12-04/dec21_native_totals_schedule.csv"


class Recovery(unittest.TestCase):
    def test_membership(self):
        self.assertEqual(DATA["schedule_sha256"], hashlib.sha256(SCHEDULE.read_bytes()).hexdigest())
        with SCHEDULE.open() as stream:
            schedule = list(csv.DictReader(stream))
        self.assertEqual(len(schedule), 5)
        self.assertEqual(len(DATA["rows"]), 35)
        for game in schedule:
            group = [r for r in DATA["rows"] if r["id"] == game["game_id"]]
            self.assertEqual(len(set((r["market"], r["model"]) for r in group)), 7)
            self.assertEqual({r["match"] for r in group}, {game["away"]+" @ "+game["home"]})
            self.assertEqual({r["scheduled_utc"] for r in group}, {game["scheduled_start_utc"]})
            totals = [r for r in group if r["market"] == "OU"]
            self.assertEqual(len(set(r["line"] for r in totals)), 1)
            self.assertEqual({r["release"] for r in totals}, {"Legacy SegmentChampion (research)",
                "NHL-OU-DAY0-V1-2026-10-25","NHL-OU-CONDITIONAL-COUNT-AUTH-V6-2026-10-22"})

    def test_preservation_and_mass(self):
        t = datetime.fromisoformat(DATA["source"]["timestamp"].replace("Z","+00:00"))
        for r in DATA["rows"]:
            self.assertLess(t,datetime.fromisoformat(r["scheduled_utc"].replace("Z","+00:00")))
            p = r["win_push_loss"]
            self.assertEqual(len(p),3)
            self.assertTrue(all(0<=x<=1 for x in p))
            self.assertAlmostEqual(sum(p),1,delta=1e-10)
            if r["market"] != "OU" or r["line"]%1:
                self.assertEqual(p[1],0)
            self.assertFalse({"outcome","odds","ev","stake","pnl"} & set(r))
