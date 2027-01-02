import unittest
from home_offsets import measure


class HomeOffsets(unittest.TestCase):
    def setUp(self):
        self.rows = [dict(gid=i, day=i, monday="a", fallback=i == 0, Market=q,
                          Day0_short=q-.1, Day0_expanded=q+.05, y=i)
                     for i, q in enumerate((.3, .5))]
        self.fit = dict(short_offset=-.1, expanded_offset=.05)

    def test_signed_errors(self):
        r = measure(self.rows, self.fit, 5)
        self.assertAlmostEqual(r["residual"], .1)
        self.assertAlmostEqual(r["short_error"], -.2)
        self.assertAlmostEqual(r["expanded_error"], -.05)
        self.assertEqual((r["dates"], r["weeks"], r["fallbacks"]), (2, 1, 1))

    def test_contribution(self):
        r = measure(self.rows, self.fit, 5)
        self.assertAlmostEqual(r["short_gap"], .03)
        self.assertAlmostEqual(r["expanded_gap"], -.0075)
        self.assertAlmostEqual(r["expanded_contribution"], -.003)

    def test_reject_unmatched(self):
        for field in ("y", "Market", "Day0_expanded", "Day0_short"):
            with self.subTest(field=field), self.assertRaises(ValueError):
                measure([dict(self.rows[0], **{field: float("nan")})], self.fit, 5)
        with self.assertRaises(ValueError):
            measure(self.rows, dict(self.fit, short_offset=.1), 5)

    def test_reject_invalid_count(self):
        for group, count in (([], 2), (self.rows*2, 5), (self.rows, 1)):
            with self.assertRaises(ValueError):
                measure(group, self.fit, count)
