import csv
import unittest
from pathlib import Path

DATA = Path(__file__).resolve().parents[2] / "docs/research/reproduction/nhl-2026-12-04"


class ProvenancePerformanceTests(unittest.TestCase):
    def test_season_strata_reconcile_to_frozen_scores(self):
        with (DATA / "gs_provenance_performance.csv").open(newline="") as f:
            rows = list(csv.DictReader(f))
        pooled = [r for r in rows if r["season_end"] == "all"]
        for r in pooled:
            parts = [x for x in rows if x["season_end"] != "all" and x["model"] == r["model"]
                     and x["line_provenance"] == r["line_provenance"]]
            n = int(r["dates"])
            self.assertEqual(sum(int(x["dates"]) for x in parts), n)
            for score in ("brier", "logloss"):
                self.assertAlmostEqual(sum(float(x[score])*int(x["dates"]) for x in parts)/n,
                                       float(r[score]), delta=1.1e-6)
        expected = {"Integer split": .544422, "Parity matched": .546364,
                    "V14 residual reference": .547164, "Market-sum Poisson proxy": .544280}
        for model, brier in expected.items():
            subsets = [r for r in pooled if r["model"] == model]
            self.assertEqual(sum(int(x["dates"]) for x in subsets), 728)
            self.assertAlmostEqual(sum(float(x["brier"])*int(x["dates"]) for x in subsets)/728,
                                   brier, delta=1.1e-6)
