import importlib.util
import itertools
import math
from pathlib import Path
import tempfile
import unittest

PATH=Path(__file__).resolve().parents[1]/'scripts/research/ncaafb_week12_push_diagnostic.py'
spec=importlib.util.spec_from_file_location('push_diagnostic',PATH)
m=importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)


class PushDiagnosticTests(unittest.TestCase):
    def test_convolution_against_enumeration(self):
        ps=[.1,.3,.8]
        expected=[0.0]*4
        for flags in itertools.product([0,1],repeat=3):
            expected[sum(flags)]+=math.prod(p if b else 1-p for p,b in zip(ps,flags))
        for a,b in zip(m.distribution(ps),expected):
            self.assertAlmostEqual(a,b)

    def test_homogeneous_binomial(self):
        for k,v in enumerate(m.distribution([.2]*5)):
            self.assertAlmostEqual(v,math.comb(5,k)*.2**k*.8**(5-k))

    def test_degenerate_and_empty(self):
        self.assertEqual(m.distribution([]),[1.0])
        self.assertEqual(m.distribution([0,1,1]),[0,0,1,0])

    def test_invalid_probability(self):
        for p in [-.1,1.1,float('nan'),float('inf')]:
            with self.assertRaises(ValueError): m.distribution([p])

    def test_tail_and_dependence_sensitivity(self):
        s=m.count_summary([.1,.2,.3],2)
        self.assertAlmostEqual(s['probability_at_least_observed'],.098)
        self.assertAlmostEqual(s['comonotonic_shared_uniform_tail'],.2)
        self.assertAlmostEqual(s['arbitrary_dependence_markov_tail_upper_bound'],.3)
        self.assertEqual(s['illustrative_14_comparison_union_bound'],1.0)
        self.assertEqual(s['central_95_predictive_count_range'],[0,2])

    def test_moments(self):
        ps=[.01,.12,.23,.34]
        pmf=m.distribution(ps)
        mean=sum(k*p for k,p in enumerate(pmf))
        self.assertAlmostEqual(sum(pmf),1)
        self.assertAlmostEqual(mean,sum(ps))
        self.assertAlmostEqual(sum((k-mean)**2*p for k,p in enumerate(pmf)),sum(p*(1-p) for p in ps))

    def test_count_domain(self):
        for k in [0,3]:
            with self.assertRaises(ValueError): m.count_summary([.1,.2],k)

    def test_corrupt_input_rejected_before_parsing(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'bad'
            p.write_text('corrupt')
            with self.assertRaisesRegex(ValueError,'checksum'): m.analyze(p,p)


if __name__=='__main__': unittest.main()
