import unittest
import dec30_export as d


class ExportTests(unittest.TestCase):
    def test_order_and_scope(self):
        a = dict(game="a",market="OU",selection="Over",forecast_version=d.D0,p_win=".4")
        b = dict(a,selection="Under")
        d.reconcile([a,b],[dict(b,other="unused"),a])
        for bad in ([a,a],[a,dict(b,p_win=".5")],[a,dict(b,forecast_version=d.V15)]):
            with self.assertRaises(AssertionError):
                d.reconcile([a,b],bad)

    def test_line(self):
        o = dict(total_side="O",total_line=6,total_price=-105)
        u = dict(o,total_side="U")
        self.assertEqual(d.quotes(dict(quote_away=o,quote_home=u))["Over"]["line"],6)
        with self.assertRaises(AssertionError):
            d.quotes(dict(quote_away=o,quote_home=dict(u,total_line=6.5)))

    def test_complement(self):
        rows = {"Over":(.4,0,.6),"Under":(.6,0,.4)}
        self.assertEqual(d.vector(rows,6.5),(.4,0,.6))
        with self.assertRaises(AssertionError):
            d.vector(rows,6)
