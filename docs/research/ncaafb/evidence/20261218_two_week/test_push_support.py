import unittest
from push_support import counts, expected


class PushSupport(unittest.TestCase):
    def test_key_and_opposite_margin(self):
        x = counts([(3., -3.), (-7., 7.), (3., 3.), (2., -2.), (2.5, -2.)])
        self.assertEqual((x['whole'], x['key_lines'], x['key_pushes'], x['other_pushes']), (4, 3, 2, 1))

    def test_independent_tail(self):
        x = expected([dict(line=3, away_margin=-3, p_push=.1),
                      dict(line=-7, away_margin=5, p_push=.3)])
        self.assertAlmostEqual(x['independent_tail'], .37)
