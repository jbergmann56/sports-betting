"""Checks for historical training cutoffs and date-level exclusions."""
import unittest
from gs_prior_rate import benchmark, slate


def game(key, day, margin):
    return dict(game_id=key, date=day, season_end=day[:4], home_goals=4+margin, away_goals=4,
                status="TRAIN", role="development")


class PriorRate(unittest.TestCase):
    def setUp(self):
        self.rows = [game(1, "2022-01-01", 1), game(2, "2022-01-01", 2), game(3, "2023-01-01", -1)]

    def fit(self):
        return benchmark(self.rows, 2024, "2023-01-01")[0]

    def test_one_vote_per_date(self):
        self.assertEqual(self.fit()["rate"], 0.5)

    def test_tied_total(self):
        self.assertEqual(slate([self.rows[0], self.rows[2]])[0], "TIE")

    def test_skip_entire_partial_date(self):
        self.rows.extend([game(4, "2022-02-02", 2), dict(game(5, "2022-02-02", 1),
                                                       game_id="missing", status="BLOCKED_MISSING_ML")])
        self.assertEqual(self.fit()["training_dates"], 2)

    def test_reject_future(self):
        self.rows.append(game(4, "2024-01-01", 1))
        with self.assertRaises(ValueError):
            self.fit()

    def test_cutoff_role_duplicates(self):
        for changed in (dict(date="2023-01-02"), dict(role="holdout_2025"), dict(game_id=1)):
            with self.subTest(changed=changed), self.assertRaises(ValueError):
                benchmark(self.rows+[dict(self.rows[-1], game_id=5) | changed], 2024, "2023-01-01")
