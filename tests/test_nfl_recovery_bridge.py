"""Safety and pricing tests for the NFL R2 shared capture bridge."""
import unittest
from dataclasses import replace

from gambling.core.quotes import QuoteSide
from gambling.models.nfl.recovery_bridge import normalize, _adapt, RELEASES

CUTOFF = "2026-11-17T14:00:00Z"
START = "2026-11-22T18:00:00Z"

def board():
    sides = [("Moneyline","Away",None,150),("Moneyline","Home",None,-170),
             ("Spread","Away",3.5,-110),("Spread","Home",-3.5,-110),
             ("Total","Over",42,-110),("Total","Under",42,-110)]
    return [QuoteSide("NFL","test",START,"Arizona Cardinals","Kansas City Chiefs",
        market,side,("Arizona Cardinals" if side=="Away" else "Kansas City Chiefs" if side=="Home" else side),
        line,odds,f"quote:{i}",CUTOFF,"OFFERED_PREGAME") for i,(market,side,line,odds) in enumerate(sides)]

class RecoveryBridgeTests(unittest.TestCase):
    def test_normalize_exact_sides(self):
        q,ready,blocked=normalize(board(),11,CUTOFF)
        self.assertEqual(len(q),6)
        self.assertEqual(len(ready),6)
        self.assertFalse(blocked)
        self.assertEqual(ready["quote:2"]["bet"],"ARI +3.5")
        self.assertEqual(ready["quote:3"]["bet"],"KC -3.5")
        self.assertEqual(ready["quote:0"]["book_quote_utc"],CUTOFF)

    def test_missing_side_blocks_entire_game(self):
        q,ready,blocked=normalize(board()[:-1],11,CUTOFF)
        self.assertEqual(len(q),6)
        self.assertFalse(ready)
        self.assertIn("test",blocked)
        rows=_adapt(q,ready,blocked,[])
        self.assertEqual(len(rows),12)
        self.assertTrue(all(r["model_status"]=="BLOCKED" and r["ev"] is None for r in rows))

    def test_reject_post_start_or_future_quote(self):
        for q,cutoff in ((board(),START),
             ([replace(x,quote_as_of_utc=START) for x in board()],CUTOFF),
             ([replace(x,quote_as_of_utc="2026-11-17T14:01:00Z") for x in board()],CUTOFF)):
            with self.subTest(cutoff=cutoff):
                self.assertFalse(normalize(q,11,cutoff)[1])

    def test_duplicates_and_unsupported_week_fail(self):
        q=board()
        with self.assertRaises(ValueError):
            normalize(q+[q[0]],11,CUTOFF)
        with self.assertRaises(ValueError):
            normalize(q,13,CUTOFF)

    def test_nonmirrored_or_unknown_team_blocked(self):
        q=board()
        q[3]=replace(q[3],line=-4)
        self.assertFalse(normalize(q,11,CUTOFF)[1])
        self.assertFalse(normalize([replace(x,home="Unknown") for x in board()],11,CUTOFF)[1])

    def test_conditional_tie_and_no_authority(self):
        q,ready,blocked=normalize(board(),11,CUTOFF)
        ledger=[]
        for r in ready.values():
            for role in ("CHAMPION","CHALLENGER"):
                scored=r["bet"]=="ARI ML" and role=="CHAMPION"
                ledger.append(dict(r,role=role,authorization="NOT_CERTIFIED",
                  status="CONDITIONAL_EV_ONLY_PUSH_UNAVAILABLE" if scored else "NO_ORIGINAL_RULE_RECORD",
                  conditional_p=".5" if scored else "",p_push="",tier="A" if scored else "",
                  segment="",source_action="PRODUCTION_QUALIFIED" if scored else "",
                  conditional_ev=".25" if scored else "",full_kelly=str(1/6) if scored else ""))
        rows=_adapt(q,ready,blocked,ledger)
        chosen=next(r for r in rows if r["quote_id"]=="quote:0" and r["model_release_id"]==RELEASES[0])
        self.assertEqual(chosen["status"],"QUALIFIED_NOT_WAGER_AUTHORIZED")
        self.assertEqual(chosen["probability_basis"],"CONDITIONAL_DECISIVE")
        self.assertIsNone(chosen["p_push"])
        self.assertAlmostEqual(chosen["ev"],.25)
        self.assertAlmostEqual(chosen["full_kelly"],1/6)
        self.assertTrue(all(not r["release_wager_authorized"] for r in rows))
        with self.assertRaises(ValueError):
            _adapt(q,ready,blocked,ledger[:-1])
        with self.assertRaises(ValueError):
            _adapt(q,ready,blocked,[dict(ledger[0],odds=200)]+ledger[1:])
