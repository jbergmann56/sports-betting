from itertools import combinations
import unittest

import pl_selection_bounds as b
import pl_source_scan as scan


class BoundsTests(unittest.TestCase):
    def test_bound_matches_all_small_sets(self):
        # Independent enumeration of labelled physical games, including zero-sized classes.
        for n in range(6):
            universe=set(range(n))
            for p in range(n+1):
                direct=set(range(p))
                for a in range(n+1):
                    for c in range(n+1):
                        truth={}
                        for aa in combinations(universe,a):
                            left=set(aa)
                            for cc in combinations(universe,c):
                                right=set(cc)
                                k=len(left & right)
                                key=(k,len(left & direct),len(right & direct))
                                truth.setdefault(key,set()).add(len(left & right & direct))
                        for k in range(min(a,c)+1):
                            for x in range(a+1):
                                for y in range(c+1):
                                    self.assertEqual(set(b.joint(a,c,k,p,n-p,x,y)),truth.get((k,x,y),set()))

    def test_impossible_overlap(self):
        self.assertFalse(b.joint(3,4,4,10,10,2,2))

    def test_draw(self):
        self.assertEqual(b.span(49,295,43),(6,49))
        self.assertEqual(b.span(40,0,326),(0,0))

    def test_allocations(self):
        self.assertEqual(b.allocations([2,3],[(1,2),(2,1)],3),[(1,2)])

    def setUp(self):
        self.master=dict(pl_away="1.5",pl_price_home="110.0",pl_price_away="-125")
        self.book=dict(side="H",other="A",other_handicap="1.5",american="+110",other_american="-125")

    def test_identity_only(self):
        self.assertEqual(b.contract(self.master,self.book),"SAME_NUMBERS_ONLY")

    def test_reversed(self):
        self.assertEqual(b.contract(self.master,dict(self.book,other_handicap="-1.5")),"OPPOSITE_HANDICAP")

    def test_price(self):
        self.assertEqual(b.contract(self.master,dict(self.book,american="+105")),"DIFFERENT_PRICES")

    def test_unavailable(self):
        self.assertEqual(b.contract(dict(pl_away=""),self.book),"NO_MASTER_PAIR")

    def test_header(self):
        _,hits=scan.signatures(b"game_id,PL_price,model_probability\n"+b"1,+135,missing\n"*110)
        self.assertEqual([t[0] for t in hits],["pl_header","row_count"])

    def test_content(self):
        _,hits=scan.signatures(b'{"text":"EARLYSEASONMODERATEEV","field":"pl_price","pred":"?","segment_ROUTER":false}')
        self.assertEqual(hits,["earlyseasonmoderateev","segment_router"])

    def test_ignore_similar_name(self):
        self.assertEqual(scan.signatures(b"game_id,team,ml\n1,BOS,100")[1],[])
