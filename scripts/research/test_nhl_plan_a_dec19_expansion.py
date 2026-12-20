"""Replay reduced Plan A evidence without private archives or a model binary."""
import json
import math
import unittest

import numpy as np

from nhl_plan_a_dec19_expansion import BASE, OLD, D, bounds, ci, evaluate, loss, pois, result, totals_components


class Expansion(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.slate = json.loads(BASE.read_bytes())['slate']
        cls.out = json.loads(BASE.with_name(BASE.name.replace('-input', '')).read_bytes())
        cls.obs = json.loads(OLD.read_bytes())['observations'] + cls.out['added_observations']

    def test_settlement(self):
        self.assertEqual(result('OU', 5, 1, 6), 1)
        self.assertEqual(result('PL', 5, 4, -1.5), 2)
        self.assertEqual(result('PL', 2, 3, 1.5), 0)
        self.assertEqual(result('ML', 3, 2, None), 0)
        with self.assertRaises(AssertionError):
            result('ML', 2, 2, None)

    def test_probabilities(self):
        self.assertEqual(pois(6, 6.5)[1], 0)
        self.assertAlmostEqual(pois(6, 6)[1], 6**6 * math.exp(-6) / math.factorial(6))
        np.testing.assert_allclose(loss([.2, .5, .3], 1), [.38, math.log(2)])
        with self.assertRaises(AssertionError):
            loss([.1, .2, .4], 2)

    def test_alignment(self):
        finals = {r['game']: r['goals'] for r in self.slate if r['status']=='FINAL'}
        self.assertEqual(len(finals), 8)
        self.assertNotIn('SJS @ VAN', finals)
        self.assertEqual(len(self.obs), 203)
        for r in self.obs:
            if r['date']==D:
                self.assertEqual(finals[r['game']], [r['away_goals'], r['home_goals']])
        self.assertEqual(self.out['slates'][D]['status'], 'incomplete')
        self.assertNotIn('goals', self.out['slates'][D])

    def test_metrics(self):
        got = evaluate(self.obs)
        for name, table in got.items():
            for sample in ['full','prior','new']:
                x = table[sample]
                self.assertEqual(x['n'], dict(full=29,prior=21,new=8)[sample])
                expected = self.out['metrics'][name][sample]
                for metric in ['mean','delta']:
                    np.testing.assert_allclose(x[metric], expected[metric], atol=1e-12)
        v = got['OU V15 Conditional Count']
        self.assertLess(v['full']['delta'][1], 0)
        self.assertGreater(v['exclude_push']['delta'][1], 0)
        self.assertEqual(v['exclude_push']['n'], 27)
        self.assertEqual(v['lines']['7.0']['n'], 2)

    def test_isolated_endpoints(self):
        endpoints = bounds(self.out['ungraded_probabilities'], self.out['metrics'])
        for vals in endpoints['OU V15 Conditional Count'].values():
            self.assertTrue((vals<0).all())
        self.assertEqual({np.sign(x[0]) for x in endpoints['ML Week 8 Structural'].values()}, {-1,1})

    def test_cluster_weight(self):
        r = ci([[1], [1], [4]], [1, 1, 2])
        self.assertEqual(r['blocks'], 2)
        np.testing.assert_allclose(r['delta'], [2])
        np.testing.assert_allclose(r['nominal_95'], [[1],[4]])

    def test_invalid_replay(self):
        for subset in (self.obs[:-1], self.obs+[self.obs[-1]]):
            with self.assertRaises(AssertionError):
                evaluate(subset)

    def test_protected_sample(self):
        x = self.out['dependence']
        self.assertEqual((x['joined_dates'],x['joined_games'],x['eligible']), (78,581,0))
        self.assertEqual(x['development']['games'], 539)
        self.assertEqual(sorted(x['season']), ['2021','2022','2023'])
        self.assertFalse(self.out['solver']['authorized'])
        self.assertEqual(self.out['strength']['n'], 242)
        self.assertLess(self.out['v15']['max_replay_error'], 1e-10)

    def test_likelihood_identity(self):
        for name, rows in totals_components(self.obs).items():
            data = rows['all']
            self.assertEqual(data['decided'], 27)
            expected = self.out['metrics']['OU '+name]['full']['mean'][1]
            self.assertAlmostEqual(data['status_per_game']+27/29*data['side_per_decision'], expected)
            self.assertAlmostEqual(data['combined'], expected)
            for line in ('5.5', '6.5'):
                self.assertEqual(rows['by_line'][line]['status_per_game'], 0)
