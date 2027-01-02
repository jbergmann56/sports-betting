import csv
from itertools import combinations
from pathlib import Path
import unittest

import ml_disjoint as md


class DisjointTests(unittest.TestCase):
    def test_exhaustive_small_graphs(self):
        edges = list(combinations("ABCDE", 2))
        for n in range(1, 5):
            for graph in combinations(edges, n):
                games = dict(enumerate(graph))
                possible = [s for m in range(1, n+1) for s in combinations(games, m)
                            if len({t for k in s for t in games[k]}) == 2*m]
                self.assertEqual(md.largest(games),
                                 [s for s in possible if len(s) == len(possible[-1])])

    def test_distinct_rematches(self):
        self.assertEqual(md.largest({2: "AB", 1: "BA", 3: "CD"}), [(1, 3), (2, 3)])

    def test_invalid_schedule(self):
        for bad in ({}, {1: "AA"}):
            with self.assertRaises(ValueError):
                md.largest(bad)

    def test_panel(self):
        with Path(__file__).with_name("side_audit.csv").open(encoding="utf8") as f:
            rows = list(csv.DictReader(f))
        for r in rows:
            for metric in ("away_brier", "away_log"):
                r[metric] = float(r[metric])
        with self.assertRaises(ValueError):
            md.compute(rows[1:])
        details, summary, exposure = md.compute(rows)
        self.assertEqual(len(summary), 6)
        self.assertEqual(len(exposure), 22)
        self.assertEqual(sum(v["appearances"] for v in exposure)*6,
                         sum(d["games"] for d in details))
        for d in details:
            kept = [r for r in rows if r["game_id"] in d["ids"].split("|")]
            teams = {r[k] for r in kept for k in ("away", "home")}
            self.assertEqual(len(teams), 2*d["games"])
            def loss(model):
                return sum(r[d["metric"]] for r in kept if r["model"] == model)/d["games"]
            self.assertAlmostEqual(loss(d["model"])-loss(md.sa.hb.DAY), d["gap"], 14)
