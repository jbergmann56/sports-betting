import csv
from pathlib import Path
import unittest

import champion_binary_audit as binary


class StoredChampion(unittest.TestCase):
    def test_inert_constructor(self):
        # A reference to a module that does not exist must stay a data record.
        root,words,n = binary.inspect(b"\x80\x04\x8c\x07missing\x8c\x05Thing\x93)R}\x94b.")
        self.assertEqual(root.kind,("missing","Thing"))
        self.assertEqual(root.state,{})
        self.assertEqual(words,["missing","Thing"])

    def test_reject_extra_bytes(self):
        with self.assertRaises(ValueError):
            binary.inspect(b"N.N.")

    def test_unknown_opcode(self):
        with self.assertRaises(ValueError):
            binary.inspect(b"cmissing\nThing\n.")

    def test_reject_extra_stack(self):
        with self.assertRaises(ValueError):
            binary.inspect(b"NN.")

    def test_reject_duplicate(self):
        with self.assertRaises(ValueError):
            binary.inspect(b"}(K\x01NK\x01Nu.")

    def test_memo_reference(self):
        result,_,_ = binary.inspect(b"]\x94h\x00\x86.")
        self.assertIs(result[0],result[1])

    def test_registry_arithmetic(self):
        obj = binary.Record(("__main__","SegmentChampion"),
            dict(fields=["phase"],levels=[["phase"]],base_n=50,root=0.03,
                 groups={1:{("test",):dict(n=50,years=2,shift=0.05,raw_residual=0.09,wins=20)}}))
        node = dict(champion=obj,offset_linear=binary.Record(("__main__","OffsetLinear")),
                    gradient_residual=binary.Record(("__main__","GradientResidual")),selected_schema=0)
        manifest = dict(schemas={"a":[["phase"]]},selected_schemas={"a":0},
                        configuration=dict(shrinkage_games=100,minimum_leaf_games=50))
        row = dict(level=1,schema=0,segment="test",track="a",fields="phase",oos_training_games=50,
                   oos_training_seasons=2,production_status="no Tier A/B promotion",backoff_if_n_below=50,
                   probability_residual_shift="0.05")
        summary,_ = binary.groups("a",node,manifest,[row])
        self.assertEqual(summary["below_threshold"],0)
        for k,v in (("probability_residual_shift",0.0500000001),("schema",1),("oos_training_games",49)):
            with self.assertRaises(AssertionError):
                binary.groups("a",node,manifest,[dict(row,**{k:v})])
        with self.assertRaises(ValueError):
            binary.groups("a",node,manifest,[row,row])

    def test_frozen_population(self):
        def read(suffix):
            with (Path(__file__).parent/("champion_binary_"+suffix+".csv")).open() as stream:
                return list(csv.DictReader(stream))
        rows,tracks,markers = map(read,("groups","tracks","markers"))
        self.assertEqual(len(rows),156)
        self.assertEqual(len(tracks),6)
        self.assertEqual(sum(int(r["below_threshold"]) for r in rows),52)
        self.assertEqual({r["track"] for r in rows},{r["track"] for r in tracks})
        self.assertTrue(all(int(r["below_threshold"])==int(int(r["n"])<50) for r in rows))
        self.assertTrue(all(float(r["shrinkage_abs_error"])<1e-14 for r in rows))
        self.assertEqual(len(markers),6)
        self.assertTrue(all(r["matching_literals"]==r["byte_occurrences"]=="0" for r in markers))


if __name__=="__main__":
    unittest.main()
