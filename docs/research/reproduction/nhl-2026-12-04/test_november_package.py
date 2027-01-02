"""Check cumulative evidence identity and prevent pooling historical and later releases."""
from collections import Counter
import json
import unittest

from count_forward import records
import november_day0 as day0


def lf(p):
    return p.read_bytes().replace(b"\r\n",b"\n")


class PackageEvidence(unittest.TestCase):
    def test_pinned_tables(self):
        folder = day0.HERE.parents[1]/"results"
        manifest = lf(folder/"2026-12-29-nhl-package-v3-november-pins.json")
        day0.verify(manifest,"924d641ba487a0ca1dab68ba3a22fcfec8618dc4aed9e3e044d074b1a3c1f03d")
        newest = json.loads(manifest)
        entries = dict(newest["files"])
        self.assertEqual(len(entries),53)
        for name,expected in newest["parents"].items():
            parent = json.loads(day0.verify(lf(folder/name),expected))
            self.assertFalse(set(entries)&set(parent["files"]))
            entries.update(parent["files"])
        self.assertEqual(len(entries),75)
        for n,info in entries.items():
            with self.subTest(name=n):
                blob = day0.verify(lf(day0.HERE/n),info["sha256"])
                self.assertEqual(len(records(blob)),info["rows"])

    def test_separate_historical_physical_game_keys(self):
        def read(name):
            return records(lf(day0.HERE/(name+".csv")))
        selected = read("selected_game_boards")
        later = read("direct_day0_games")
        dates = {(x["game_id"],x["season"]) for x in selected}
        self.assertEqual(Counter(s for g,s in dates),{"2022-23":21,"2023-24":93,"2024-25":104})
        self.assertEqual(Counter(Counter(x["game_id"] for x in selected).values()),{6:218})
        self.assertEqual(Counter(Counter(x["nhl_id"] for x in later).values()),{3:20})
        games = {x["game_id"] for x in selected}
        self.assertTrue(games.isdisjoint(x["nhl_id"] for x in later))
        overlap = read("day0_overlap_observations")
        self.assertEqual(games,{x["game_id"] for x in overlap})
        self.assertEqual(len({x["game_id"] for x in overlap if x["rollout_game"]=="1"}),204)
        self.assertTrue(all(x["issuance"]=="UNVERIFIED" and x["replay"]=="BLOCKED" for x in overlap))
        self.assertTrue(all(x["native_pair"]=="BLOCKED" for x in later))
        self.assertEqual(len({x["nhl_id"] for x in later}&{x["nhl_id"] for x in read("nov_benchmark_games")}),19)
