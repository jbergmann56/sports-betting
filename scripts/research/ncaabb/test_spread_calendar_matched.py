"""Synthetic calendar checks and independent reconstruction of M10h."""
import unittest

import numpy as np
import pandas as pd

from scripts.research.ncaabb import spread_calendar_matched as m


class MatchedTests(unittest.TestCase):
    def test_offset(self):
        def grid(start):
            return pd.DataFrame({'monday': pd.date_range(start, periods=20, freq='7D')},
                                index=range(1, 21))
        a, b = grid('2024-11-11'), grid('2023-11-13')
        m.align(a, b, 1)
        for bad in [b.iloc[::-1], b.iloc[1:], grid('2023-11-06'), grid('2023-11-14')]:
            with self.assertRaises(ValueError):
                m.align(a, bad, 1)

    def test_leap_day_and_lost_support(self):
        z = pd.DataFrame(dict(game_date=['2024-02-28', '2024-02-29', '2024-03-14', '2024-03-15'],
                              week=[1, 1, 3, 3], reduced=[True, False, True, False],
                              v4=[.7]*4, broader=[.6, .8, .6, .8], y=[1, 0, 1, 0]))
        n, lost, s = m.game_scores(z, pd.Timestamp('2024-02-29'))
        self.assertEqual((n, lost), (1, 1))
        self.assertAlmostEqual(s.brier_total, (.16-.09)-(.64-.49))
        self.assertAlmostEqual(s.log_total, np.log(.7/.6)-np.log(.3/.2))
        with self.assertRaises(ValueError):
            m.game_scores(z.iloc[:2], pd.Timestamp('2024-02-29'))

    def test_unbalanced_weeks(self):
        z = pd.DataFrame(dict(game_date=['2024-01-08']*3+['2024-01-15']*2,
                              week=[1, 1, 1, 2, 2], reduced=[True, False, False, True, False],
                              v4=[.7]*5, broader=[.6, .8, .8, .6, .8], y=[0, 1, 0, 1, 1]))
        n, lost, s = m.game_scores(z, pd.Timestamp('2024-02-01'))
        self.assertEqual((n, lost), (0, 0))
        self.assertAlmostEqual(s.brier_total, np.average([-.13-(.15-.05)/2, .07+.05],
                                                         weights=[2/3, .5]))

    def test_saved_windows_and_summaries(self):
        root = m.prior.attr.pairs.ROOT
        w, s = [pd.read_csv(root/('2027-01-02-ncaabb-05-'+name+'.csv'),
                            float_precision='round_trip') for name in ('matched', 'summary')]
        self.assertEqual((len(w), len(s)), (640, 32))
        self.assertFalse(w.duplicated(['kind', 'base', 'term', 'position']).any())
        pd.testing.assert_frame_equal(m.summarize(w), s, atol=1e-12, rtol=0)
        np.testing.assert_allclose(w.matched, w.full+w.impact_base+w.impact_2025,
                                   atol=1e-12, rtol=0)
        for year, weekly, mass, values in m.prior.inputs():
            d = w[w.kind == 'week']
            if year != 2025:
                d = d[d.base == year]
            for i, frame in d.groupby('position'):
                mask = ~weekly.index.isin([i-1, i])
                after = np.average(values[mask], weights=mass[mask], axis=0)
                diff = pd.Series(after-np.average(values, weights=mass, axis=0), index=m.prior.NAMES)
                observed = frame.impact_2025 if year == 2025 else -frame.impact_base
                np.testing.assert_allclose(observed, frame.term.map(diff), atol=1e-12, rtol=0)
