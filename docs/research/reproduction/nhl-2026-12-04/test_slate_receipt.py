from datetime import datetime,timezone
import unittest
import slate_receipt as sr


class ReceiptTests(unittest.TestCase):
    def setUp(self):
        self.deadline = datetime(2024,10,10,tzinfo=timezone.utc)
        self.early = ("20241009000000","abc")
        self.close = ("20241009235959","def")
        self.late = ("20241010000000","ghi")
        self.expected = {"a","b"}

    def test_calendar_boundary(self):
        g = {self.early:self.expected,self.close:{"b"},self.late:self.expected}
        eligible,full,seen,best,span = sr.classify(self.expected,g,self.deadline,24)
        self.assertEqual(set(eligible),{self.early,self.close})
        self.assertEqual((full,seen,best,span),([self.early],self.expected,2,86399))
        self.assertEqual(sr.classify(self.expected,g,self.deadline,1)[1:],
                         ([],{"b"},1,0))

    def test_no_stitch(self):
        g = {self.early:{"a"},self.close:{"b"}}
        eligible,full,seen,best,span = sr.classify(self.expected,g,self.deadline)
        self.assertEqual((full,seen,best),([],self.expected,1))
        self.assertEqual(sr.cover(self.expected,eligible),(self.early,self.close))

    def test_distinct_same_second(self):
        g = {self.early:{"a"},(self.early[0],"different"):{"b"}}
        eligible,full,_,_,span = sr.classify(self.expected,g,self.deadline)
        self.assertEqual((len(eligible),full,span),(2,[],0))

    def test_exact_minimum(self):
        g = {1:set("abcd"),2:set("abe"),3:set("cdf")}
        self.assertEqual(sr.cover(set("abcdef"),g),(2,3))

    def test_incomplete(self):
        self.assertEqual(sr.cover(self.expected,{self.early:{"a"}}),())
        self.assertEqual(sr.classify(self.expected,{},self.deadline),({},[],set(),0,""))

    def test_reject_bad_mapping(self):
        for g in ({self.early:{"c"}},{self.close:set()}):
            with self.assertRaises(ValueError):
                sr.cover(self.expected,g)
            with self.assertRaises(ValueError):
                sr.classify(self.expected,g,self.deadline)

    def test_side_missing(self):
        with self.assertRaises(AssertionError):
            list(sr.selected_rows("2024-10-09",self.close,{self.close:{"a":{}}},
                                  {"a":self.close},{},{},self.deadline))

    def test_order_invariance(self):
        groups = {self.close:self.expected,self.early:self.expected}
        self.assertEqual(sr.classify(self.expected,groups,self.deadline)[1],[self.early,self.close])
        self.assertEqual(sr.cover(self.expected,groups),(self.early,))

    def test_age_by_last_game(self):
        from slate_receipt_limits import maximum_lead
        self.assertTrue(maximum_lead([3600,86400],24))
        self.assertFalse(maximum_lead([3600,86401],24))
        self.assertFalse(maximum_lead([0,3600],None))
        self.assertFalse(maximum_lead([],24))

    def test_same_game_multiple_receipts(self):
        from slate_receipt_limits import summarize
        a = dict(first=500,last_scheduled=800,last_reported=900,all_inputs=0,date="one",n=2,
                 response_sha256="first",OU="A",ML="",PL="")
        b = dict(a,response_sha256="second",all_inputs=1)
        c = dict(a,date="two",first=3500,last_scheduled=3600,last_reported=3690,OU="B")
        first,planned,reported = list(summarize([a,b,c]))[:3]
        self.assertEqual((first["dates"],first["games"],first["sources"],first["date_received"]),(2,4,2,3))
        self.assertEqual((planned["OU_price_matches"],planned["ou_matches_all_inputs"]),(2,1))
        self.assertEqual((reported["dates"],reported["dates_lost"],reported["OU_price_matches"]),(1,"two",1))

    def test_no_price_transfer_between_receipts(self):
        from slate_receipt_limits import summarize
        a = dict(first=500,last_scheduled=800,last_reported=900,all_inputs=0,date="one",n=2,
                 response_sha256="first",OU="A",ML="",PL="")
        b = dict(a,response_sha256="second",all_inputs=1,OU="")
        row = next(summarize([a,b]))
        self.assertEqual((row["OU_price_matches"],row["ou_matches_all_inputs"]),(1,0))

    def test_same_receipt_bound(self):
        from slate_receipt_bounds import counts
        a = dict(capture_utc="1",OU="X Y")
        b = dict(capture_utc="2",OU="Z")
        self.assertEqual(counts([b,a]),(3,2,1))
        self.assertEqual(counts([b,a,dict(capture_utc="3",OU="Y")]),(3,2,1))
        with self.assertRaises(ValueError):
            counts([a,a])

    def test_common_clock_excludes_earlier_prices(self):
        from slate_receipt_bounds import bounds
        a = dict(capture_utc="1",OU="A",issuance="UNVERIFIED",ML="",PL="",first=300,last_reported=600,
                 all_inputs="0",n=2,date="d")
        b = dict(a,capture_utc="2",OU="B",all_inputs="1")
        full,ready = list(bounds([a,b]))[:2]
        self.assertEqual((full["ou_union"],full["ou_one_per_date_bound"],ready["ou_union"]),(2,1,1))
