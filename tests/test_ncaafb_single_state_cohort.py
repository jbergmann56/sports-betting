import unittest
from scripts.research.ncaafb_single_state_cohort import quote_and_grade
def forecast(**kw):return dict(dict(side='Away',prob='.55',ev=str(.55*(100/110)-.45),**{'Away Line':'3.5','Team line':'3.5'}),**kw)
def source(**kw):return dict(dict(**{'Away Line Odds':'-110','Home Line Odds':'-110'}),**kw)
class CohortTests(unittest.TestCase):
    def test_same_quote_market_is_normalized(self):
        s,r=quote_and_grade(forecast(),[source()],(20,21));self.assertEqual(s,'eligible');self.assertAlmostEqual(r['market_no_vig_decisive'],.5)
    def test_opponent_price_conflict_excluded(self):
        s,r=quote_and_grade(forecast(),[source(),source(**{'Home Line Odds':'-115'})],(20,21));self.assertEqual(s,'ambiguous_two_side_prices')
    def test_ev_probability_identity_conflict_excluded(self):
        s,r=quote_and_grade(forecast(ev='.8'),[source()],(20,21));self.assertEqual(s,'EV_probability_price_conflict')
    def test_push_is_not_binary_loss(self):
        s,r=quote_and_grade(forecast(**{'Away Line':'3','Team line':'3'}),[source()],(20,23));self.assertEqual(s,'push');self.assertIsNone(r)
    def test_missing_outcome_is_not_filled(self):
        s,r=quote_and_grade(forecast(),[source()],None);self.assertEqual(s,'unlinked_outcome');self.assertIsNone(r)
if __name__=='__main__':unittest.main()
