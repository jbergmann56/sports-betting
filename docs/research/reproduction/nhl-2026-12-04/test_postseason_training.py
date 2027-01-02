"""Independent controls for annual exclusions, probabilities and paired inference."""
import unittest
from itertools import product
import numpy as np
import pandas as pd
from scipy.stats import norm

import postseason_training as p


class TestPostseasonTraining(unittest.TestCase):
    def setUp(self):
        self.data = pd.DataFrame(dict(season_end=[2020,2020,2021,2021,2022,2022],
            date=["2020-01-02","2020-09-03","2021-01-12","2021-07-02","2021-10-12","2022-04-30"],
            game_type=["R","P"]*3))

    def test_no_playoff_or_warmup_in_regular_calibration(self):
        for regular,want in [(True,[[0,2],[4],[2]]),(False,[[0,1,2,3],[4,5],[2,3]])]:
            out = p.roster(self.data,2022,regular)
            self.assertEqual([list(self.data.index[k]) for k in out],want)

    def test_no_same_day(self):
        self.data.loc[2,"date"] = self.data.loc[4,"date"]
        with self.assertRaises(AssertionError):
            p.roster(self.data,2022,True)

    def test_probability_grid(self):
        win = np.asarray([.32,.57])
        margin = np.asarray([-.6,.55])
        total = np.asarray([5.1,6.1])
        values = p.forecasts(win,margin,total,2.5,2.3)
        def tail(grid,mu,sd,threshold):
            bins = np.maximum(norm.cdf(grid+.5,mu,sd)-norm.cdf(grid-.5,mu,sd),1e-15)
            return bins[grid>=threshold].sum()/bins.sum()
        for i,(w,m,t) in enumerate(zip(win,margin,total)):
            np.testing.assert_allclose(values[i],[w,w*tail(np.arange(1,31),m,2.5,2),
                                                   tail(np.arange(41),t,2.3,7)],atol=1e-14,rtol=0)

    def test_calendar_gaps(self):
        days = ["2025-01-05","2025-01-06","2025-01-06","2025-01-20"]
        np.testing.assert_array_equal(p.blocks(days,1),[0,1,1,3])
        np.testing.assert_array_equal(p.blocks(days,2),[0,0,0,1])

    def test_resampling_weights_and_sharing(self):
        class Grid:
            def integers(self,low,high,size):
                assert (low,high,size)==(0,2,(4,2))
                return np.array(list(product(range(2),repeat=2)))
        ds = np.array([[1.,-1.,0.],[3.,-3.,0.],[-1.,1.,0.]])
        g,lo,hi,pval = p.resample(ds,[0,0,1],Grid(),4)
        self.assertEqual(g,2)
        # Equal game weights. AA, AB, BA, BB have first means 2, 1, 1, -1.
        np.testing.assert_allclose(lo,[-.85,-1.925,0])
        np.testing.assert_allclose(hi,[1.925,.85,0])
        np.testing.assert_allclose(pval,[.6,.6,1.])

    def test_no_single_block(self):
        with self.assertRaises(AssertionError):
            p.resample(np.zeros((3,3)),[1,1,1],np.random.default_rng(0))

    def test_family_adjustment(self):
        raw = dict(enumerate([.02,.001,.02,.2,.4,.8]))
        out = p.a.holm(raw)
        np.testing.assert_allclose([out[i] for i in raw],[.1,.006,.1,.6,.8,.8])
