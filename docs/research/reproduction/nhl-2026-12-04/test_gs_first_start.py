import unittest

from gs_first_start import first_only


class FirstStartTests(unittest.TestCase):
    weights = {0: {1: 1}, 1: {-1: 1}, None: {1: 1, -1: 2}}

    def game(self, start, k):
        return dict(start_utc="2024-01-01T"+start, bucket=k)

    def test_unneeded_later_bucket(self):
        early = self.game("14:00+00:00", 0)
        late = self.game("15:00+00:00", 1)
        expected = first_only([early, late], self.weights)
        self.assertEqual(expected[1], (1, 2/3))
        del late["bucket"]
        self.assertEqual(first_only([late, early], self.weights), expected)

    def test_all_sharing_earliest_used(self):
        group = [self.game("10:00-05:00", 0), self.game("15:00+00:00", 1),
                 self.game("15:01+00:00", 1)]
        info, probs = first_only(group, self.weights)
        self.assertEqual(info["later"], 1)
        self.assertEqual(probs, (1/3, 0))

    def test_simultaneous(self):
        group = [self.game("11:00-04:00", 1), self.game("15:00+00:00", 1)]
        self.assertEqual(first_only(group, self.weights)[1], (0, 0))

    def test_missing_offset(self):
        with self.assertRaises(ValueError):
            first_only([self.game("11:00", 0)], self.weights)

    def test_no_silent_pooling_for_first(self):
        with self.assertRaises(KeyError):
            first_only([self.game("12:00+00:00", 99)], self.weights)
