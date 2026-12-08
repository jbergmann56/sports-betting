"""Settlement lattice invariants independent of private authority data."""
import unittest
from gambling.models.nhl import gs_lattice as g


class LatticeTests(unittest.TestCase):
    def test_split_exact(self):
        p=g.distribution([(4,24.5,25,1)],4,24)
        self.assertEqual(p,{24:.5,25:.5})
        self.assertEqual(g.probabilities(p,24.5),(.5,.5,0))
        self.assertEqual(g.probabilities(p,24),(.5,0,.5))

    def test_weighted_hierarchy_and_parity(self):
        rows=[(4,24,26,1),(10,60.5,60,.5),(10,60,59,.25)]
        for method in ("split","parity"):
            p=g.distribution(rows,4,24,method)
            self.assertAlmostEqual(sum(p.values()),1)
            self.assertTrue(all(type(x)==int and x>=0 for x in p))
            self.assertEqual(g.probabilities(p,24.5)[2],0)
        self.assertEqual(set(g.distribution(rows,4,24,"parity")),{23,26})

    def test_nonnegative_support_and_empty_guard(self):
        self.assertEqual(g.distribution([(13,80,20,1)],1,6),{0:1})
        with self.assertRaises(ValueError):g.distribution([(4,24.5,25,1)],4,24,"parity")
        with self.assertRaises(ValueError):g.distribution([],4,24)
        with self.assertRaises(ValueError):g.distribution([(4,24,25,-1)],4,24)

if __name__=="__main__":unittest.main()
