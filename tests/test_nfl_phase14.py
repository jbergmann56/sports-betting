"""No network, real tickets, or wager instructions."""
import unittest
from datetime import timedelta

from scripts.nfl_history import Tick, utc
from scripts import nfl_positions as p

NOW = utc("2026-12-13T17:00:00Z")
START = NOW - timedelta(days=2)
END = NOW + timedelta(days=2)


def step(k, minute, cents):
    return (k, NOW+timedelta(minutes=minute), cents)


def ticket(n=1, **kw):
    return dict(dict(label=f"T{n}", event="G", game="A @ B", market="Spread", side="Away",
                     line=3, risk=100, release="R", scope="Game", accepted=110,
                     kickoff=NOW+timedelta(minutes=30), steps=[step("PL",-15,-100)]), **kw)


class Positions(unittest.TestCase):
    def test_reversal_then_refund_and_replay(self):
        steps=[step("PL",-10,-100), step("ST",-5,220), step("US",0,-220), step("VD",5,100)]
        self.assertEqual(p.state(steps, NOW-timedelta(minutes=11)), "NOT_PLACED")
        self.assertEqual(p.state(steps, NOW-timedelta(minutes=5)), "SETTLED")
        self.assertEqual(p.state(steps, NOW), "OPEN")
        self.assertEqual(p.state(steps, END), "VOID")
        r=p.reconcile_steps(steps,100,"VOID",0)
        self.assertEqual((r["refund"], r["corrections"]), (100,1))
        for bad in (steps[:-1], steps[:1]*2, steps[:2]+steps[3:]):
            with self.assertRaises(ValueError):
                p.reconcile_steps(bad,100,"VOID",0)
        with self.assertRaises(ValueError):
            p.reconcile_steps(steps,100,"VOID",1)

    def test_unknown_coverage_never_zero(self):
        rows=[ticket(steps=[step("ST",20,150)])]
        for t,why in [(NOW,"UNKNOWN_TICKET_TIME"),(END+timedelta(seconds=1),"UNKNOWN_COVERAGE")]:
            v=p.exposure(rows, START, END, t)
            self.assertEqual(v["status"],why)
            self.assertIsNone(v["risk"])
            self.assertIsNone(v["count"])
        self.assertEqual(p.exposure(rows,START,END,END)["risk"],0)

    def test_overlap_and_opposition(self):
        rows=[ticket(), ticket(2),ticket(3,side="Home",line=-3),ticket(4,event="J",side="Home"),
              ticket(5,market="Moneyline",line=None,release=None),
              ticket(6,steps=[step("PL",10,-100)])]
        v=p.exposure(rows,START,END,NOW)
        self.assertEqual((v["count"],v["risk"]),(5,500))
        self.assertEqual(v["groups"]["release"]["R"],dict(count=4,risk=400))
        self.assertEqual(v["groups"]["event"]["G"]["risk"],400)
        self.assertEqual(len(v["flags"]["Same contract"]),1)
        self.assertEqual(len(v["flags"]["Opposing sides"]),1)
        self.assertEqual(len(v["flags"]["Shared game"]),1)
        self.assertNotIn("T4",str(v["flags"]))
        with self.assertRaises(ValueError):
            p.exposure([ticket(),ticket()],START,END,NOW)

    def test_quote_must_follow_placement(self):
        row = ticket(steps=[step("PL", 25, -100)])
        stamp = row["steps"][0][1]
        quote = Tick(stamp, stamp, row["kickoff"], 3, 100, "a", "1")
        self.assertIsNone(p.compare(row, [quote], END)["clv"])

    def test_cross_market_kickoff_and_receipt_boundary(self):
        row = ticket()
        stamp = NOW + timedelta(minutes=25)
        quote = Tick(stamp, stamp, row["kickoff"], 3, 100, "a", "1")
        old = Tick(START, START, NOW, None, 200, "b", "2")
        history = {("G", "Spread", "Away"): [quote], ("G", "Moneyline", "Home"): [old]}
        self.assertIsNone(p.prices(row, history, END)["close"])
        history["G", "Moneyline", "Home"] = [Tick(START, END, NOW, None, 200, "c", "3")]
        self.assertAlmostEqual(p.prices(row, history, row["kickoff"])["clv"], .05)

    def test_quotes_respect_time_and_line(self):
        row=ticket()
        close=row["kickoff"]
        def tick(minutes,line=3,price=100):
            when=NOW+timedelta(minutes=minutes)
            return Tick(when,when,close,line,price,"id","q")
        ticks=[tick(-3),tick(25),tick(30)]
        self.assertEqual(p.compare(row,ticks,NOW)["current"]["price"],100)
        self.assertIsNone(p.compare(row,ticks,NOW)["close"])
        self.assertIsNone(p.compare(row,ticks,END)["current"])
        self.assertAlmostEqual(p.compare(row,ticks,END)["clv"],.05)
        self.assertIsNone(p.compare(row,ticks+[tick(29,4)],END)["clv"])
        self.assertIsNone(p.compare(row,[tick(-20)],NOW)["current"])
        self.assertIsNone(p.compare(ticket(scope="Live Game"),ticks,END)["close"])
        with self.assertRaises(ValueError):
            p.compare(row,ticks+[tick(25,3,115)],END)

    def test_sightings_do_not_duplicate_cash(self):
        record=dict(raw_transaction_ids='["id"]',lifecycle='["PL"]',bovada_reference="secret",
                    placed_utc=NOW.isoformat(),settled_utc=None,ticket_status="OPEN",risk_cents=100,
                    net_pnl_cents=None)
        payment=dict(item_json='{"aggregate":{"wallet":{"references":["secret"]}}}',
                     copies=3,versions=1,wallet_currency="USD",wallet_category="BGS-SB-PL",
                     timestamp_utc=NOW.isoformat(),delta_total="-1")
        seen=set()
        info=p.lifecycle(record,{"id":payment},seen)
        self.assertEqual(info["repeated_sightings"],2)
        self.assertEqual(len(info["steps"]),1)
        with self.assertRaises(ValueError):
            p.lifecycle(record,{"id":payment},seen)
        with self.assertRaises(ValueError):
            p.lifecycle(record,{"id":dict(payment,versions=2)},set())

    def test_release_boundary(self):
        r=dict(release_id="version", release_role="CHAMPION", archive_status="INTACT",
               chronology="VERIFIED",attribution_basis="original_prebet",row_source="SEALED_FILE",
               signal_basis="ORIGINAL_MODEL",tier="A",segment="A",original_status="PRODUCTION_QUALIFIED",
               release_authorized=True,price_scored=110,run_key="R",quote_id="Q",
               original_kelly=dict(full_kelly="0.12", adjusted_kelly="0.02",adjusted_kelly_method="frozen"))
        view=p.model(r)
        self.assertEqual(view["kelly"]["adjusted_kelly_method"],"frozen")
        self.assertEqual(view["display_adjusted"],0.02)
        research=p.model(dict(r,signal_basis="RESEARCH_BROAD_V3"))
        self.assertFalse(research["authorized"])
        self.assertEqual(research["kelly"],{})
        self.assertIsNone(research["display_adjusted"])
        with self.assertRaises(ValueError):
            p.model(dict(r,chronology="UNKNOWN"))

    def test_safe_output(self):
        self.assertNotIn("</script><img>", p.render({"game":"</script><img>"}))
        self.assertNotIn("__DATA__",p.render({}))
