import unittest
from pathlib import Path

import numpy as np
import pandas as pd

from count_v6_training import build, fit, frozen, FEATURES

HERE = Path(__file__).parent


class Training(unittest.TestCase):
    def test_unpinned_release(self):
        with self.assertRaises(ValueError):
            frozen(b"unexpected")

    def test_constant_goal_target(self):
        x = pd.DataFrame({"a":[2,3,4,5,np.nan],"b":[7,8,1,4,6]})
        stats, beta, _ = fit(x, [6]*5)
        self.assertEqual(stats[0,0],3.5)
        np.testing.assert_allclose(beta,[0,0,np.log(6)],atol=1e-10)
        with self.assertRaises(AssertionError):
            fit(x,[6,6,6,6,-1])

    def test_history_boundary_and_direction(self):
        r = dict(game_id=1, date="2023-10-12", home_abbr="ABC",away_abbr="DEF",
                 game_type="R",is_postseason=0,home_goals=3,away_goals=1,total_goals=4,
                 analysis_week=7,day0_total_line=6,day0_fair_over_p=.53)
        for side, rate in (("home",3),("away",2)):
            for stat, value in (("history_through","2023-10-11"),("model_srs",rate-2),
                                ("days_since_game",rate),("back_to_back",0),("gf_last10",rate),
                                ("ga_last10",2),("gf_last5",rate+1),("ga_last5",2)):
                r[side+"_"+stat] = value
        x = build(pd.DataFrame([r]))
        self.assertEqual(tuple(x.columns), FEATURES)
        np.testing.assert_allclose(x.iloc[0].values,[4.5,1,2.5,2,1,1,1,0,1,0,6,.53])
        with self.assertRaises(AssertionError):
            build(pd.DataFrame([dict(r,away_history_through=r["date"])]))
        with self.assertRaises(AssertionError):
            build(pd.DataFrame([r,r]))

    def test_frozen_coverage(self):
        d = pd.read_csv(HERE/"count_v6_fit_membership.csv")
        self.assertTrue(d.game_id.is_unique)
        self.assertEqual(len(d),5599)
        self.assertTrue(d.v15_count_fit_replay.eq(1).all())
        self.assertEqual(d.imputed_features.value_counts().to_dict(),{0:5518,6:81})
        self.assertEqual(sum(d.day0_market_class=="model_inferred"),3826)
        self.assertEqual(sum(d.validation_role=="holdout_2025"),1398)
        self.assertTrue(((d.validation_role=="holdout_2025")==(d.season_end==2025)).all())
        c = d[d.seasonal_candidate==1]
        self.assertTrue(c.game_type.eq("R").all())
        self.assertEqual(c.groupby("season_end").size().to_dict(),{2023:1311,2024:1310})
        self.assertEqual(sum(c.day0_market_class=="model_inferred"),2307)
        excluded = d[d.season_end.isin([2023,2024]) & d.game_type.eq("R") & d.seasonal_candidate.eq(0)]
        self.assertEqual(set(excluded.game_id),{2022020485,2023020691,2023021164})

    def test_parameters_and_control(self):
        table = pd.read_csv(HERE/"count_v6_fit_errors.csv")
        self.assertEqual(tuple(table.feature),FEATURES+("intercept",))
        self.assertLess(table.coefficient_abs_error.max(),1e-9)
        self.assertTrue(table.excluding_2025_coefficient_abs_error.gt(1e-5).all())
        self.assertTrue(table.excluding_2025_mean_abs_error.iloc[:-1].gt(1e-5).all())
        for name in ("mean","median","variance","sd"):
            column = table[name+"_abs_error"]
            self.assertEqual(column.count(),12)
            self.assertLess(column.max(),1e-10)

    def test_seasonal_boundary(self):
        stats=pd.read_csv(HERE/"seasonal_fit_checks.csv")
        control=stats.check.str.startswith("control_")
        self.assertEqual((len(stats),sum(control)),(15,6))
        self.assertTrue(stats.matches.eq((abs(stats.difference)<1e-10).astype(int)).all())
        self.assertTrue(stats.matches.eq((~control).astype(int)).all())
        self.assertAlmostEqual(stats.loc[stats.check=="observed_goals","reconstructed"].item(),16492)
