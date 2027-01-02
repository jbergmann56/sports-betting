"""Independent join, source identity and training-cohort checks for NHL Day-0."""
from collections import Counter
from types import SimpleNamespace
import unittest

import day0_overlap as model


def read(name):
    return model.records((model.HERE/(name+".csv")).read_bytes())


class TestDay0Overlap(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows = read("day0_overlap_observations")
        cls.selected = [r for r in cls.rows if r["edition"]=="selected"]

    def test_identity_and_exposure(self):
        def key(r):
            return tuple(r[f] for f in ("game_id","market","event_id","market_id","price_id","other_price_id",
                                        "capture_utc","response_sha256","edition","date","role"))
        self.assertEqual(len(set(map(key,self.rows))),792)
        self.assertEqual(set(map(key,self.rows)),set(map(key,read("edition_market_pairs"))))
        by_game = Counter(r["game_id"] for r in self.selected if r["rollout_and_fold_market"]=="1")
        self.assertEqual(Counter(by_game.values()),{1:180,2:22,3:2})
        self.assertEqual(set(by_game),{r["game_id"] for r in self.selected if r["rollout_game"]=="1"})
        uncovered = {(r["game_id"],r["kind"]) for r in self.selected if r["game_id"] not in by_game}
        self.assertEqual(Counter(k for _,k in uncovered),{"R":1,"P":13})
        self.assertIn(("2023020691","R"),uncovered)
        self.assertTrue(all(r["verified_same_receipt"]=="0" and r["issuance"]=="UNVERIFIED"
                            and r["replay"]=="BLOCKED" for r in self.rows))

    def test_summary(self):
        summary = read("day0_overlap_summary")
        self.assertEqual(len(summary),15)
        self.assertEqual(sum(int(r["observations"]) for r in summary),792)
        for s in summary:
            cohort = [r for r in self.rows if r["season"]==s["season"] and r["market"]==s["market"]
                      and (r["edition"]=="selected")== (s["edition"]=="selected")]
            self.assertEqual(len(cohort),int(s["observations"]))
            self.assertEqual(len({r["game_id"] for r in cohort}),int(s["games"]))
            for term in model.STATES:
                self.assertEqual(sum(q["terms"]==term for q in cohort),int(s[term]))
        prices = [r for r in self.rows if r["terms"]=="BOTH_PRICES_EQUAL"]
        self.assertEqual(Counter(r["control_source"] for r in prices),
                         {"Workbook":34,"SportsbookReview dated multi-book page":10})
        self.assertEqual(len({r["game_id"] for r in prices if r["market"]=="OU"}),20)

    def test_line_precedence_and_direction(self):
        h = SimpleNamespace(game_type="R",season_end=2024,pl_away=1.5,total_line=6)
        q = dict(market="PL",side="H",other="A",home="BUF",away="CHI",date="2024-01-18",
                 handicap="-1.5",other_handicap="1.5",american="EVEN",other_american="-120")
        shared = ("2024",q["date"],"CHI","BUF")
        a,b = shared+("100.0",),shared+("-120",)
        pair = dict(home=a,away=b)
        self.assertEqual(model.state(q,h,None),"NO_CONTROL")
        self.assertEqual(model.state(q,h,pair),"BOTH_PRICES_EQUAL")
        self.assertEqual(model.state(dict(q,american="+102"),h,pair),"ONE_PRICE_EQUAL")
        self.assertEqual(model.state(q,h,dict(home=b,away=a)),"BOTH_PRICES_DIFFER")
        self.assertEqual(model.state(dict(q,other_handicap="-1.5"),h,pair),"LINE_DIFFERS")
        ou = dict(q,side="O",other="U",market="OU",handicap="6",other_handicap="6.5")
        self.assertEqual(model.state(ou,h,dict(over=a,under=b)),"LINE_DIFFERS")
        with self.assertRaises(AssertionError):
            model.state(dict(q,side="A",other="H"),h,pair)

    def test_cohort_and_context(self):
        members = {r["game_id"] for r in read("count_v6_fit_membership") if r["seasonal_candidate"]=="1"}
        self.assertEqual(len(members),2621)
        self.assertEqual(len(members.intersection(r["game_id"] for r in self.selected)),105)
        for r in self.rows:
            self.assertEqual(r["game_id"] in members,r["seasonal_candidate"]=="1")
        checks = read("day0_overlap_context")
        self.assertEqual({r["source"] for r in checks if r["both_match"]=="1"},
                         {"b2b_difference_then_fill","recent_net_5","signed_home_strength"})
        for r in checks:
            error = max(abs(float(r[f])-float(r["stored_"+f])) for f in ("mean","sd"))
            self.assertEqual(error<1e-10,r["both_match"]=="1")
        self.assertGreater(error,0.3)

    def test_duplicates_and_unsupported_sides(self):
        r = dict(game_id="1",market="ML",side="home",year="2025",date="2024-10-01",away="AAA",
                 home="BBB",odds="110",book_source="workbook",segment="group")
        with self.assertRaises(AssertionError):
            model.side_keys([r,r])
        with self.assertRaises(AssertionError):
            model.side_keys([dict(r,side="over")])
