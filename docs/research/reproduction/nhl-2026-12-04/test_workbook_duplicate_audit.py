"""Synthetic source-choice and cross-game price checks."""
from decimal import Decimal as D
import unittest
import workbook_duplicate_audit as a


def item(row=1,gid="A",day="2022-10-11",**changes):
    c = dict(R="+130",S="-150",O="-145",P="+125",Q="1.5",T="6",U="(+105)/(-125)")
    c.update(changes)
    prices = a.parse(c)
    return dict(row=row,gid=gid,day=day,written=prices,values=prices,raw=c,
                ambiguous=False,blocked=False,special=False)


class Pricing(unittest.TestCase):
    def test_odds(self):
        for value in ["EV","EVEN","(EVS)","+100"]:
            self.assertEqual(a.odds(value),100)
        self.assertEqual(a.odds("(+108)"),108)
        self.assertEqual(a.odds("\u2212115"),-115)
        for value in ["99","0","17","NaN","10001",""]:
            self.assertIsNone(a.odds(value))

    def test_reverse(self):
        v = a.oriented(item()["values"],True)
        self.assertEqual(v["ML"],(-150,130))
        self.assertEqual(v["PL"],(125,-145,D("-1.5")))
        self.assertEqual(v["OU"],(105,-125,6))

    def test_pl_nonstandard(self):
        row = item(Q="-2.5")
        self.assertEqual(a.raw_flags(row,"PL"),1)
        self.assertEqual(a.source_choice("PL",[row],None)[0],"")

    def test_repair_and_ambiguous(self):
        x = dict(item(),blocked=True)
        y = dict(item(2),ambiguous=True)
        self.assertEqual(a.source_choice("ML",[y,x],None)[1],2)
        self.assertEqual(a.source_choice("PL",[y,x],None)[0],"")
        self.assertEqual(a.source_choice("OU",[x],None)[0],"")

    def test_pairs_never_combined(self):
        self.assertEqual(a.source_choice("ML",[item(R=""),item(2,S="")],None)[0],"")

    def test_untouched_partial_total(self):
        archive = {"OU":(None,-125,6)}
        row = item(U="-110/")
        self.assertEqual(a.source_choice("OU",[row,item(2)],archive),("Workbook",1,(-110,None,6)))

    def test_first_total_line_closing_fallback(self):
        archive = {"OU":(None,-125,D("6.5"))}
        x = a.source_choice("OU",[item(2),item(U="")],archive)
        self.assertEqual(x,(a.gap.SBR,None,archive["OU"]))

    def test_invalid_price_excluded_from_conflict(self):
        rows = [item(),item(2,R="+600",S="+700")]
        self.assertEqual(a.conflicts(rows,"ML",False),1)
        self.assertEqual(a.conflicts(rows,"ML",True),0)

    def test_separate_markets(self):
        rows = [item(),item(2,R="+125")]
        self.assertEqual([a.conflicts(rows,k,True) for k in a.MARKETS],[1,0,0])

    def test_origin(self):
        self.assertEqual(a.origin({"Q":"1.5"},{"Q2":("1.5",)},2,"PL"),"constant")
        self.assertEqual(a.origin({"Q":"1.5"},{"Q2":("IF(R2>0,1.5,-1.5)",)},2,"PL"),"derived")


class Repeated(unittest.TestCase):
    def test_one_pair_per_game_combination(self):
        pairs = list(a.repeated([item(),item(2),item(3,"B"),item(4,"B")]))
        self.assertEqual(len(pairs),1)
        self.assertEqual([len(group) for group in pairs[0][2:]],[2,2])

    def test_distinct_game_same_day(self):
        for other in (item(2),item(2,"B","2022-10-12"),item(2,"B",None),item(2,""),
                      dict(item(2,"B"),special=True)):
            self.assertFalse(list(a.repeated([item(),other])))

    def test_signed_lines_prices_and_completeness(self):
        for key,val in dict(R="+135",S="-155",O="-140",P="120",Q="-1.5",T="5.5",U="100/-120").items():
            self.assertFalse(list(a.repeated([item(),item(2,"B",**{key:val})])))
            self.assertFalse(list(a.repeated([item(**{key:""}),item(2,"B",**{key:""})])))

    def test_dates_require_year(self):
        row = ["11/27","A","B","-110","-110","1.5","120","-140","6","-115/-105"]
        out = a.earlier_index({"9":("stamp",[row])},{"11/27/2021":"2021-11-27"})
        self.assertFalse(out["9"][1])
