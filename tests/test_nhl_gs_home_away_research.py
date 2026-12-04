"""Synthetic offline tests for GS aggregate home-away research."""
import importlib.util
import unittest
from pathlib import Path

SOURCE = (Path(__file__).resolve().parents[1] /
          "docs/research/reproduction/nhl-gs-2026-12-03/aggregate_home_away.py")
spec = importlib.util.spec_from_file_location("nhl_gs_homeaway", SOURCE)
model = importlib.util.module_from_spec(spec)
spec.loader.exec_module(model)


class TestNHLGSAggregateHomeAway(unittest.TestCase):
    def test_integer_goal_margin_distribution(self):
        for mu in (-5, 0, 2.5):
            p = model.lattice_margin(mu, 3)
            self.assertTrue(all(0 <= v <= 1 for v in p))
            self.assertAlmostEqual(sum(p), 1)
        p = model.lattice_margin(0, 3)
        self.assertAlmostEqual(p[0], p[2])

    def test_structural_rating_effect(self):
        history = [dict(year=2021, margin=m, srs=s) for m,s in
                   ((-2,-1),(1,0),(2,1),(-1,-.5),(3,1.2),(0,0))]
        params = model.fit(history, True)
        self.assertGreater(params[1], 0)
        positive = model.probs(params, [dict(srs=1)]*3)
        negative = model.probs(params, [dict(srs=-1)]*3)
        self.assertGreater(positive[2], negative[2])

    def test_future_outcomes_do_not_retroactively_retrain(self):
        games = []
        ledger = {}
        for year in range(2021, 2026):
            for i in range(3):
                margin = 1 if i!=1 else -1
                row = dict(year=year,date=f"{year}-01-0{i+1}",
                           margin=margin,srs=(i-1)*0.5)
                games.append(row)
                ledger[(year,row["date"])] = [row]
        original = model.score(games,ledger)[2]
        changed = [dict(r,margin=-r["margin"]) if r["year"]==2025 else r
                   for r in games]
        changed_ledger = {(r["year"],r["date"]):[r] for r in changed}
        self.assertEqual(original, model.score(changed,changed_ledger)[2])


if __name__ == "__main__":
    unittest.main()
