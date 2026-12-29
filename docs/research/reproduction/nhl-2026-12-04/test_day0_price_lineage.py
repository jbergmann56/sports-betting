import unittest

from day0_price_lineage import (
    CONTROL, REPO, checked, controls, lineage, router, source_relation, verify_pair,
)


class PriceLineageTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rt = router()
        cls.pairs = controls(checked((REPO / "tests/golden/fixtures/NHL_DAY0_20261112/inputs/"
                                     "OBSERVED_PRICE_ALL_CONTROLS.csv").read_bytes(), CONTROL))

    def test_fixture_pairs_and_field_restrictions(self):
        self.assertEqual(len(self.pairs), 10235)
        self.assertEqual(len({gid for gid, _ in self.pairs}), 6111)
        self.assertFalse(any({"profit", "outcome", "push"} & set(r)
                             for pair in self.pairs.values() for r in pair.values()))

    def test_missing_or_duplicate_sides(self):
        data = b"game_id,market,side\n1,ML,away\n"
        for bad in (data, data + b"1,ML,away\n"):
            with self.assertRaises(ValueError):
                controls(bad)

    def test_distinguish_price_and_source_changes(self):
        g = dict(ml_away="100", ml_home="-120", ml_source="Workbook")
        for change, expected in ((dict(ml_home=""), "incomplete_before"),
                                 (dict(ml_home="", ml_away=""), "absent_before"),
                                 (dict(ml_home="-125"), "values_changed"),
                                 (dict(ml_source="Archive"), "same_values_new_source"),
                                 (dict(ml_home="-120.0"), "same_values_and_source")):
            self.assertEqual(lineage({**g, **change}, g, "ML"), expected)

    def test_cross_source_is_distinct_from_split_workbook(self):
        g = dict(ml_source="Workbook", pl_source="Workbook", ml_source_row="3", pl_source_row="4")
        self.assertEqual(source_relation(g), "different_rows")
        self.assertEqual(source_relation(dict(g, ml_source="Archive")), "different_sources")
        self.assertEqual(source_relation(dict(g, ml_source_row="4")), "same_row")

    def test_router_threshold_and_observed_transition(self):
        rt = self.rt
        self.assertEqual(rt["pl_segment"](-1.5, .65), "favorite_-1.5_strong")
        for p, expected in ((rt["no_vig"](180, -220), "favorite_-1.5_strong"),
                            (tuple(float(r["p_market"]) for r in self.pairs["2024020056", "ML"].values()),
                             "favorite_-1.5_other")):
            self.assertEqual(rt["pl_segment"](-1.5, max(p)), expected)

    def test_raw_and_inferred_totals_cannot_be_swapped(self):
        pair = self.pairs["2024020057", "OU"]
        g = dict(away_abbr="BUF", home_abbr="PIT", date="2024-10-16", season_end="2025",
                 analysis_week=pair["over"]["week"], total_source="Workbook", total_line="9.5",
                 over_price="125", under_price="-165")
        verify_pair(self.rt, g, "OU", pair)
        for field in (dict(total_line="6"), dict(over_price="120"), dict(home_abbr="BUF")):
            with self.assertRaises(AssertionError):
                verify_pair(self.rt, dict(g, **field), "OU", pair)
