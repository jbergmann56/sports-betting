import unittest
from math import log
import pl_v1_timing as t


def game(i,seconds,week="a",capture="c"):
    return dict(game_id=i,week=week,year=2025,phase="R",observed=1,lead_seconds=seconds,
                response=capture,capture=capture,Anchor=.6,OffsetLinear=.4,GradientResidual=.45,market=.5,
                early_response="f",early_capture="e",early_market=.4,early_lead=seconds+1)


class CompositionTests(unittest.TestCase):
    def test_boundary(self):
        self.assertTrue(t.recent(86400))
        self.assertFalse(t.recent(86401))
        with self.assertRaises(AssertionError):
            t.recent(0)

    def test_weights(self):
        rows = [game(1,15),game(2,30),dict(game(3,90000),observed=0,phase="P")]
        x,y = [r for r in t.split(rows) if r["model"]=="OffsetLinear"]
        self.assertAlmostEqual(x["contribution"],2/3*log(.5/.4))
        self.assertAlmostEqual(y["contribution"],1/3*log(.5/.6))
        self.assertEqual(y["playoff"],1)
        self.assertEqual(x["largest_response"],2)

    def test_unique(self):
        with self.assertRaises(AssertionError):
            t.split([game(1,15),game(1,18)])

    def test_chain(self):
        part = [game(1,10),game(2,20,"b","d"),dict(game(3,21,"c","d"),early_capture="x")]
        blocks = t.blocks(part,True)
        self.assertEqual((blocks["weeks"],blocks["linked_responses"],blocks["week_blocks"]),(3,2,1))

    def test_same_forecast(self):
        part = [game(1,86400),game(2,100)]
        out = t.repeated(part)
        self.assertEqual((out[0]["both_24h"],out[0]["only_selected_24h"]),(1,1))
        self.assertEqual(out[0]["log_loss"],out[4]["log_loss"])
        self.assertAlmostEqual(out[7]["log_loss"]-out[3]["log_loss"],log(.4/.5))
        self.assertEqual(t.repeated([]),[])
        with self.assertRaises(AssertionError):
            t.repeated([dict(part[0],early_lead=10)])


class Contracts(unittest.TestCase):
    def setUp(self):
        self.s = dict(game_id=1,capture="20241103000000",edition="selected",event="a",
                      home_handicap="-1.5",input_screen="1")
        self.c = dict(self.s,capture="20241101000000",edition="other")

    def test_identical_contract(self):
        rows = [dict(self.c,event="b"),dict(self.c,home_handicap="1.5"),
                dict(self.c,input_screen="0"),dict(self.c,capture=self.s["capture"])]
        self.assertEqual(t.choose(rows,self.s),(["EVENT_CHANGED","LINE_CHANGED","INPUT_CLOCK","NOT_EARLIER"],None))

    def test_tie(self):
        later = dict(self.c,capture="20241102000000")
        self.assertEqual(t.choose([later,self.c,self.c],self.s),(["LATER_ELIGIBLE","AMBIGUOUS","AMBIGUOUS"],None))
        self.assertEqual(t.choose([later,self.c],self.s),(["LATER_ELIGIBLE","EARLIEST"],1))

    def test_wrong_game(self):
        with self.assertRaises(AssertionError):
            t.choose([dict(self.c,game_id=2)],self.s)

    def test_receipt(self):
        c = dict(self.c,game_id="1",response_sha256="sha",book_start_ms="1730422800000",
                 lead_seconds="3600",verified_issuance="0",replay="BLOCKED",market="m",
                 home_price_id="p",away_price_id="q",home_outcome="h",away_outcome="a")
        b = dict(game_id="1",capture_utc=c["capture"],event_id="a",response_sha256="sha",
                 cutoff_utc="2024-11-01T01:00:00Z",scheduled_utc="2024-11-01T01:00:00Z",
                 common_clock="1",edition="other")
        p = dict(market="PL",market_id="m",side="H",other="A",handicap="-1.5",other_handicap="1.5",
                 price_id="p",other_price_id="q",outcome_id="h",other_outcome_id="a",
                 american="+150",other_american="-200")
        src = dict(capture_utc=c["capture"],response_sha256="sha",original_url="https://www.bovada.lv/path",
                   archive_url="saved",request_utc="2026-11-01T00:00:00Z",retrieved_utc="2026-11-01T00:00:01Z")
        self.assertAlmostEqual(t.receipt(c,b,p,src),.375)
        for args in [(c,b,dict(p,price_id="x"),src),(c,b,dict(p,other_price_id="x"),src),
                     (dict(c,book_start_ms=0),b,p,src),(c,dict(b,cutoff_utc="2024-11-01T00:00:00Z"),p,src),
                     (c,b,p,dict(src,response_sha256="bad"))]:
            with self.assertRaises(AssertionError):
                t.receipt(*args)
