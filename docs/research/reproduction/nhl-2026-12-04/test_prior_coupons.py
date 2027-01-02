"""Verify archival edition boundaries without private cache access."""
import unittest
from collections import Counter
from datetime import datetime

import prior_coupons as q


def rows(name,digest):
    return q.records(q.local(q.HERE/("prior_coupons_"+name+".csv"),digest))


class EarlierReceipts(unittest.TestCase):
    def setUp(self):
        self.games = {"g":("BOS","LAK","2022-02-28","2022-03-01T03:30:00Z")}
        self.event = dict(description="Boston Bruins @ Los Angeles Kings",live=False,
                          competitors=[dict(home=True,name="Los Angeles Kings"),
                                       dict(home=False,name="Boston Bruins")],
                          startTime=int(datetime.fromisoformat(self.games["g"][-1]).timestamp()*1000))

    def test_window(self):
        for delta,state in [(3600,"IN_WINDOW"),(-3600,"IN_WINDOW"),(-3601,"START_MISMATCH"),
                            (3601,"START_MISMATCH"),(-34200,"START_MISMATCH")]:
            event = self.event|dict(startTime=self.event["startTime"]+1000*delta)
            self.assertEqual(q.identify(event,self.games,"20220228030220")["status"],state)

    def test_first_start_and_live(self):
        for delta,stamp in [(300,"20220301033000"),(-300,"20220301032500")]:
            event = self.event|dict(startTime=self.event["startTime"]+1000*delta)
            self.assertEqual(q.identify(event,self.games,stamp)["status"],"LATE")
        self.assertEqual(q.identify(self.event|dict(live=True),self.games,"20220301030000")["status"],"LIVE")

    def test_no_ambiguous_or_absent_match(self):
        with self.assertRaises(AssertionError):
            q.identify(self.event,self.games|{"second":self.games["g"]},"20220301030000")
        with self.assertRaises(ValueError):
            q.identify(self.event,{},"20220301030000")

    def test_schedule(self):
        games = q.fixtures()
        self.assertEqual(games["2021020850"],self.games["g"])
        self.assertEqual(games["2021020191"][:2],("SEA","VGK"))

    def test_inventory(self):
        index = rows("indices","5cf334c330d7e742df1d0b6faccf472d46a2f4bb1c234ff94ba308d55ec06370")
        sources = rows("sources","6accf2a20e947b60f09aad488b1d10b2de2817965926e772fbf74147a468623a")
        self.assertEqual([(i["count"],i["candidates"]) for i in index],[("42","5"),("69","13")])
        self.assertEqual(len({s["capture_utc"] for s in sources}),18)
        events = rows("events","c469907e95509468d817b520c8eb0d2c755a6f769e71116471b7cced8e68679f")
        self.assertEqual(Counter(r["status"] for r in events),
                         dict(IN_WINDOW=20,START_MISMATCH=9,AGGREGATE=1,LIVE=1,RANKEVENT=2))
        self.assertEqual([(r["candidate_game"],r["gap_fields"]) for r in events if r["gap_fields"]],
                         [("2021020191","under_price")])
        self.assertEqual([r["difference_seconds"] for r in events if r["book_event_id"]=="9733380"],
                         ["-34200"]*3+["300"])
        self.assertEqual(Counter(r["capture_utc"] for r in events),
                         Counter({r["capture_utc"]:int(r["league_entries"]) for r in sources}))

    def test_ineligible(self):
        data = rows("excluded_sides","0f1cab6793057fea45e171102eff1a918d4ab43a1dd779e0a1c06edab740bc9f")
        self.assertEqual(len(data),54)
        self.assertTrue(all(r["eligible"]=="0" and r["status"]=="START_MISMATCH" and
                            r["price_id"] and r["market_id"] and r["outcome_id"] for r in data))
        self.assertEqual(len({(r["capture_utc"],r["book_event_id"],r["market"],r["side"]) for r in data}),54)
        self.assertTrue(all(r["capture_utc"].startswith("20220228") for r in data))
