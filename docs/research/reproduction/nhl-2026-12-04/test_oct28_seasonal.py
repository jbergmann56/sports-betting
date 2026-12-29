import csv
import math
import unittest
from pathlib import Path

from oct28_seasonal import (DAY, MODELS, means, probabilities, reconstruct,
                            summarize, team_state, trend_terms)


def read(name):
    with (Path(__file__).parent/name).open(encoding="utf8") as f:
        return list(csv.DictReader(f))


class Seasonal(unittest.TestCase):
    def test_integer_and_half(self):
        o, u, p = probabilities(6.2, 6.0)
        self.assertAlmostEqual(p, math.exp(-6.2)*6.2**6/math.factorial(6))
        self.assertAlmostEqual(o+u+p, 1)
        high = probabilities(6.2, 6.5)
        self.assertEqual(high[0], o)
        self.assertAlmostEqual(high[1], u+p)
        self.assertEqual(high[2], 0)
        with self.assertRaises(AssertionError):
            probabilities(6.2, 6.25)

    def test_reject_unpinned_binary(self):
        with self.assertRaises(ValueError):
            reconstruct(b"other release", (0,)*12)

    def test_history_windows_and_cutoff(self):
        h = [dict(date=f"2026-10-{i:02d}", home="XYZ", away="ABC",
                  home_goals="1", away_goals=str(i)) for i in range(1,12)]
        state = team_state(h, "ABC")
        self.assertEqual(state, dict(n=11,rest=17,gf=6.5,ga=1,recent=10))
        with self.assertRaises(AssertionError):
            team_state(h+[dict(h[-1], date=DAY)], "XYZ")
        with self.assertRaises(AssertionError):
            team_state(h[:9], "ABC")

    def test_duplicate_detection_by_frozen_model(self):
        old = {"totals":[dict(model="T3_THRESHOLD_SHIFT",line=k) for k in (6,6.5)]}
        old["totals"].extend([dict(model="T1_GLOBAL_MEAN_SCALE",scale=1),
                              dict(model="T4_TEMPORAL_TREND",fit_success=True,
                                   coef=[0,0,-.1],scaling={"mu_center":[0,1],"season_trend":[.5,.5]})])
        fits = []
        for i in (3,4):
            scale = {"season_trend":[.5,.5],"early30":[.2,.4]}
            if i==4:
                scale={"mu_center":[0,1],**scale}
            fits.append(dict(model=MODELS[i],trained=[2023,2024],tested=2025,success=True,
                             mode="POST_HOC_EXPLORATORY",coefficients=[0]*(len(scale)+1),scaling=scale))
        seasonal={"fits":fits}
        out = means(6.,old,seasonal)
        self.assertAlmostEqual(out[MODELS[2]],6*math.exp(-.7))
        self.assertAlmostEqual(trend_terms(old,seasonal)[0]["year_factor"],math.exp(-.7))
        old["totals"].append(old["totals"][-1])
        with self.assertRaises(AssertionError):
            means(6.,old,seasonal)

    def test_pairing_and_original_losses(self):
        rows=read("oct28_seasonal_games.csv")
        for r in rows:
            for k in ("over","under","push","brier","log_loss","mean_goals"):
                r[k]=float(r[k]) if r[k] else None
            self.assertAlmostEqual(sum(r[k] for k in ("over","under","push")),1)
        summary=summarize(rows)
        self.assertAlmostEqual(summary[0]["brier"],.48859730435949544)
        self.assertAlmostEqual(summary[1]["brier"],.5330903019766684)
        self.assertTrue(all(r["omit_one_gain_max"]<0 for r in summary[2:]))
        with self.assertRaises(AssertionError):
            summarize(rows[:-1]+[rows[0]])

    def test_dates_and_effective_sample(self):
        sources=read("oct28_history_sources.csv")
        self.assertEqual(sum(int(s["games"]) for s in sources),198)
        self.assertTrue(all(s["last"]<DAY for s in sources))
        terms=read("oct28_trend_terms.csv")
        self.assertEqual([r["model"] for r in terms],list(MODELS[2:]))
        for r in terms:
            self.assertAlmostEqual(float(r["standardized"]),7.000382043)
            self.assertAlmostEqual(float(r["year_factor"]),
                                   math.exp(float(r["coefficient"])*float(r["standardized"])))
