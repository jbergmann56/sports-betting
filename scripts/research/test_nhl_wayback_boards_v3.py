import csv
import hashlib
import json
import unittest
from collections import Counter
from datetime import datetime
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

    def test_previous_games_ended_before_2022_23_captures(self):
        folder = Path(__file__).resolve().parents[2] / "docs/research/reproduction/nhl-2026-12-04"
        with (folder / "wayback_multisport_2022_23_sides.csv").open(newline="") as source:
            captures = {r["game_id"]: r["capture_utc"] for r in csv.DictReader(source)}
        with (folder / "wayback_2022_23_previous_game_end_times.csv").open(newline="") as source:
            audit = list(csv.DictReader(source))
        expected = [(game, side) for game in captures for side in ("away", "home")]
        self.assertCountEqual([(r["game_id"], r["side"]) for r in audit], expected)
        for row in audit:
            capture = datetime.fromisoformat(row["capture_utc"])
            self.assertEqual(capture.strftime("%Y%m%d%H%M%S"), captures[row["game_id"]])
            gap = (capture - datetime.fromisoformat(row["end_minute_utc"])).total_seconds()
            self.assertEqual(int(row["seconds_since_end_minute"]), gap)
            self.assertGreaterEqual(gap, 60)
            self.assertEqual(row["timing"], "AFTER_END_MINUTE")
