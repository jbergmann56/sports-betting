import unittest
import math
import december_three as t


class ThreeForecasts(unittest.TestCase):
    def setUp(self):
        self.k = ("2026-12-16","NYR @ PHI")
        self.games = {self.k:("1",4,2,"2026-12-17T00:00:00Z")}
        self.ps = {name:(.5,.2,.3) for name in t.MODELS}
        self.run = "2026-12-16T15:00:00Z"

    def make(self,line=6.,run=None):
        return t.assemble(self.games,self.k,"synthetic",line,self.ps,run or self.run)

    def test_push_order(self):
        r = self.make()
        self.assertEqual(r["outcome"],"Push")
        self.assertAlmostEqual(r["day0_ranked"],.17)
        self.assertAlmostEqual(r["week8_full"],.98)
        self.assertAlmostEqual(r["v15_push_log"],math.log(5))
        self.assertEqual(r["day0_other_log"],0.)

    def test_outcome_direction(self):
        self.assertAlmostEqual(self.make(5.)["day0_other_log"],math.log(2))
        self.assertAlmostEqual(self.make(7.)["day0_other_log"],-math.log(.3))
        self.assertEqual(self.make(7.)["day0_push_log"],0.)
        self.assertEqual(t.score([0,0,1],0)["log"],math.inf)

    def test_no_inferred_push_or_model(self):
        self.ps["Week 8 Structural"]=(.5,.5)
        with self.assertRaises(AssertionError):
            self.make()
        del self.ps["Week 8 Structural"]
        with self.assertRaises(AssertionError):
            self.make()

    def test_no_invalid_cutoff(self):
        with self.assertRaises(AssertionError):
            self.make(run="2026-12-16T18:00:00-06:00")

    def test_line_validation(self):
        for line in (5.5,6.25,-5.):
            with self.assertRaises(AssertionError):
                self.make(line)

    def test_different_weightings(self):
        a = dict(self.make(),push_ind=1)
        b = dict(self.make(7.),push_ind=0,date="2026-12-17")
        game = next(t.summarize("test",[a,a,b]))
        daily = next(t.summarize("test",[a,a,b],True))
        self.assertAlmostEqual(game["observed_push"],2/3)
        self.assertAlmostEqual(daily["observed_push"],.5)
        self.assertAlmostEqual(daily["log"],(-math.log(.2)-math.log(.3))/2)

    def test_invalid_probabilities(self):
        for v in ((.3,.2,.6),(-.2,.4,.8),(math.nan,.5,.5)):
            with self.assertRaises(AssertionError):
                t.score(v,1)

    def test_nested_digest(self):
        import december_three_search as q
        stream = q.BytesIO()
        with q.ZipFile(stream,"w") as z:
            z.writestr("renamed",q.gzip.compress(b"evidence"))
        counts = q.Counter()
        self.assertIn(q.sha256(b"evidence").hexdigest(),list(q.walk(stream.getvalue(),counts)))
        self.assertEqual(counts,{"zip":1,"gzip":1,"objects_checked":3})

    def test_git_markers_and_exact_bytes(self):
        import december_history as g
        body = b"Late_Over Consensus; Early PL Composite"
        h = g.sha256(body).hexdigest()
        counts = g.Counter()
        found = list(g.examine(body,"file",{h:"target"},counts))
        self.assertEqual([r[-1] for r in found],["target","earlyplcomposite|lateoverconsensus"])
        self.assertEqual(list(g.examine(body+b"!", "file",{h:"target"},counts))[0][-1],found[1][-1])

    def test_six_conditional(self):
        from december_three_six import conditional
        self.assertIsNone(conditional(.6,.2,.2,"Push"))
        self.assertAlmostEqual(conditional(.6,.2,.2,"Over")[0],.0625)
        self.assertAlmostEqual(conditional(.6,.2,.2,"Under")[1],math.log(4))
        with self.assertRaises(AssertionError):
            conditional(0,1,0,"Over")
