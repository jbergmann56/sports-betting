import unittest
from io import BytesIO
from zipfile import ZipFile
import kelly_inputs as k


def archive(path,data):
    body = BytesIO()
    with ZipFile(body,"w") as z:
        z.writestr(path,data)
    return body.getvalue()


class KellySources(unittest.TestCase):
    def test_member_hash(self):
        body = archive("a",b"v")
        self.assertEqual(k.member(body,"a",k.digest(b"v")),b"v")
        with self.assertRaises(AssertionError):
            k.member(body,"a",k.digest(b"wrong"))

    def test_unreadable(self):
        entries = []
        k.scan(entries,{},set(),"bad",b"not an archive")
        self.assertEqual(entries[0]["status"],"UNREADABLE")

    def test_duplicate_nested_source(self):
        code,seen,entries = {},set(),[]
        body = archive("nested.zip",archive("a.py",b"raise RuntimeError()"))
        for _ in range(2):
            k.scan(entries,code,seen,"outer",body)
        self.assertEqual((len(entries),len(code)),(2,1))
        self.assertEqual(entries[1]["depth"],1)

    def test_no_ledger_payloads(self):
        code = {}
        k.scan([],code,set(),"source",archive("records.csv",b"posterior"))
        self.assertEqual(code,{})

    def test_depth_limit(self):
        entries = []
        k.scan(entries,{},set(),"last",archive("next.zip",b"unused"),5)
        self.assertEqual(entries[0]["skipped"],1)

    def test_line_markers(self):
        hits = k.inspect_code(b"title\nfrom nhl_joint_portfolio import solver\nR = scenario_returns\n")
        self.assertEqual(hits[0][0],2)
        self.assertIn("nhl_joint_portfolio",hits[0][1])
        self.assertEqual(hits[1],(3,["scenario_returns"]))

    def test_method_pins_separate(self):
        self.assertEqual(len(set(k.MISSING.values())),3)
        self.assertTrue(set(k.MISSING.values()).isdisjoint({r[1] for r in k.PROOF}))
