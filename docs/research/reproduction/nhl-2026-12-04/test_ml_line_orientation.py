import unittest
from fractions import Fraction
from ml_line_orientation import FIELDS, classify, describe, probability, selected, support


def pair(line="-1.5"):
    common = dict.fromkeys(FIELDS,"1")
    common.update(edition="selected",selected_utc="1",selected_event="1",side="H",other="A",
                  forecast_issuance="UNVERIFIED",replay="BLOCKED",outcome_id="7",other_outcome_id="8",
                  price_id="5",other_price_id="6",american="-110",other_american="-110")
    ml = dict(common,market_id="2",market="ML")
    pl = dict(common,market_id="3",market="PL",missing_team="",pending_league="",team_clock="1",
              contract_match=str(int(line=="-1.5")),structural_candidate=str(int(line=="-1.5")),
              handicap=line,other_handicap=str(-float(line)))
    return ml,pl


class LineTests(unittest.TestCase):
    def test_sign(self):
        for k,v in [("-1.5","home_minus"),("1.5","home_plus"),("2.5","other_line")]:
            self.assertEqual(classify(*pair(k)),v)

    def test_evidence_states(self):
        ml,pl = pair()
        self.assertEqual(classify(ml,None),"absent")
        self.assertEqual(classify(ml,dict(pl,pending_league="late",structural_candidate="0")),
                         "failed_eligibility")

    def test_identity(self):
        ml,pl = pair()
        for k in ("response_sha256","capture_utc","event_id","date","other_handicap"):
            with self.assertRaises(AssertionError):
                classify(ml,dict(pl,**{k:"3"}))

    def test_no_substitution(self):
        ml,pl = pair()
        self.assertEqual(len(selected([ml,dict(pl,edition="previous_alt")])),1)
        with self.assertRaises(AssertionError):
            selected([ml,pl,pl])
        with self.assertRaises(AssertionError):
            selected([dict(ml,other_price_id="5")])

    def test_normalization(self):
        self.assertEqual(describe(probability("-110","-110")),"even")
        self.assertEqual(describe(probability("-108","-112")),"underdog")
        self.assertEqual(describe(probability("-115","EVEN")),"favorite")
        self.assertEqual(probability("-150","+150"),Fraction(3,5))
        with self.assertRaises(AssertionError):
            probability(0,100)

    def test_overlap(self):
        row = support([.4,.6],[.3,.5])
        self.assertEqual((row["paired_inside"],row["remaining_inside"],row["common_values"]),(1,1,0))
        row = support([.4,.5,.5],[.5,.6])
        self.assertEqual((row["paired_exact"],row["remaining_exact"],row["common_values"]),(2,1,1))
        self.assertEqual(row["common_low"],row["common_high"])

    def test_disjoint(self):
        for b in ([],[.6]):
            row = support([.5],b)
            self.assertIsNone(row["common_low"])
            self.assertIsNone(row["common_high"])
            self.assertEqual(row["common_values"],0)
