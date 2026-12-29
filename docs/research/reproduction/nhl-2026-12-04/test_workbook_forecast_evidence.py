import unittest
from decimal import Decimal as D
import workbook_forecast_evidence as w


class ArchiveReferences(unittest.TestCase):
    def test_approximate_lookup_retains_precision(self):
        for a,b,x in (("-0.89999999999999991","-0.79999999999999993","-0.8"),
                      ("1.7000000000000004","1.8000000000000005","1.8")):
            self.assertEqual(w.grid_match([D(a),D(b)],D(x)),(0,1))

    def test_exact_key(self):
        self.assertEqual(w.grid_match([D("0.1"),D("0.2")],D(".2")),(1,1))

    def test_invalid_grid(self):
        for keys in ([2,1],[1,1],[1,2]):
            with self.assertRaises(AssertionError):
                w.grid_match(list(map(D,keys)),D("0.5"))

    def test_shared(self):
        f = {"Z2":("ROUND(Y2+0.2-X2,1)","1","Z2:Z4"),"Z3":("","1",None)}
        template = "ROUND(Y{0}+0.2-X{0},1)"
        w.formula(f,"Z",3,template)
        for changed in (("ROUND(Y2+0.2-X2,1)","1","Z2:Z2"),("AF2+AG2","1","Z2:Z4")):
            with self.assertRaises(AssertionError):
                w.formula(dict(f,Z2=changed),"Z",3,template)

    def test_duplicate_conflict(self):
        self.assertEqual(w.unique_result([1,1]),1)
        with self.assertRaises(AssertionError):
            w.unique_result([1,2])

    def test_half_ties(self):
        self.assertEqual(w.nearest("-0.35"),D("-0.4"))
        self.assertEqual(w.nearest("0.05"),D("0.1"))


class EarlierDisplay(unittest.TestCase):
    def setUp(self):
        self.values = {"X1":"-0.35","Y1":"-0.84","Z1":"-0.3","AA1":"5.848"}
        self.row = dict.fromkeys(w.COLS,"")
        self.row.update(X="-0.4",Y="-0.8",Z="-0.3",AA="5.8",AC="-1.8",Q="+1.5")
        self.ref = [self.row[k] for k in "C K L O P Q R S T U".split()]

    def test_difference_is_not_probability(self):
        out = w.display(self.row,self.ref,self.values,1)
        self.assertEqual(out["away_win_display"],"BLANK")
        self.assertEqual(out["spread_difference"],"-1.8")

    def test_mismatch_stops(self):
        for k in ("K","Q","S","U","AD","AM","AC","Y","AA"):
            with self.assertRaises(AssertionError):
                w.display(dict(self.row,**{k:"99"}),self.ref,self.values,1)

    def test_headers_and_shift(self):
        obj = dict(fileId=w.sm.SHEET,revision="27193",count=2570,header=w.HEADERS,
                   columns=" ".join(w.COLS),rows=[[1]+list(self.row.values())])
        self.assertEqual(w.version_columns(obj)[1]["AD"],"")
        with self.assertRaises(AssertionError):
            w.version_columns(dict(obj,header=w.HEADERS[:18]+w.HEADERS[19:]))
        with self.assertRaises(AssertionError):
            w.version_columns(dict(obj,rows=obj["rows"]*2))
