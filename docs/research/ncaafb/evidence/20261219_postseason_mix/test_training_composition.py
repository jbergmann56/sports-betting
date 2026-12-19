import tempfile,unittest
from pathlib import Path
from training_composition import audit,decompose,auc
class CompositionTests(unittest.TestCase):
    def test_no_mix_change(self):
        r=decompose({"a":(10,4),"b":(10,8)},{"a":(20,6),"b":(20,12)})
        self.assertAlmostEqual(r["mix_change"],0)
        self.assertAlmostEqual(r["total_change"],r["within_change"])
    def test_pure_mix(self):
        r=decompose({"a":(10,2),"b":(10,8)},{"a":(30,6),"b":(10,8)})
        self.assertAlmostEqual(r["within_change"],0)
        self.assertAlmostEqual(r["total_change"],r["mix_change"])
    def test_bad_support(self):
        for a,b in [({"a":(0,0)},{"a":(1,1)}),({"a":(1,2)},{"a":(1,1)}),({"a":(1,1)},{"b":(1,1)})]:
            with self.assertRaises(ValueError):decompose(a,b)
    def test_original_split(self):
        r=audit(Path("recovered"))
        self.assertEqual(r["classification_matches"],393)
        self.assertEqual(r["candidate_probabilities_created"],0)
        d=r["decomposition"]
        self.assertAlmostEqual(d["mix_change"]+d["within_change"],d["total_change"])
        self.assertAlmostEqual(d["train_rate"],130/274)
        self.assertAlmostEqual(d["test_rate"],46/119)
    def test_auc_references(self):
        self.assertEqual(auc([.2,.8],[0,1]),1)
        self.assertEqual(auc([.8,.2],[0,1]),0)
        self.assertEqual(auc([.5,.5],[0,1]),.5)
        self.assertIsNone(auc([.2,.8],[0,0]))
    def test_changed_original(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d);(p/"training.csv").write_text("changed")
            with self.assertRaises(ValueError):audit(p)
if __name__=="__main__":unittest.main()
