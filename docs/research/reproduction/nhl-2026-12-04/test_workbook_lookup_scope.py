"""Synthetic tests for workbook precision and market identity controls."""
import unittest
from decimal import Decimal as D
import workbook_lookup_scope as s


class TestLookup(unittest.TestCase):
    keys = [D("1"),D("1.1000000000000002"),D("1.2")]
    table = {"H2":".40","H3":".39","H4":".38"}

    def test_exact_key(self):
        self.assertEqual(s.lookup(self.keys,self.table,self.keys[1],D(".39")),(3,3))

    def test_do_not_round_input_before_search(self):
        for q in ("1.1","1.1000000000000001"):
            self.assertEqual(s.lookup(self.keys,self.table,D(q),D(".40")),(2,3))
        keys = [D("-1.2"),D("-1.1"),D("-1.0")]
        self.assertEqual(s.lookup(keys,self.table,D("-1.1000000000000001"),D(".40")),(2,3))

    def test_reject_wrong_cache_or_grid(self):
        for keys in (self.keys,sorted(self.keys,reverse=True),[D("1")]*3):
            with self.assertRaises(AssertionError):
                s.lookup(keys,self.table,D("1.1"),D(".39"))

    def test_round_bounds(self):
        self.assertEqual(s.check_round(".85",".1","1"),1)
        self.assertEqual(s.check_round(".9",".1","1"),0)
        with self.assertRaises(AssertionError):
            s.check_round(".849",".1","1")

    def test_duplicate(self):
        with self.assertRaises(AssertionError):
            s.indexed([dict(game_id="a")]*2)

    def test_market_orientation(self):
        self.assertAlmostEqual(float(s.no_vig(D(150),D(-200))),.625)
        with self.assertRaises(AssertionError):
            s.no_vig(D(-90),D(100))


class TestSelection(unittest.TestCase):
    master = dict(game_id="123",ml_direct_observation_id="a",ml_direct_selected_book="book",
                  ml_source_row="s",date="2022-11-01",away_abbr="A",home_abbr="B",
                  start_time_utc="2022-11-01T23:00:00+00:00",ml_snapshot="opening_fallback")
    obs = dict(game_id="123",model_observation_id="a",book="book",sbr_game_id="s",
               identity_match_status="exact_date_away_home",observation_eligible="1",
               outcome_used_for_selection="0",source_snapshot="historical_latest_on_final_page",
               source_page_sha256="b"*64,source_url="https://example.org",
               game_date_eastern="2022-11-01",away_abbr="A",home_abbr="B",
               start_time_utc="2022-11-01T23:00:00Z",latest_pregame_consistent="0",
               ml_away_open="-115",ml_home_open="-105",ml_away_latest="-160",ml_home_latest="135")

    def test_fallback(self):
        self.assertEqual(s.selected_pair(self.master,self.obs),(D(-115),D(-105)))

    def test_latest(self):
        m = dict(self.master,ml_snapshot="historical_latest_pregame_consistent")
        self.assertEqual(s.selected_pair(m,dict(self.obs,latest_pregame_consistent="1")),(D(-160),D(135)))

    def test_reject_mismatch(self):
        for key,value in dict(book="other",game_id="124",model_observation_id="b",home_abbr="A",
                              identity_match_status="unresolved",observation_eligible="0",
                              latest_pregame_consistent="1",outcome_used_for_selection="1",
                              source_page_sha256="",source_url="",start_time_utc="2022-11-02T00:00:00Z").items():
            with self.subTest(key=key),self.assertRaises(AssertionError):
                s.selected_pair(self.master,{**self.obs,key:value})
