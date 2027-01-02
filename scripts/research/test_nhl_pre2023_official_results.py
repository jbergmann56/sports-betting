import csv
import hashlib
import json
import unittest
import zipfile
from pathlib import Path

DATA = Path(__file__).resolve().parents[2] / "docs/research/reproduction/nhl-2026-12-04"


class HistoricalResultEvidence(unittest.TestCase):
    def test_every_published_final_matches_both_pinned_official_responses(self):
        manifest = json.loads((DATA / "pre2023_official_schedule_manifest.json").read_text())
        schedules = {}
        with zipfile.ZipFile(DATA / "pre2023_official_club_schedules.zip") as archive:
            self.assertCountEqual(archive.namelist(), [r["file"] for r in manifest])
            for r in manifest:
                body = archive.read(r["file"])
                self.assertEqual(hashlib.sha256(body).hexdigest(), r["sha256"])
                schedules[r["file"]] = {str(g["id"]): g for g in json.loads(body)["games"]}
        with (DATA / "pre2023_official_result_audit.csv").open(newline="") as source:
            results = list(csv.DictReader(source))
        self.assertEqual(len(results), 1009)
        self.assertEqual(len({r["game_id"] for r in results}), 1009)
        self.assertEqual(len(schedules), 63)
        for r in results:
            for side in ("away", "home"):
                g = schedules[r[side + "_file"]][r["game_id"]]
                self.assertIn(g["gameState"], {"OFF", "FINAL"})
                self.assertEqual(g["gameDate"], r["date"])
                for team in ("away", "home"):
                    self.assertEqual(g[team + "Team"]["abbrev"], r[team])
                    self.assertEqual(g[team + "Team"]["score"], int(r[team + "_goals"]))
            self.assertEqual(r["archived_result"], "match")
