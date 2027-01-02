import unittest
from decimal import Decimal as D
import schema_market_support as s
import schema_market_prestart as pre


class RevisionEvidence(unittest.TestCase):
    def setUp(self):
        self.row = ["11/1/2022","Away","Home","(-125)","+110","1.5","EVEN","-120","6","(+100) / (-115)"]

    def test_order(self):
        self.assertEqual(s.revision_key(self.row,"PL"),(-125,110,D("1.5")))
        self.assertEqual(s.revision_key(self.row,"ML"),(100,-120))
        self.assertEqual(s.revision_key(self.row,"OU"),(100,-115,6))

    def test_malformed(self):
        for value in ("EVEN/-1","EVEN","EVEN/NaN","/100","EVEN/120/100","-110/inf"):
            self.assertIsNone(s.revision_key(self.row[:-1]+[value],"OU"))
        self.row[5] = "-2.5"
        self.assertIsNone(s.revision_key(self.row,"PL"))

    def test_conflicting_duplicate(self):
        key = (100,-115,6)
        same = [(55,self.row),(56,self.row)]
        self.assertEqual(s.comparison(same,"OU",key),"SAME")
        diff = [(57,self.row[:-1]+["110/-120"])]
        self.assertEqual(s.comparison(diff,"OU",key),"DIFFERENT")
        self.assertEqual(s.comparison(same+diff,"OU",key),"CONFLICT")
        self.assertEqual(s.comparison([],"OU",key),"ABSENT")

    def test_missing_duplicate(self):
        self.assertEqual(s.comparison([(1,self.row),(2,self.row[:-1]+[""])],"OU",(100,-115,6)),"CONFLICT")


class MarketEvidence(unittest.TestCase):
    def setUp(self):
        self.t = dict(total_line="6",total_goals="6",over_price="100",under_price="-120",
                      over_roi_eligible="1",under_roi_eligible="1",total_line_eligible="1")
        self.p = dict(pl_price_away="-130",pl_price_home="+110",pl_away="1.5",pl_eligible="1")

    def test_priced_push(self):
        self.assertEqual(s.state(self.t,"OU"),"PRICED_PUSH")
        self.assertEqual(s.state(dict(self.t,total_line="6.5"),"OU"),"USED")

    def test_incomplete(self):
        with self.assertRaises(AssertionError):
            s.state(dict(self.t,over_price=""),"OU")
        with self.assertRaises(AssertionError):
            s.state(dict(self.t,under_roi_eligible="0"),"OU")
        with self.assertRaises(AssertionError):
            s.state(dict(self.p,pl_away="-2.5"),"PL")

    def test_home_handicap_and_prices(self):
        q = dict(handicap="-1.5",american="+110",other_american="-130")
        self.assertEqual(s.contract(self.p,"PL",q),"SAME_NUMBERS")
        self.assertEqual(s.contract(self.p,"PL",dict(q,handicap="+1.5")),"LINE_CHANGED")
        self.assertEqual(s.contract(self.p,"PL",dict(q,other_american="-125")),"PRICES_DIFFER")

    def test_total_sides(self):
        q = dict(handicap="6",american="EVEN",other_american="-120")
        self.assertEqual(s.contract(self.t,"OU",q),"SAME_NUMBERS")
        self.assertEqual(s.contract(self.t,"OU",dict(q,handicap="6.5")),"LINE_CHANGED")
        self.assertEqual(s.contract(dict(ml_away="",ml_home=""),"ML",{}),"NO_WORKBOOK_PAIR")

    def test_schedule_denominator(self):
        a = dict(date="2022-10-11",game_id="1",week="2022-10-10",phase="R",
                 ML_row=4,PL_row=4,OU_row=4,ML_state="USED",PL_state="USED",OU_state="PRICED_PUSH")
        b = dict(a,game_id="2",PL_row="",PL_state="MISSING")
        day, = s.days([a,b])
        self.assertEqual((day["ML_coverage"],day["PL_coverage"],day["OU_used"],day["OU_quoted"],
                          day["all_three"]),("FULL","PARTIAL",0,2,1))
        with self.assertRaises(AssertionError):
            s.days([a,a])


class WholeSlate(unittest.TestCase):
    def test_missing_one_game(self):
        complete = {"ML","PL","OU"}
        self.assertFalse(pre.slate({"a","b"},{"a":complete}))
        self.assertFalse(pre.slate({"a","b"},{"a":complete,"b":{"ML","PL"}}))
        self.assertTrue(pre.slate({"a","b"},{"a":complete,"b":complete}))
        with self.assertRaises(AssertionError):
            pre.slate({"a"},{"c":complete})

    def test_strict_syntax(self):
        row = [""]*8+["6.5","(-115) / (-105)"]
        self.assertEqual(pre.parse(row,"OU"),(-115,-105,D("6.5")))
        with self.assertRaises(AssertionError):
            pre.parse(row[:-1]+["(-115) / (-105"],"OU")


class RevisionProjection(unittest.TestCase):
    def test_column_limit(self):
        import schema_market_projection as projection
        rows = [["Year","WEEK","Date"]]+[[]]*1979+[list(range(28))]
        self.assertEqual(projection.project(rows),[[2,10,11,14,15,16,17,18,19,20]])

    def test_duplicates_survive(self):
        import schema_market_projection as projection
        a,b = ["1"]*10,["2"]*10
        obj = projection.json.loads(projection.pack([("x","y",[a,b,a]),("t","u",[b,a])]))
        self.assertEqual(obj["unique"],[a,b])
        self.assertEqual([x["indices"] for x in obj["versions"]],[[0,1,0],[1,0]])
