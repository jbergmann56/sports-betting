from collections import Counter
from fractions import Fraction
from math import exp
import unittest

import v11_boards as b


def read(name):
    return b.records((b.HERE/("v11_boards_"+name+".csv")).read_bytes())


class HistoricalBoard(unittest.TestCase):
    def setUp(self):
        self.board = [{"game_id":"A"},{"game_id":"B"}]
        self.spec = dict(date="2026-12-14",game_ids=["B","A"],full_slate_confirmed=True,
                         all_games_official_required=True,
                         contracts=[dict(market=m,selection=s,line=l) for (m,s),l in zip(
                         [(m,s) for m in b.SIDES for s in b.SIDES[m]],(1.5,-1.5,None,None,11,11),strict=True)])

    def check(self):
        return b.match_contracts(self.spec,self.board,"2026-12-14")

    def test_complete_contract(self):
        self.assertEqual(len(self.check()),6)
        self.spec["game_ids"]=["A","A"]
        with self.assertRaises(ValueError):
            self.check()

    def test_line_mismatch(self):
        self.spec["contracts"][0]["line"]=-1.5
        with self.assertRaises(ValueError):
            self.check()

    def test_missing_side(self):
        self.spec["contracts"][-1]=self.spec["contracts"][-2]
        with self.assertRaises(ValueError):
            self.check()

    def test_all_games_condition(self):
        self.spec["all_games_official_required"]=False
        with self.assertRaises(ValueError):
            self.check()

    def test_integer_margin(self):
        hist = {0:{1:Fraction(1,4),-1:Fraction(3,4)}}
        pmf = b.convolve(hist,[0,0])
        self.assertEqual(b.margin(pmf,b.AWAY,0),(1/16,6/16))
        self.assertEqual(b.margin(pmf,b.HOME,0),(9/16,6/16))
        self.assertEqual(b.margin(pmf,b.AWAY,1.5),(7/16,0))
        self.assertEqual(b.margin(pmf,b.HOME,-1.5),(9/16,0))

    def test_poisson_push(self):
        win,push = b.poisson(2,"Under",2)
        self.assertAlmostEqual(win,3*exp(-2))
        self.assertAlmostEqual(push,2*exp(-2))
        self.assertAlmostEqual(b.poisson(2,"Over",2)[0],1-win-push)
        self.assertEqual(b.poisson(2,"Over",2.5)[1],0)

    def test_board_population(self):
        ledger=read("editions")
        self.assertEqual(Counter(r["status"] for r in ledger),
                         {"MATCH":4,"DUPLICATE":1,"SUPERSEDED":1,"NOT_OFFERED_OR_NOT_SUPPLIED":2})
        self.assertTrue(all(r["eligibility"]=="BLOCKED" for r in ledger))
        partial,=[r for r in ledger if r["scheduled"]!=r["games"]]
        self.assertEqual((partial["date"],partial["omitted_game"],partial["gs_csv_sha256"]),("2026-12-18","2026020560",""))

    def test_archived_copies(self):
        transfer=read("transfer")
        self.assertEqual(len(transfer),5)
        self.assertIn("/scoring-utf8/","/"+transfer[0]["path"])
        self.assertEqual({r["selected_snapshot"] for r in transfer if r["selected_snapshot"]},
                         {r["stored_snapshot"] for r in read("editions") if r["status"]=="MATCH"})
        self.assertTrue(all(r["issuance"]=="UNVERIFIED" for r in transfer))

    def test_replay(self):
        rows=read("contracts")
        self.assertEqual(len(rows),36)
        self.assertEqual(sum(r["status"]=="MATCH" for r in rows),24)
        self.assertTrue(all(max(float(r["win_error"]),float(r["push_error"]))<1e-12 for r in rows))
        games=read("games")
        self.assertEqual(len({g["game_id"] for g in games}),28)
        editions=[{r["game_id"]:r for r in games if r["date"]=="2026-12-17" and r["status"]==k}
                  for k in ("MATCH","SUPERSEDED")]
        x,y=editions
        self.assertEqual(len(x),8)
        self.assertEqual(x.keys(),y.keys())
        self.assertEqual(sum(x[i]["expected_goals"]!=y[i]["expected_goals"] for i in x),7)
        self.assertTrue(all(x[i]["ml_bin"]==y[i]["ml_bin"] for i in x))
