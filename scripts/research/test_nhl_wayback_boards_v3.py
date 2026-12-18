import csv
import hashlib
import json
import unittest
from collections import Counter
from pathlib import Path


class ExpandedMarketBoardsTests(unittest.TestCase):
    def test_frozen_parts_and_unique_complete_markets(self):
        folder = Path(__file__).resolve().parents[2] / "docs/research/reproduction/nhl-2026-12-04"
        manifest = json.loads((folder / "wayback_pregame_boards_v3_manifest.json").read_text())
        market_sides = Counter()
        games_by_season = {}
        for part in manifest["parts"]:
            body = (folder / part["file"]).read_bytes().replace(b"\r\n", b"\n")
            self.assertEqual(hashlib.sha256(body).hexdigest(), part["sha256_lf"])
            rows = list(csv.DictReader(body.decode().splitlines()))
            self.assertEqual(len(rows), part["sides"])
            self.assertEqual(len({r["game_id"] for r in rows}), part["games"])
            for r in rows:
                self.assertGreater(int(r["seconds_before_league_start"]), 0)
                games_by_season.setdefault(r["season"], set()).add(r["game_id"])
                market_sides[r["game_id"], r["market"], r["side"]] += 1
        self.assertEqual({s: len(v) for s, v in games_by_season.items()},
                         {"2022-23": 21, "2023-24": 72, "2024-25": 60})
        games = set.union(*games_by_season.values())
        expected = {(g, m, s) for g in games for m in ("Moneyline", "Puck Line", "Total")
                    for s in ("OU" if m == "Total" else "AH")}
        self.assertEqual(market_sides, Counter(expected))
        self.assertEqual(len(games), manifest["physical_games"])
        self.assertEqual(len(market_sides), manifest["sides"])
        self.assertEqual(len(market_sides) // 2, manifest["market_pairs"])
