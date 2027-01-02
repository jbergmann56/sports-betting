import unittest

from gs_later_only import attribute, later_only


class LaterOnlyTests(unittest.TestCase):
    weights = {0: {1: 1}, 1: {-1: 1}, None: {1: 1, -1: 2}}

    def game(self, start, k):
        return dict(start_utc="2024-01-01T"+start, bucket=k)

    def test_ignore_earliest_bucket(self):
        early = self.game("14:00+00:00", 0)
        late = self.game("15:00+00:00", 1)
        expected = later_only([early, late], self.weights)
        self.assertEqual(expected[1], (0, 1/3))
        del early["bucket"]
        self.assertEqual(later_only([late, early], self.weights), expected)

    def test_pool_simultaneous_starts(self):
        group = [self.game("10:00-05:00", 0), self.game("15:00+00:00", 0)]
        info, probs = later_only(group, self.weights)
        self.assertEqual(info["later"], 0)
        self.assertEqual(probs, (1/5, 4/9))

    def test_no_silent_pooling_for_later(self):
        with self.assertRaises(KeyError):
            later_only([self.game("12:00+00:00", 0), self.game("12:01+00:00", 99)], self.weights)

    def test_missing_offset(self):
        with self.assertRaises(ValueError):
            later_only([self.game("11:00", 0)], self.weights)

    def test_no_later_games(self):
        self.assertEqual(attribute(0.25, 0.125, 0.25, 0.125), (0.125, 0))

    def test_split_interaction_without_clipping(self):
        self.assertEqual(attribute(0.25, 0.5, 0.125, 0.25), (-0.1875, 0.1875))
        self.assertEqual(attribute(0.25, 0.125, 0.5, 0.25), (0.1875, -0.1875))
