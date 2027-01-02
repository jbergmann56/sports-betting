"""Synthetic quote evidence and source sensitivity safeguards."""
import unittest
from decimal import Decimal as D

import price_origin as o


class Terms(unittest.TestCase):
    def test_handicap_direction(self):
        a = o.orient("PL","A","H","EVEN","-120","1.5","-1.5")
        b = o.orient("PL","H","A","-120","+100","-1.5","1.5")
        self.assertEqual(a,b)
        self.assertEqual(a,(100,-120,D("1.5")))
        self.assertEqual(o.compare("WORKBOOK",a,(100,-120,D("-1.5"))),"LINE_DIFFERS")

    def test_ml_orientation(self):
        self.assertEqual(o.orient("ML","H","A","-150","130","",""),(130,-150))
        with self.assertRaises(AssertionError):
            o.orient("ML","H","A","-150","130","0","0")

    def test_over_under(self):
        self.assertEqual(o.orient("OU","O","U","100","-120","6.5","6.50"),(100,-120,D("6.5")))
        with self.assertRaises(AssertionError):
            o.orient("OU","U","O","-120","100","6","6")

    def test_reject_inconsistent_lines(self):
        for m,a,b in [("PL","H","A"),("OU","O","U")]:
            with self.assertRaises(AssertionError):
                o.orient(m,a,b,"-125","105","1.5","2.5")

    def test_american_price(self):
        for bad in ("0","-99","NaN","Infinity"):
            with self.assertRaises(AssertionError):
                o.price(bad)

    def test_exact_requires_both_sides(self):
        self.assertEqual(o.compare("CLOSING",(130,-150),(130,-150)),"EXACT_TERMS")
        self.assertEqual(o.compare("CLOSING",(130,-150),(130,-155)),"PRICES_DIFFER")
        self.assertEqual(o.compare("WORKBOOK",(None,-150),(130,-150)),"INCOMPLETE")
        self.assertEqual(o.compare("ABSENT",(None,None),(130,-150)),"ABSENT")


class Clock(unittest.TestCase):
    at = "2022-10-19T00:00:00Z"
    request = "2026-12-29T09:00:00+00:00"
    received = "2026-12-29T09:00:03+00:00"

    def test_strict_start(self):
        o.chronology("20221018235959",self.at,self.at,self.at,self.request,self.received)
        for i in range(3):
            times = [self.at]*3
            times[i] = "2022-10-18T19:59:59-04:00"
            with self.assertRaises(AssertionError):
                o.chronology("20221018235959",*times,self.request,self.received)

    def test_ordered_receipt(self):
        with self.assertRaises(AssertionError):
            o.chronology("20221018235959",self.at,self.at,self.at,self.received,self.request)

    def test_alternate_only(self):
        primary = dict(edition="selected",comparison="PRICES_DIFFER",both_ready=1)
        alt = dict(edition="additional_alt",comparison="EXACT_TERMS",both_ready=0)
        result = o.evidence([primary,alt,dict(alt,both_ready=1)])
        self.assertEqual((result["exact_editions"],result["exact"],result["history_ready"]),(2,1,1))
        self.assertEqual((result["original_capture"],result["selected_ready"]),(0,0))

    def test_missing_or_duplicate_primary(self):
        r = dict(edition="selected",comparison="EXACT_TERMS",both_ready=1)
        for rows in ([dict(r,edition="previous_alt")],[r,r]):
            with self.assertRaises(AssertionError):
                o.evidence(rows)
        self.assertFalse(o.evidence([])["captured"])

    def test_two_sources_kept_separate(self):
        games = {"a":{"ML_source":"CLOSING"},"b":{"ML_source":"WORKBOOK"}}
        ids = {k:(2022,(),{"union":k=="b"}) for k in games}
        before,after = [o.split(set(games),ids,games,"ML",{},clean) for clean in (False,True)]
        self.assertEqual((before["n"],before["closing"],before["workbook"]),(2,1,1))
        self.assertEqual((after["n"],after["closing"],after["workbook"]),(1,1,0))
