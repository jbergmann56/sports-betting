import unittest
from collections import Counter
import v13_selections as v


class SelectionAudit(unittest.TestCase):
    def setUp(self):
        self.rows = v.saved("v13_selection_membership.csv",
            "bb7e01679d447c6beab76e19077da435d92191fb917f2434a8b35ef394014c98")
        self.development = [x for x in self.rows if x["season"] in ("2022", "2023")]

    def test_membership(self):
        a = self.development
        self.assertEqual(len({r["game_id"] for r in self.rows}), 296)
        self.assertEqual(Counter(r["side"] for r in a), {"Over":159, "Under":133})
        self.assertEqual(Counter(r["snapshot"] for r in a), {"capture_time_unknown":292})
        self.assertEqual((len({r["date"] for r in a}), len({r["week"] for r in a})), (149, 40))
        self.assertEqual(sum(int(r["push"]) for r in a), 12)
        self.assertEqual(sum(int(r["later_control"]) for r in a), 271)

    def test_duplicate(self):
        a = [r for r in self.development if r["other_mapped_rows"]]
        self.assertEqual(len(a), 56)
        different = [r for r in a if tuple(map(float, r["other_mapped_rows"].split("/")[1:]))
                     != tuple(float(r[k]) for k in ("line", "over", "under"))]
        self.assertEqual([(r["game_id"], r["source_row"], r["under"], r["other_mapped_rows"])
                          for r in different], [("2022020123","2173","105.0","2179/6.5/-115/-105")])

    def test_denominators(self):
        g = dict(season_end="2022", v13_rule_tier="Lean", day0_total_line="6",
                 day0_market_weight=".8", day0_market_class="hybrid")
        games = [dict(g, game_id="a", v13_selection="Under", total_goals="6"),
                 dict(g, game_id="b", v13_selection="", total_goals="5")]
        r = dict(season="2022", role="Discovery", tier="Lean", nonpush_games="1",
                 effective_nonpush=".8", bets="1", effective_bets=".8", observed_bets="0")
        self.assertEqual(v.reconcile(games, r)["final_nonpush"], 0)
        with self.assertRaises(AssertionError):
            v.reconcile(games, dict(r, effective_bets="1"))

    def test_timing(self):
        timing = v.saved("v13_selection_timing.csv",
            "0802d49ecae28dd3f80f41fb28a66acdb71d810471b8064cf50281088dee2890")
        self.assertEqual(len({r["capture_utc"] for r in timing}), 2)
        self.assertEqual({r["issuance"] for r in timing}, {"UNVERIFIED"})
        self.assertEqual([r["game_id"] for r in timing if r["same_line_and_prices"] == "1"],
                         ["2021020853"])
        self.assertEqual([r["game_id"] for r in timing if r["unresolved_at_capture"]],
                         ["2021020853", "2021020855"])

    def test_report_boundary_and_cross_capture(self):
        g = dict(game_id="x", start_time_utc="2022-01-02T17:00:00Z", away_abbr="A", home_abbr="B",
                 away_history_through="2022-01-01", home_history_through="2022-01-01",
                 total_line="6", over_price="-105", under_price="-115")
        r = dict(game_id="x", market="Total", market_id="1", outcome_id="o", price_id="p",
                 capture_utc="20220102160059", original_url="url", response_sha256="digest",
                 book_event_id="b", handicap="6", seconds_before_league_start="3541")
        pair = {"O":dict(r, side="O", american="-105"), "U":dict(r, side="U", american="-115")}
        prior = [dict(g, game_id="z", date="2022-01-01", start_time_utc="2022-01-01T23:00:00Z")]
        report = {"z":dict(end_minute_utc="2022-01-02T16:00:00+00:00")}
        self.assertEqual(v.compare(g, pair, prior, report)["both_previous_ended"], 0)
        pair["U"]["capture_utc"] = "20220102160100"
        with self.assertRaises(AssertionError):
            v.compare(g, pair, prior, report)
