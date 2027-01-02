from decimal import Decimal as D
import unittest
import pl_v1_trace as v


class FrozenV1Tests(unittest.TestCase):
    def setUp(self):
        # Original stored structural fields for game 2024020001. No outcome data.
        self.record=dict(date="2024-10-04",base_fit_through_season="2024",
            base_calibration_through_season="2024",prediction_fit_through_season="2024",
            evaluation_status="2025 final test",line="-1.5",anchor="0.3908140742",
            Anchor_probability="0.3908140742",base_home_minus1_5="0.3908140742",
            prior_home_minus1_5_rate="0.3314285714",RateBenchmark_probability="0.3314285714",
            feature_cutoff_exclusive="2024-10-04",home_history_through="",away_history_through="",
            raw_home_goal_margin_forecast="0.4865415376",margin_forecast="0.4447106317",
            margin_sd="2.539519451",forecast_gap="-1.055289368",
            base_home_probability="0.5666255266",base_home_probability_raw="0.5708907233")

    def residual(self,**changes):
        return v.model_checks(dict(self.record,**changes),D("-0.041830906"),D("2.539519451"))

    def test_calibrated_margin(self):
        actual,raw,unadjusted=self.residual()
        self.assertLess(actual,1e-9)
        self.assertGreater(raw,1e-4)
        self.assertGreater(unadjusted,1e-4)

    def test_no_raw_swap(self):
        with self.assertRaises(AssertionError):
            self.residual(base_home_probability=self.record["base_home_probability_raw"])

    def test_no_second_bias(self):
        with self.assertRaises(AssertionError):
            self.residual(margin_forecast="0.4028797257")

    def test_leakage(self):
        for change in (dict(base_fit_through_season="2025"),dict(home_history_through="2024-10-04"),
                       dict(feature_cutoff_exclusive="2024-10-05")):
            with self.assertRaises(AssertionError):
                self.residual(**change)

    def test_prior_appearance(self):
        rows=[dict(game_id="a",home="A",away="B",date="2024-10-04"),
              dict(game_id="b",home="C",away="A",date="2024-10-07")]
        preds={i:dict(home_history_through="",away_history_through="") for i in "ab"}
        with self.assertRaises(AssertionError):
            v.histories(rows,preds)
        preds["b"]["away_history_through"]="2024-10-04"
        self.assertEqual(v.histories(rows,preds),3)

    def test_signed_handicap(self):
        self.assertEqual(v.classify(D("1.5"),"1",True),"DIFFERENT_LINE")
        self.assertEqual(v.classify(D("-1.5"),"0",True),"INPUTS_UNCONFIRMED")
        self.assertEqual(v.classify(D("-1.5"),"1",False),"OUTSIDE_V1_FILE")
        self.assertEqual(v.classify(D("-1.5"),"1",True),"ISSUANCE_UNVERIFIED")

    def test_editions(self):
        first=dict(edition="selected",state="DIFFERENT_LINE",game_id="1",week="w",
                   response_sha256="x",lead_seconds=120,verified_issuance=0)
        other=dict(first,edition="extra",response_sha256="y",state="ISSUANCE_UNVERIFIED")
        long=dict(other,response_sha256="z",lead_seconds=86401)
        rows={(r["selection"],r["scope"]):r for r in v.summarize([first,other,long])}
        self.assertEqual(rows["selected","inputs"]["games"],0)
        self.assertEqual(rows["all","inputs"]["games"],1)
        self.assertEqual(rows["all","inputs"]["captures"],2)
        self.assertEqual(rows["all","inputs_24h"]["captures"],1)

    def test_decimal_precision(self):
        p={k:"x" for k in v.TEXT.values()}
        p.update(game_id="1",recommended_kelly="0")
        p.update({k:"0.25" for k in list(v.FIELDS.values())+list(v.FEATURES)})
        r={k:p[f] for k,f in {**v.TEXT,**v.FIELDS}.items()}
        r.update({k:p[k] for k in v.FEATURES})
        r.update(game_id="1",authority_version=v.VERSION)
        key=next(iter(v.FIELDS))
        r[key]="0.25000000005"
        self.assertEqual(v.compare(r,p)[key],D("5e-11"))
        r[key]="0.25000000006"
        with self.assertRaises(AssertionError):
            v.compare(r,p)
