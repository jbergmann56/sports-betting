import unittest
from dataclasses import replace
from gambling.core.quotes import QuoteSide
from gambling.models.ncaabb.v5_shadow import adapt, RELEASE
from gambling.models.base import BLOCKED, UNSCORED, SCORED, CONDITIONAL_SCORED, LEAN, PASS

class V5ShadowTests(unittest.TestCase):
    def setUp(self):
        self.q = QuoteSide("NCAABB","e1","2026-11-28T20:00:00Z","Away","Home","Spread","Away","Away",3.0,-110,"q1","2026-11-28T18:00:00Z","OFFERED_PREGAME")
        self.p = dict(snapshot_id="s1",game_id="g1",market="Spread",market_line=3.0,
                      quote_timestamp_utc=self.q.quote_as_of_utc,start_time_utc=self.q.start_utc,
                      data_cutoff_timestamp_utc="2026-11-28T17:00:00Z",
                      scored_timestamp_utc="2026-11-28T18:01:00Z")
        self.o = dict(snapshot_id="s1",game_id="g1",market="Spread",side="Away",
                      offered_odds=-110,shadow_p=.55,shadow_research_tier="Lean",
                      shadow_ev=.05,shadow_full_kelly=.055,matched_side_segment_ids="seg")
    def score(self, q=None, p=None, o=None):
        return adapt([self.p if p is None else p],[self.o if o is None else o],
                     [self.q if q is None else q],{"e1":"g1"},"s1")[0]
    def test_integer_spread(self):
        r=self.score()
        self.assertEqual(r.status,CONDITIONAL_SCORED)
        self.assertEqual(r.p_win_given_decisive,.55)
        self.assertIsNone(r.p_push)
        self.assertEqual(r.original_tier,"Lean")
        self.assertEqual(r.action_class,LEAN)
        self.assertEqual(r.release_id,RELEASE)
        self.assertEqual(r.recorded_role,"SHADOW")
        self.assertIsNone(r.adjusted_kelly)
    def test_half_point(self):
        r=self.score(replace(self.q,line=3.5),dict(self.p,market_line=3.5))
        self.assertEqual(r.status,SCORED)
        self.assertEqual(r.p_push,0)
        self.assertEqual(r.p_win,.55)
    def test_home_orientation(self):
        r=self.score(replace(self.q,side="Home",line=-3),o=dict(self.o,side="Home"))
        self.assertEqual(r.status,CONDITIONAL_SCORED)
    def test_moneyline(self):
        r=self.score(replace(self.q,market="Moneyline",line=None),dict(self.p,market="Moneyline",market_line=None),dict(self.o,market="Moneyline",shadow_research_tier="Pass"))
        self.assertEqual(r.status,SCORED)
        self.assertEqual(r.action_class,PASS)
    def test_integer_total(self):
        r=self.score(replace(self.q,market="Total",side="Over",line=145),dict(self.p,market="Total",market_line=145),dict(self.o,market="Total",side="Over"))
        self.assertEqual(r.status,CONDITIONAL_SCORED)
    def test_price_mismatch(self):
        self.assertEqual(self.score(o=dict(self.o,offered_odds=-115)).status,BLOCKED)
    def test_line_mismatch(self):
        self.assertEqual(self.score(replace(self.q,line=4)).status,BLOCKED)
    def test_cutoff_missing(self):
        self.assertEqual(self.score(p=dict(self.p,data_cutoff_timestamp_utc="")).status,BLOCKED)
    def test_future_cutoff(self):
        self.assertEqual(self.score(p=dict(self.p,data_cutoff_timestamp_utc="2026-11-28T19:00:00Z")).status,BLOCKED)
    def test_post_tip(self):
        q=replace(self.q,quote_as_of_utc=self.q.start_utc)
        self.assertEqual(self.score(q,dict(self.p,quote_timestamp_utc=q.quote_as_of_utc)).status,BLOCKED)
    def test_unoffered(self):
        self.assertEqual(self.score(replace(self.q,quote_status="NOT_OFFERED",american_odds=None)).status,BLOCKED)
    def test_missing_output(self):
        self.assertEqual(adapt([],[],[self.q],{"e1":"g1"},"s1")[0].status,UNSCORED)
    def test_duplicate(self):
        with self.assertRaises(ValueError):
            adapt([self.p,self.p],[self.o],[self.q],{"e1":"g1"},"s1")
    def test_ambiguous_mapping(self):
        with self.assertRaises(ValueError):
            adapt([self.p],[self.o],[self.q],{"e1":"g1","e2":"g1"},"s1")
    def test_bad_probability(self):
        self.assertEqual(self.score(o=dict(self.o,shadow_p="nan")).status,UNSCORED)
    def test_mixed_snapshot(self):
        with self.assertRaises(ValueError):
            self.score(o=dict(self.o,snapshot_id="s2"))

if __name__=="__main__":
    unittest.main()
