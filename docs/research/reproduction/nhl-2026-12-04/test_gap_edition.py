from collections import Counter
from unittest import TestCase

import gap_edition as audit


class MarketGaps(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows = audit.saved("gap_edition_fields.csv",
            "a45fa4a9122634d4e2f923b816ee40b80a79f7b5871f0d1eab5c1f319a12c3ac")
        cls.by_key = {(r["game_id"],r["field"]):r for r in cls.rows}

    def test_inventory(self):
        self.assertEqual(len(self.rows),1086)
        self.assertEqual(len(self.by_key),1086)
        self.assertEqual(len({r["game_id"] for r in self.rows}),1009)
        self.assertTrue(all(r["original"]=="MISSING" for r in self.rows))
        rest = [r for r in self.rows if r["prior_339"]=="0" and r["field"] in ("over_price","under_price")]
        self.assertEqual(Counter(r["field"] for r in rest),{"over_price":666,"under_price":16})
        self.assertEqual(len({r["game_id"] for r in rest}),667)
        self.assertEqual(Counter(r["review"] for r in rest),{"no_separate_over":663,"score_conflict":4,
            "no_team_identity":2,"archive_only":6,"same_line_separate_source":5,"mixed_sources":1,
            "different_line":1})

    def test_later_values(self):
        later = [r for r in self.rows if r["v3_and_v13_raw_value"]]
        self.assertEqual(Counter(r["market"] for r in later),{"ML":14,"PL":24,"OU":19})
        self.assertEqual(len({r["game_id"] for r in later}),16)
        self.assertEqual({r["link"] for r in later},{"alias"})
        self.assertTrue(all(r["v3_source_id"]=="SBR-"+str(10869+int(r["raw_index"])) for r in later))
        self.assertTrue(all(r["field"]!="over_price" for r in later))
        controls = {(r["game_id"],r["market"]) for r in later if r["day0_control_market"]=="1"}
        self.assertEqual(Counter(m for _,m in controls),{"ML":6,"PL":7,"OU":1})

    def test_incompatible_lines(self):
        r = self.by_key["2020030412","under_price"]
        self.assertEqual((r["original_total"],r["raw_total"],r["review"]),("5.5","5","different_line"))
        self.assertEqual((r["day0_control_market"],r["v15_count_game"]),("0","0"))
        raw = dict(close_over_under_odds=100,close_over_under=5)
        g = dict(total_line="5.5",over_price="")
        self.assertEqual(audit.status("under_price",g,raw,"alias","100"),"different_line")
        raw["close_over_under"]=5.5
        self.assertEqual(audit.status("under_price",g,raw,"alias","100"),"same_line_separate_source")
        with self.assertRaises(AssertionError):
            audit.status("under_price",g,raw,"alias","110")

    def test_mixed_quote(self):
        r, = [r for r in self.rows if r["separate_timed_game"]=="1"]
        self.assertEqual((r["game_id"],r["review"],r["v3_and_v13_raw_value"]),
                         ("2021020191","mixed_sources","-110.0"))
        self.assertEqual((r["day0_control_market"],r["v15_count_game"]),("1","1"))
        self.assertEqual(r["v13_total_class"],"observed")

    def test_hybrid(self):
        ids = {r["game_id"] for r in self.rows if r["v13_total_class"]=="hybrid"}
        self.assertEqual(len(ids),1002)
        self.assertEqual(sum(self.by_key[i,"over_price"]["v15_count_game"]=="1" for i in ids),53)
        self.assertTrue(all(self.by_key[i,"over_price"]["day0_control_market"]=="0" for i in ids))

    def test_unusable(self):
        self.assertEqual(Counter(r["review"] for r in self.rows if not r["v3_and_v13_raw_value"]),
                         {"invalid_pair":3,"no_team_identity":8,"score_conflict":16,"no_separate_over":1002})
        self.assertEqual(audit.status("pl_away",{},{"home_close_spread_odds":17},"original_name",""),
                         "invalid_pair")
        with self.assertRaises(AssertionError):
            audit.status("over_price",{},{"close_over_under_odds":-110},"original_name","-110")
