from collections import Counter
import unittest
import dec29_native as native


class PregamePairs(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.pairs = native.saved("dec29_native_pairs.csv","83fcce803d16f8cdc3a53ed6b6bb30335bad11493a1dbfb9be60b662b7397eb8")
        cls.sources = native.saved("dec29_native_sources.csv","499ab2ded5f6097b281ed346bd8791ae2958b906af90181261c9ad9ded18d45d")
        cls.watch = native.saved("dec29_slate_enrollment_20261229T132004Z.csv",
                                 "684958050b63630b66d9d6b50d2259e4810425d20db88fd162334e12800d7c92")

    def test_complete(self):
        self.assertEqual({r["id"] for r in self.pairs},{r["id"] for r in self.watch})
        self.assertEqual(Counter(x["line"] for x in self.pairs),{"6.5":6,"6.0":4,"5.5":1})
        for k in ("id","event_id","market_id","over_price_id","under_price_id"):
            self.assertEqual(len({r[k] for r in self.pairs}),11)
        for x in self.watch:
            self.assertEqual(x["status"],"FROZEN_PAIR_PENDING_ACTUAL_START")
            self.assertEqual(x["state"],"FUT")

    def test_individual_clocks(self):
        f = {r["stage_path"]:r for r in self.sources}
        self.assertEqual(f["PIN_MANIFEST.json"]["sha256"],native.PIN)
        for r in self.pairs:
            self.assertEqual(r["response_sha256"],native.RAW)
            self.assertEqual(r["run"],native.RUN)
            self.assertEqual(r["actual_start"],"PENDING")
            self.assertEqual(r["authorization"],"RESEARCH_ONLY")
            self.assertLess(max(r["away_through"],r["home_through"]),r["cutoff"])
            for model in ("v15_all","day0_all","week8_all"):
                stamps = [r["as_of"],r["received"],f[native.S+model+".csv"]["registered_utc"],r["registered"],r["start_utc"]]
                times = list(map(native.utc,stamps))
                self.assertEqual(sorted(set(times)),times)

    def test_exact_vectors(self):
        for x in self.pairs:
            for key,version in (("day0",native.D0),("v15",native.V15),("week8",native.W8)):
                self.assertEqual(x[key+"_release"],version)
                p = [float(x[key+"_"+s]) for s in ("over","push","under")]
                self.assertLess(abs(sum(p)-1),1e-10)
                self.assertTrue(all(0<=n<=1 for n in p))
                self.assertEqual(bool(p[1]),x["line"]=="6.0")

    def test_reject_invalid(self):
        for q in ((.4,0,.4),(.3,.1,.6),(.6,-.1,.5),(float("nan"),0,.4)):
            with self.assertRaises(AssertionError):
                native.vector({"Over":q,"Under":q[::-1]},6.5)
        with self.assertRaises(AssertionError):
            native.vector({"Over":(.5,0,.5),"Under":(.4,0,.6)},6.5)
