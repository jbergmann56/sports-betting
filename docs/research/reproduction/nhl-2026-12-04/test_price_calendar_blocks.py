import unittest
from collections import Counter
import price_calendar_blocks as c


class CalendarSensitivity(unittest.TestCase):
    def test_calendar_year_boundary(self):
        a = c.labels(dict(date="2021-12-31",season_end="2022"))
        b = c.labels(dict(date="2022-01-02",season_end="2022"))
        self.assertEqual(a["season"],b["season"])
        self.assertEqual(a["week"],b["week"])
        self.assertNotEqual(a["week"],c.labels(dict(date="2022-01-03",season_end="2022"))["week"])

    def test_exactly_fifty_is_supported(self):
        out = c.remove(Counter(a=5,b=49,c=1))
        self.assertEqual(out["crossing_cases"],1)
        self.assertEqual(out["crossing_blocks"],"b")

    def test_sparse_group_does_not_cross(self):
        out = c.remove(Counter(a=49))
        self.assertEqual((out["empty_cases"],out["crossing_cases"]),(1,0))

    def test_equal_blocks_count_separately(self):
        out = c.remove(Counter(b=25,a=25))
        self.assertEqual((out["equivalent"],out["crossing_cases"],out["worst_blocks"]),(2,2,"a b"))

    def test_single_year(self):
        out = c.remove(Counter(y=100))
        self.assertEqual((out["minimum"],out["empty_cases"],out["crossing_cases"]),(0,1,1))

    def test_invalid(self):
        for counts in (Counter(),Counter(a=0,b=100)):
            with self.assertRaises(AssertionError):
                c.remove(counts)
