import unittest
from decimal import Decimal as D

import goal_slate as s


class SlateTests(unittest.TestCase):
    def setUp(self):
        self.day = "2026-12-30"
        self.start = "2026-12-30T21:00:00Z"
        self.src = dict(day=self.day,**{k:"2026-12-30T20:59:59Z" for k in s.CLOCKS})
        self.rows = [dict(game_id="1",day=self.day,away="A",home="H",start_utc=self.start)]
        self.game = dict(id=1,gameType=2,gameDate=self.day,gameState="FUT",gameScheduleState="OK",
                         startTimeUTC=self.start,awayTeam={"abbrev":"A"},homeTeam={"abbrev":"H"})
        self.feed = dict(currentDate=self.day,gameWeek=[dict(date=self.day,numberOfGames=1)],games=[self.game])

    def test_early(self):
        c = s.coverage(self.rows,self.src,[self.feed,self.feed])
        self.assertEqual((c["status"],c["lead_seconds"]),("ELIGIBLE",1))

    def test_every_receipt(self):
        for key in s.CLOCKS:
            c = s.coverage(self.rows,dict(self.src,**{key:self.start}),[self.feed,self.feed])
            self.assertEqual(c["status"],"late")

    def test_official_count(self):
        f = dict(self.feed,gameWeek=[dict(date=self.day,numberOfGames=2)])
        self.assertEqual(s.coverage(self.rows,self.src,[self.feed,f])["status"],"daily_count")

    def test_duplicate(self):
        self.assertEqual(s.coverage(self.rows*2,self.src,[self.feed,self.feed])["duplicates"],1)
        f = dict(self.feed,games=[self.game,self.game])
        self.assertIn("duplicate",s.coverage(self.rows,self.src,[f,self.feed])["status"])

    def test_official_drift(self):
        for k,v,flag in (("id",2,"missing"),("id",2,"extra"),("homeTeam",dict(abbrev="X"),"teams"),
                         ("startTimeUTC","2026-12-30T22:00:00Z","changed_start"),
                         ("gameScheduleState","PPD","changed_start"),("gameType",3,"ineligible_game")):
            f = dict(self.feed,games=[dict(self.game,**{k:v})])
            self.assertIn(flag,s.coverage(self.rows,self.src,[self.feed,f])["status"])

    def test_omitted_is_not_zero(self):
        r = dict(p_home=D("3.11"),p_away=D("3.01"),p_total=D("6.13"),visible=0,p_card_sum=None,
                 m_home=D("3.4"),m_away=D(3),m_total=D("6.4"),m_pure_total=D(6),m_card_sum=D("6.4"))
        x = s.sums([r,dict(r,visible=1,p_card_sum=D("6.1"))])
        self.assertEqual(x["omitted_total"],D("6.13"))
        self.assertEqual(x["p_total"],D("12.26"))
        self.assertEqual(x["p_rounding"],D(".02"))
        self.assertEqual(x["m_market_shift"],D(".8"))

    def test_offset(self):
        rows = [dict(total=D("1.5")),dict(total=D("-1"))]
        x = s.compare(rows,dict(p_total=D("12.5"),m_total=D(12)),"total")
        self.assertEqual((x["cancelled"],x["fraction_cancelled"]),(2,D(".8")))
        z = s.compare([dict(total=D(0))],dict(p_total=6,m_total=6),"total")
        self.assertIsNone(z["fraction_cancelled"])

    def test_weighting(self):
        rows = [dict(day=k,games=n,**s.compare([dict(margin=D(v))]*n,
                dict(p_margin=D(v)*n,m_margin=D(0)),"margin")) for k,n,v in (("a",1,2),("b",3,-1))]
        x = s.summarize(rows)
        self.assertEqual((x["date_equal_delta"],x["game_weighted_delta"]),(D(".5"),D("-.25")))
        self.assertEqual(x["game_weighted_absolute"],D("1.25"))
