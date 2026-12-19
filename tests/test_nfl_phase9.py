"""Original-quote pairing and missing data boundaries, using synthetic forecasts."""
import json
from pathlib import Path
from types import SimpleNamespace
import unittest

try:
    import pandas as pd
except ImportError:
    pd = None


class Audit(unittest.TestCase):
    def test_report(self):
        r = json.loads((Path(__file__).resolve().parents[1]/"docs/research/nfl/2026-12-19-phase9.json").read_text())
        self.assertFalse(r["authority_change"])
        self.assertEqual(r["prospective_admitted"],0)
        self.assertEqual(len(r["sources"]),18)
        self.assertEqual(len(r["registry"]),4)
        self.assertEqual(len(r["pairs"]),6)
        self.assertEqual(sum(x["left"]["n"] for x in r["pairs"].values()),18)
        self.assertEqual(sum(x["overall"]["n"] for x in r["releases"].values()),53)
        self.assertEqual(sum(x["overall"]["pending"] for x in r["releases"].values()),25)
        self.assertEqual(r["counts"]["all_rows"],sum(r["counts"][k] for k in ("manual","numerical","no_original")))
        current = r["pairs"]["NFL_REV2_CAL_SLATE_20261208 vs NFL_W8_FULL_SLOPE_SLATE_20261208"]
        self.assertEqual(current["snapshots"],0)
        self.assertIsNone(current["left"]["p"]["brier"])


@unittest.skipIf(pd is None,"requires pandas")
class Pairing(unittest.TestCase):
    def setUp(self):
        from scripts.research import nfl_phase9 as m
        self.m = m
        self.a = dict(release=list(m.ROLES)[0],time="2026-12-19T10:00:00Z",game="g",event="e",
                      market="Spread",side="Away",line="3",price="-105",quote="q",snapshot="s",
                      run="r",basis="CONDITIONAL_DECISIVE",start="2026-12-19T22:00:00Z",
                      p=.52,market_p=.5,tier="A")
        self.b = dict(self.a,release=list(m.ROLES)[1],p=.51)

    def test_no_cross_contract_or_basis(self):
        for key in ("game","event","market","side","line","quote","price","snapshot","run","basis","start","time"):
            b = dict(self.b)
            b[key] = "2026-12-19T10:00:01Z" if key=="time" else "changed"
            self.assertEqual(self.m.freeze([self.a,b])["pairs"],[],key)

    def test_earliest_common_selection(self):
        early = dict(self.a,time="2026-12-19T09:00:00Z",run="first")
        later = [dict(x,time="2026-12-19T11:00:00Z",run="last",price="-110") for x in (self.a,self.b)]
        x = self.m.freeze(later+[self.b,self.a,early])
        self.assertEqual(x["first"][0],early)
        self.assertEqual(x["pairs"],[[self.a,self.b]])
        self.assertEqual(sum(x["repeated"].values()),2)
        with self.assertRaisesRegex(ValueError,"duplicate"):
            self.m.freeze([self.a,self.a])

    def test_refund_and_unresolved(self):
        d = self.m.describe([self.a,dict(self.a,game="pending")], {"g":SimpleNamespace(result=3,total=41)})
        self.assertEqual((d["pending"],d["refunds"],d["decisive"]),(1,1,0))
        self.assertIsNone(d["p"]["log_loss"])

    def test_identity_and_disagreement(self):
        outcome = {"g":SimpleNamespace(result=2,total=40)}
        r = self.m.compare(self.m.freeze([self.a,self.b]),outcome)
        pair = next(iter(r["pairs"].values()))
        self.assertAlmostEqual(pair["left"]["p"]["brier"],.48**2)
        self.assertAlmostEqual(pair["right"]["p"]["brier"],.49**2)
        self.assertEqual(pair["equal"],0)

    def test_no_complement_or_authority_upgrade(self):
        r = dict(model_release_id=self.b["release"],release_role="CHALLENGER",
                 release_scoring_authority="FALSE",release_wager_authorized="FALSE",
                 p_win="",p_win_given_decisive="",derived_p_win=".52")
        self.assertIsNone(self.m.original(r,{},{},""))
        with self.assertRaisesRegex(ValueError,"authority"):
            self.m.original(dict(r,release_wager_authorized="TRUE"),{},{},"")
