"""M10g calendar and retained-weight checks."""
import unittest

import numpy as np

from scripts.research.ncaabb import spread_calendar_two_week_omissions as analysis


class OmissionTests(unittest.TestCase):
    def test_all_calendar_positions(self):
        mass = np.arange(21, dtype=float)
        mass[[0, 4, 5, 20]] = 0
        x = np.column_stack((mass**2, 3-mass))
        full, after, share = analysis.omit(mass, x)
        self.assertEqual(after.shape, (20, 2))
        for i in range(20):
            keep = np.delete(np.arange(21), [i, i+1])
            np.testing.assert_allclose(after[i], np.average(x[keep], weights=mass[keep], axis=0))
            self.assertAlmostEqual(share[i], mass[i:i+2].sum()/mass.sum())
        np.testing.assert_allclose(after[4], full)

    def test_zero_retained_mass(self):
        mass = np.zeros(21)
        mass[8:10] = 1
        with self.assertRaisesRegex(ValueError, 'retained'):
            analysis.omit(mass, np.ones((21, 2)))

    def test_bad_inputs(self):
        x = np.ones((21, 2))
        for m in (np.ones(20), -np.ones(21), np.full(21, np.inf)):
            with self.assertRaises(ValueError):
                analysis.omit(m, x)
        x[5, 0] = np.nan
        with self.assertRaises(ValueError):
            analysis.omit(np.ones(21), x)

    def test_points_and_paired_shifts(self):
        windows, summary = analysis.analyze()
        self.assertEqual(len(windows), 60)
        self.assertEqual(len(summary), 5*len(analysis.NAMES))
        full = {}
        for year, w, mass, x in analysis.inputs():
            full[year] = np.average(x, weights=mass, axis=0)
            for row in windows[windows.year == year].itertuples():
                keep = np.delete(np.arange(21), [row.position-1, row.position])
                expected = np.average(x[keep], weights=mass[keep], axis=0)
                np.testing.assert_allclose([getattr(row, t) for t in analysis.NAMES],
                                           expected, atol=1e-12, rtol=0)
                self.assertEqual(row.removed, (w.n_t+w.n_a).drop(keep).sum())
        for row in summary.itertuples():
            j = analysis.NAMES.index(row.term)
            points = {year: a[j] for year, a in full.items()}

            def contrast(p):
                return p[row.year] - p.get(row.base, 0)

            v = [(contrast({**points, r.year: getattr(r, row.term)}), r.monday)
                 for r in windows.itertuples() if r.year in (row.year, row.base) and r.removed]
            peak, date = max(v, key=lambda p: abs(p[0]-contrast(points)))
            self.assertAlmostEqual(row.full, contrast(points), places=12)
            self.assertEqual(row.active, len(v))
            self.assertEqual(row.same, sum(value*row.full > 0 for value, _ in v))
            self.assertAlmostEqual(row.minimum, min(v)[0], places=12)
            self.assertAlmostEqual(row.maximum, max(v)[0], places=12)
            self.assertEqual(row.peak, date)
            self.assertAlmostEqual(row.after, peak, places=12)

    def test_against_single_week_contributions(self):
        old = analysis.attr.prior.read(
            '2027-01-01-ncaabb-04-weeks',
            '96a10abe05119adf50fb84bdaaca8825304c54406be2b4f3b0ea2414431e766d')
        windows, summary = analysis.analyze()
        points = summary[summary.base == 'season'].set_index(['year', 'term']).full
        checked = 0
        for (base, score, term, year), g in old.groupby(['base', 'score', 'term', 'year']):
            name = score+'_'+('difference' if term.startswith('linear_minus_') else term)
            if name == 'log_remainder':
                name = 'log_remaining'
            signed = g.set_index('week').sort_index()
            sign = 1 if year == 2025 else -1
            for row in windows[windows.year == year].itertuples():
                part = signed.loc[row.monday:row.end]
                expected = (points[year, name]+sign*part.removal.sum())/(1-part.weight.sum())
                self.assertAlmostEqual(expected, getattr(row, name), places=12)
                checked += 1
        self.assertEqual(checked, 2*2*14*20)
