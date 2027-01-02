import unittest

from ml_source_mix import BOOKS, decompose, nearest


class SourceAuditTests(unittest.TestCase):
    def test_odd_candidate_count_and_invalid_winner(self):
        a, b, c = BOOKS[:3]
        pairs = {a: (-110, -110), b: (-130, 120), c: (120, -130)}
        result = nearest(pairs, a)
        self.assertEqual(result["nearest"], (a,))
        self.assertEqual(result["choice_type"], "unique")
        with self.assertRaises(ValueError):
            nearest(pairs, c)

    def test_even_median_retains_both_books_and_archived_choice(self):
        a, b = BOOKS[:2]
        result = nearest({a: (-115, 105), b: (-150, 125)}, b)
        self.assertEqual(result["nearest"], (a, b))
        self.assertEqual(result["same_probability"], (b,))
        self.assertEqual(result["choice_type"], "distinct_probabilities")
        self.assertEqual(result["priority_difference"], 1)

    def test_equal_no_vig_is_not_equal_price(self):
        a, b, c = BOOKS[:3]
        result = nearest({a: (-105, -105), b: (-110, -110), c: (-105, -105)}, c)
        self.assertEqual(result["choice_type"], "same_probability")
        self.assertEqual(result["same_probability"], (a, b, c))
        self.assertEqual(result["same_pair"], (a, c))

    def test_decimal_tie_with_repeated_probability(self):
        a, b, c, d = BOOKS[:4]
        result = nearest({a: ("-115.0", "105.0"), b: ("-115.0", "105.0"),
                          c: (-120, 110), d: (-150, 130)}, a)
        self.assertEqual(result["nearest"], (a, b, c))
        self.assertEqual(result["same_pair"], (a, b))
        self.assertEqual(result["choice_type"], "distinct_probabilities")

    def test_only_mixture_changes(self):
        row, parts = decompose({"a": [1, 1, 1], "b": [-1]}, {"a": [1], "b": [-1, -1, -1]},
                               {"a": .5, "b": .5})
        self.assertEqual((row["within"], row["mix"], row["change"]), (0, -1, -1))
        self.assertTrue(row["actual_pattern"])
        self.assertFalse(row["common_pattern"])
        self.assertEqual(sum(p["mix"] for p in parts), -1)

    def test_weighted_identity_and_missing_source(self):
        row, parts = decompose({"a": [1, 2], "b": [-1]}, {"a": [0], "b": [-2, -3]},
                               {"a": .4, "b": .6})
        self.assertAlmostEqual(row["within"] + row["mix"], row["change"])
        self.assertAlmostEqual(row["common_late"], -1.5)
        self.assertEqual(len(parts), 2)
        with self.assertRaises(AssertionError):
            decompose({"a": [1]}, {"b": [1]}, {"a": 1.})
        with self.assertRaises(AssertionError):
            decompose({"a": [1]}, {"a": [1]}, {"a": .75})
