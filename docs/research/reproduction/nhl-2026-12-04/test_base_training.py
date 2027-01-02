"""Counterexamples for the initial training audit. No proprietary file required."""
import unittest
import numpy as np
import pandas as pd
import base_training as bt


class TrainingTests(unittest.TestCase):
    def setUp(self):
        self.d = pd.DataFrame(dict(game_id=[1,2],season_end=[2020,2021],date=["2020-03-01","2021-01-05"]))
        self.saved = pd.DataFrame(dict(game_id=[2],season_end=[2021],base_fit_through_season=[2020],
            base_calibration_through_season=[np.nan],base_home_probability_raw=[.61],base_home_probability=[.61]))

    def test_seed_no_calibration(self):
        train,target,_ = bt.chronology(self.d,self.saved,2021)
        self.assertEqual((train.tolist(),target.tolist()),([True,False],[False,True]))
        self.saved.loc[0,"base_home_probability"] = .6
        with self.assertRaises(AssertionError):
            bt.chronology(self.d,self.saved,2021)

    def test_late_training(self):
        self.d.loc[0,"date"] = "2021-01-05"
        with self.assertRaises(AssertionError):
            bt.chronology(self.d,self.saved,2021)

    def test_bad_cutoff(self):
        self.saved.loc[0,"base_fit_through_season"] = 2021
        with self.assertRaises(AssertionError):
            bt.chronology(self.d,self.saved,2021)

    def test_scalar(self):
        dtype = bt.b.Record(None,(3,"<"),("f8",))
        def size(n):
            return bt.count(bt.b.Record(None,args=(dtype,np.float64(n).tobytes())))
        self.assertEqual(size(1200.),1200)
        with self.assertRaises(AssertionError):
            size(1200.5)
        dtype.args = ("i8",)
        with self.assertRaises(AssertionError):
            size(1200.)

    def test_constant_column(self):
        a = np.array([[1.,1.],[1.,3.]])
        z,res = bt.ridge(a,np.array([1.,3.]),np.array([[1.,2.],[3.,3.]]))
        np.testing.assert_allclose(z,[2.,2.+1/6])
        np.testing.assert_allclose(res,[-5/6,5/6])

    def test_missing_or_misaligned(self):
        for bad in ([np.nan],[.5,.5],[.52]):
            with self.assertRaises(AssertionError):
                bt.check(bad,[.5])

    def test_week_source_and_prior(self):
        d = pd.DataFrame(dict(season_end=[2025]*3,analysis_week=[7,7,np.nan],season_week=[9,9,8],
                              game_type=["R","P","R"]))
        for s,t in (("away","UTA"),("home","SEA")):
            for k,v in dict(abbr=t,prior_season_srs=.2,pregame_srs=-.1,srs_slope_7d=.1,days_since_game=np.nan,
                            back_to_back=np.nan,gf_last10=4.,ga_last10=1.).items():
                d[s+"_"+k] = v
        x = bt.features(d,{(2024,"ARI"):(2.,3.)})
        self.assertEqual(x.early.tolist(),[1,0,0])
        self.assertEqual(x.away_gf.tolist(),[2,4,4])
        self.assertEqual(x.home_gf.tolist(),[3,4,4])
        self.assertEqual(x.rest_total.tolist(),[6,6,6])
        self.assertEqual(x.prior_missing.tolist(),[1,1,1])

    def test_rank_deficient_calibration(self):
        a = pd.concat([self.saved,self.saved],ignore_index=True)
        a["home_win"] = [0,1]
        with self.assertRaises(AssertionError):
            bt.calibration(a,self.saved,2022)
