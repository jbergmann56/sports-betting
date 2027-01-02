"""Synthetic invariants for archived NHL markets. No outcomes from the prospective study."""
import unittest

import numpy as np
import postseason_market as m


class TestMatchedMarkets(unittest.TestCase):
    def test_proportional(self):
        self.assertAlmostEqual(m.fair("-120","+110"),(120/220)/(120/220+100/210))
        self.assertEqual(m.fair("EVEN","+100"),.5)
        self.assertAlmostEqual(m.fair("-130","+100")+m.fair("+100","-130"),1.)
        with self.assertRaises(AssertionError):
            m.fair("+90","-120")

    def test_band(self):
        self.assertEqual([m.band(x) for x in (.44999,.45,.54999,.55)],
                         [m.BANDS[i] for i in (0,1,1,2)])

    def test_lines(self):
        def reason(*args):
            return m.filter_reason(2025,"ELIGIBLE","R",*args)
        self.assertEqual(reason("PL",1.5,-1.5),"HOME_PLUS_1_5")
        self.assertEqual(reason("PL",-1.5,1.5),"RESEARCH_ONLY")
        self.assertEqual(reason("OU",6.,6.),"OTHER_TOTAL")
        self.assertEqual(reason("OU",6.5,6.5),"RESEARCH_ONLY")
        for args in [("ML",0,0),("OU",6.5,6),("PL",1.5,1.5)]:
            with self.assertRaises(AssertionError):
                reason(*args)

    def test_cutoff_first(self):
        reason = lambda y,status,phase:m.filter_reason(y,status,phase,"OU",6.,6.)
        self.assertEqual(reason(2023,"BLOCKED_TEAM","P"),"HISTORY_ONLY")
        self.assertEqual(reason(2024,"BLOCKED_TEAM","P"),"BLOCKED_TEAM")
        self.assertEqual(reason(2025,"ELIGIBLE","P"),"POSTSEASON")

    def test_transitive_link(self):
        def row(gid,week,sha,y=2024):
            return dict(year=y,game_id=gid,week=week,response_sha256=sha)
        rows = [row(1,1,"x"),row(3,2,"y"),row(2,1,"y"),row(4,2,"z"),
                row(5,3,"q"),row(6,1,"x",2025),row(3,2,"y")]
        self.assertEqual(m.link(rows[::-1]),{1:1,2:1,3:1,4:1,5:5,6:6})

    def test_thin_blocks(self):
        x = np.arange(12)
        one = m.uncertainty(x,[0]*12,None)
        self.assertIsNone(one["omit_min"])
        self.assertIsNone(one["low"])
        few = m.uncertainty(x,[1]*10+[2,3],None)
        self.assertEqual(few["omit_max"],10.5)
        self.assertAlmostEqual(few["omit_min"],5.)
        self.assertIsNone(few["p_raw"])
        self.assertEqual(m.uncertainty(x,x%11,None)["status"],"LIMITED_SUPPORT")
        self.assertEqual(m.uncertainty(x*0,x,None)["status"],"ZERO_VARIATION")

    def test_supported_unequal_groups(self):
        d = np.linspace(-.1,.2,15)
        g = np.array([0]*4+list(range(1,12)))
        check = m.uncertainty(d,g,np.random.default_rng(0),500)
        grid = np.random.default_rng(0).integers(12,size=(500,12))
        chunks = [d[g==i] for i in range(12)]
        sim = np.array([np.concatenate([chunks[i] for i in row]).mean() for row in grid])
        np.testing.assert_allclose([check["low"],check["high"]],np.quantile(sim,[.025,.975]))
        self.assertEqual(check["p_raw"],(1+(abs(sim-d.mean())>=abs(d.mean())-1e-15).sum())/501)

    def test_adjustment_uses_all_18(self):
        tests = [dict(p_raw=v,holm=None) for v in [.001,.003]+[None]*16]
        m.adjust(tests)
        self.assertAlmostEqual(tests[0]["holm"],.018)
        self.assertAlmostEqual(tests[1]["holm"],.051)
        self.assertTrue(all(r["holm"] is None for r in tests[2:]))
