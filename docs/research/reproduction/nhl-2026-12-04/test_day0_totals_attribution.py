from collections import Counter
from math import fsum
import unittest

import day0_totals_attribution as a


class TotalsAttribution(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        for k,sha in {
            "training":"e2c0b282303aa3416d9e057cc7e4826b2cf9dc96b3b567f994cfb9294de7d753",
            "attribution":"21bc31bd16d9487cd3cb77908d75662854c5e70cb89510f74c57551edff62296",
            "overlap":"0fe2e26fef63ebe82bc8484b7cb12d6224860ec7acd22883f5530baaffb92078",
            "trace":"bc85b2b0e9739e2c60ea8c87f7db266aeb6643c8364337158e78c1c8b77964b6",
            "v2":"809411620f23dad7222141dff58715b57934f9a6da879104a8cde85e430bf1e5"
        }.items():
            setattr(cls,k,a.common.saved("day0_totals_"+k+".csv",sha))

    def test_census(self):
        rows = self.training
        self.assertEqual(len(rows),1635)
        self.assertEqual(len({x["game_id"] for x in rows}),1635)
        self.assertEqual(sum(x["date"]<"2023-01-01" for x in rows),1563)
        self.assertEqual(Counter(x["source"] for x in rows),
                         dict(workbook=1620,dated_page=13,mixed_under=1,workbook_outlier=1))
        self.assertTrue(all(x["replay"]=="BLOCKED" and x["source_receipt"]=="UNVERIFIED" for x in rows))
        self.assertEqual({x["date"] for x in rows if x["source"]=="dated_page"},{"2024-03-02"})
        self.assertEqual([x["workbook_row"] for x in rows if x["source"]=="workbook_outlier"],["2630"])

    def test_components_match_controls(self):
        _,path,*_ = a.common.frozen.inputs()
        controls = {(r["game_id"],r["side"]):r for r in a.records(path.read_bytes()) if r["market"]=="OU"}
        self.assertEqual(len(controls),3270)
        for x in self.training:
            for side in ("over","under"):
                c = controls[x["game_id"],side]
                self.assertEqual(c["segment"],side+"_"+x["band"])
                self.assertEqual(x["push"],c["push"])
                self.assertEqual(float(x[side+"_residual"]),0 if int(c["push"]) else float(c["outcome"])-float(c["p_market"]))

    def test_denominators_and_attribution(self):
        self.assertEqual(len(self.attribution),72)
        for r in self.attribution:
            band = [x for x in self.training if x["band"]==r["band"]]
            group = [x for x in band if x.get(r["partition"],"all")==r["value"]]
            decisions = sum(x["push"]=="0" for x in band)
            self.assertEqual(int(r["conditional_denominator"]),decisions+200)
            self.assertEqual(int(r["push_denominator"]),len(band))
            self.assertEqual(len(group),int(r["games"]))
            self.assertAlmostEqual(float(r["integer_push_contribution"]),sum(int(x["push"]) for x in group)/len(band))
            self.assertAlmostEqual(float(r["delta_contribution"]),
                                   fsum(float(x[r["side"]+"_residual"]) for x in group)/(decisions+200))

    def test_target(self):
        over,under = self.trace
        self.assertEqual(len({x["quote_id"] for x in self.trace}),2)
        seven = [x for x in self.training if x["line"]=="7.0"]
        self.assertEqual(len(seven),27)
        self.assertEqual(sum(int(x["push"]) for x in seven),10)
        self.assertTrue(all(x["identity"]=="exact" and x["date"].startswith("2022-") for x in seven))
        p,q = 100/207,128/228
        self.assertAlmostEqual(float(over["no_vig_probability"]),p/(p+q))
        self.assertAlmostEqual(float(over["p_push"]),10/477)
        self.assertAlmostEqual(float(over["p_win"]),.4526638280912145)
        self.assertAlmostEqual(float(over["p_win"])+float(under["p_win"])+10/477,1)
        self.assertTrue(all(x["issuance"]=="UNVERIFIED" for x in self.trace))

    def test_value_agreement_is_not_issuance(self):
        selected = [x for x in self.overlap if int(x["selected"])]
        self.assertEqual(len(self.overlap),30)
        self.assertEqual(len({x["game_id"] for x in selected}),24)
        self.assertEqual(Counter(x["comparison"] for x in selected),
                         dict(same_values_only=10,different_price=11,different_line=3))
        self.assertTrue(all(x["forecast_issuance"]=="UNVERIFIED" and x["replay"]=="BLOCKED" for x in self.overlap))
        self.assertFalse(any(x["training_line"]=="7.0" for x in self.overlap))
        t = dict(total_line="6",over_price="100",under_price="-120")
        q = dict(line1="6.0",american1="EVEN",american2="-120")
        self.assertEqual(a.compare(t,q),"same_values_only")
        self.assertEqual(a.compare(t,q|dict(american2="-121")),"different_price")
        self.assertEqual(a.compare(t,q|dict(line1="6.5")),"different_line")

    def test_v2_training_overlap(self):
        self.assertEqual(len(self.v2),59)
        self.assertEqual({x["game_id"] for x in self.v2},{x["game_id"] for x in self.training if x["year"]=="2025"})
        self.assertTrue(all(x["role"]=="holdout_2025" and x["day0_training"]=="INCLUDED" for x in self.v2))
        same = [x for x in self.v2 if x["archive"]=="same_values_only"]
        self.assertEqual(len(same),10)
        self.assertEqual(sum(x["line"]=="6.5" for x in same),3)
        self.assertEqual(sum(x["line"]=="6.5" for x in self.v2),25)
        self.assertTrue(all(x["issuance"]=="UNVERIFIED" and x["replay"]=="BLOCKED" for x in self.v2))
