"""Synthetic tests only. No operational data writes."""
import tempfile
import unittest
from datetime import datetime,timedelta,timezone
from pathlib import Path
from unittest.mock import patch
from scripts.research.nba import kelly_forward as k


class Forward(unittest.TestCase):
    def setUp(self):
        tmp=tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.out=Path(tmp.name)
        self.t=datetime(2026,12,20,14,tzinfo=timezone.utc)

    def game(self,i,name="A",positive=True):
        t=self.t+timedelta(days=i)
        return dict(day=t.date().isoformat(),away=name,home="B",event=f"{name}{i}",
                    tip=(t+timedelta(hours=6)).isoformat(),signals=[dict(market="Total")] if positive else [],
                    status="SIGNAL" if positive else "NO_SIGNAL")

    def test_same_date_and_no_signal(self):
        k.persist(self.out,[self.game(0)],self.t)
        k.persist(self.out,[self.game(0,"C")],self.t+timedelta(hours=1))
        k.persist(self.out,[self.game(1,positive=False)],self.t+timedelta(days=1))
        self.assertEqual(k.dates(k.ledger(self.out)),["2026-12-20"])
        with self.assertRaises(ValueError):
            k.persist(self.out,[self.game(1)],self.t+timedelta(days=1,hours=1))

    def test_clock_and_duplicate(self):
        with self.assertRaises(ValueError):
            k.persist(self.out,[self.game(-1)],self.t-timedelta(days=1))
        with self.assertRaises(ValueError):
            k.persist(self.out,[self.game(0)],self.t+timedelta(hours=6))
        with self.assertRaises(ValueError):
            k.persist(self.out,[self.game(0),self.game(0)],self.t)

    def test_digest(self):
        path=k.persist(self.out,[self.game(0)],self.t)
        path.write_text(path.read_text().replace("SIGNAL","edited"))
        with self.assertRaises(ValueError):
            k.ledger(self.out)

    def test_cap_and_lock(self):
        for i in range(30):
            k.persist(self.out,[self.game(i)],self.t+timedelta(days=i))
        with self.assertRaises(ValueError):
            k.persist(self.out,[self.game(30)],self.t+timedelta(days=30))
        games=k.ledger(self.out)
        days=k.dates(games)
        values=[dict(full=.1,payoff=-1)]
        with patch.object(k,"outcomes",side_effect=[(values,[]),([],["open"])]) as results:
            state=k.review(None,games,self.out,"2027-02-01")
            self.assertEqual(results.call_args_list[0].args[2],days[:15])
            self.assertEqual(results.call_args_list[1].args[2],days[15:])
            self.assertTrue(state["development_locked"])
            self.assertFalse(state["complete"])
        with patch.object(k,"outcomes",return_value=([dict(full=.1,payoff=1)],[])):
            with self.assertRaisesRegex(ValueError,"lock changed"):
                k.review(None,games,self.out,"2027-02-01")
        with patch.object(k,"outcomes",return_value=(values,[])):
            self.assertTrue(k.review(None,games,self.out,"2027-02-01")["complete"])

    def test_original_tier_and_receipts(self):
        rows=[]
        quotes={}
        for m,s in sorted(k.MARKETS):
            row=dict(market=m,side=s,selection=s,research_probability_source="BROAD_V3_CALIBRATED",
                     research_release_id=k.fm.V3_RELEASE_ID,research_authorization="RESEARCH_ONLY_NOT_AUTHORIZED",
                     quote_status="OFFERED_PREGAME",source_kind="PUBLIC_FEED_CAPTURE",bookmaker="Bovada",
                     start_time_utc="2026-12-20T21:00:00+00:00",quote_as_of_utc=self.t.isoformat(),
                     event_id="1",away="A",home="B",line="2",american_odds="-110",quote_id="BOVADA:9",
                     research_ev="-.1",ev="",research_full_kelly=".04",research_p_win_given_decisive=".55",
                     model_release_id=k.fm.RELEASE_ID["R4"])
            rows.append(row)
            quotes[m,s]=dict(row,verified=True,physical_game=True,pregame_quote=True,price_id="9",
                             outcome_id="x",market_id="m",start_utc=row["start_time_utc"],line=2,
                             odds_american=-110,quote_captured_utc=self.t.isoformat(),received_utc=self.t.isoformat(),
                             attempt_id="r",body_sha256="hash",odds_decimal=1.91)
        rows[0].update(research_ev=".02",ev=".01")
        self.assertEqual(k.signals(rows,quotes,self.t)[0],"NO_SIGNAL")
        rows[0]["ev"]=""
        self.assertEqual(k.signals(rows,quotes,self.t)[0],"SIGNAL")
        self.assertEqual(k.signals(rows,quotes,self.t+timedelta(minutes=16))[0],"RECEIPT_MISMATCH")
        rows[0]["source_kind"]="USER_PASTED"
        self.assertEqual(k.signals(rows,quotes,self.t)[0],"RECEIPT_MISMATCH")
