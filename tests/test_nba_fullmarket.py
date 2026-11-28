"""NBA R3 challenger + V3 full-market layer: recovered-artifact integrity and the Nov 28 handoff regression.

The Nov 28 user-supplied snapshot (ChatGPT handoff section 11) is a REGRESSION fixture, not a target the
models are forced to hit. Expected values are what the frozen files produce; the ChatGPT-reported figures
are checked as rounded published values (EV/Full Kelly to 0.01 percentage point).
"""
import csv
import hashlib
import json
import unittest
from pathlib import Path

from gambling.models.nba import fullmarket as fm
from tests.test_nba_adapter import MODEL_ENV

FIX = Path(__file__).parent / "fixtures" / "nba_20261128_handoff"
# ChatGPT handoff 2026-11-28, provisional original-tier results (EV, Full Kelly), rounded to 0.01 pp.
CHATGPT_REPORTED = {("R4", "Brooklyn Nets +7"): (0.0194, 0.0237), ("R4", "Milwaukee Bucks +12"): (0.0406, 0.0464),
                    ("R4", "Philadelphia 76ers +13"): (0.0202, 0.0237), ("R3", "Philadelphia 76ers +13"): (0.0202, 0.0237)}


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def read(p):
    with open(p, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def tier_rows(forecasts):
    return {r["Selection"]: r for r in forecasts if r["Tier"] in ("B", "B+")}


class RecoveredArtifacts(unittest.TestCase):
    def test_r3_release_hashes(self):
        pins = json.loads((fm.R3_DIR / "RELEASE_HASHES.json").read_text())
        for rel, h in pins.items():
            self.assertEqual(sha(fm.R3_DIR / rel), h, rel)
        self.assertEqual(sha(fm.R3_DIR / "nba.py")[:16], "d11df93868d1cc66")  # = v0.8.10 asset map

    def test_r3_shares_v27_coefficients_with_r4(self):
        self.assertEqual(sha(fm.R3_DIR / "data" / "v27_coefficients.json"), fm.V27_COEFFICIENTS_SHA)
        self.assertEqual(sha(fm.R4_DIR / "data" / "v27_coefficients.json"), fm.V27_COEFFICIENTS_SHA)

    def test_v3_loads_hash_checked(self):
        v3, cfg = fm.load_v3()
        self.assertEqual(cfg["model_version"], fm.V3_LABEL)
        # V3 data authority = R4's previous historical master (the "V27 authoritative master")
        self.assertEqual(cfg["data_sha256"], sha(fm.R4_DIR / "data" / "previous_historical_master.csv"))

    def test_v27_segment_statistics(self):
        s = fm.v27_segments()
        self.assertEqual((s["Spread B"]["n"], round(s["Spread B"]["units"], 3)), (315, 13.364))
        self.assertEqual((s["Moneyline B+"]["n"], round(s["Moneyline B+"]["units"], 3)), (173, 49.175))
        self.assertEqual((s["Total Under B"]["n"], round(s["Total Under B"]["units"], 3)), (87, 10.364))


class Nov28Regression(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.games = json.loads((FIX / "inputs" / "2026-11-28_nba_quotes.json").read_text())
        cls.expected = {m: read(FIX / "expected" / f"{m}_forecasts.csv") for m in ("R4", "R3")}

    def test_fixture_hashes(self):
        self.assertEqual(sha(FIX / "inputs" / "nba_history_through_2026-11-27.csv"),
                         "f078a724a407f4bc9af67b77cf9d705dc60233e88918ce3e0af63cf707f3c775")
        self.assertEqual(sha(FIX / "inputs" / "2026-11-28_nba_quotes.json"),
                         "48018a3f8cda32d29414adb87bfe4a6125141d42f9586f0eefa74108151ba9c7")

    def test_original_tier_contracts(self):
        self.assertEqual(sorted(tier_rows(self.expected["R4"])),
                         ["Brooklyn Nets +7", "Milwaukee Bucks +12", "Philadelphia 76ers +13"])
        self.assertEqual(sorted(tier_rows(self.expected["R3"])), ["Philadelphia 76ers +13"])

    def test_v3_push_aware_ev_matches_reported(self):
        v3, cfg = fm.load_v3()
        for model in ("R4", "R3"):
            for g in self.games:
                fc = [r for r in self.expected[model] if r["Game"] == g[1]]
                sc = fm.score_game(v3, cfg, fc[0], g)
                for (market, side), r in sc.items():
                    if not r["tier_score"]:
                        continue
                    team = g[2] if side == "Away" else g[3]
                    line = g[4] if side == "Away" else -g[4]
                    sel = f"{team} {line:+g}"
                    ev, fk = CHATGPT_REPORTED[(model, sel)]
                    self.assertAlmostEqual(r["tier_score"]["ev"], ev, delta=0.00005, msg=(model, sel))
                    self.assertAlmostEqual(r["tier_score"]["full_kelly"], fk, delta=0.00005, msg=(model, sel))
                    native = tier_rows(fc)[sel]
                    # push cancels in Kelly: V3 unconditional Kelly == frozen conditional Kelly
                    self.assertAlmostEqual(r["tier_score"]["full_kelly"], float(native["Full_Kelly"]), places=12)

    @unittest.skipUnless(MODEL_ENV, "model environment not installed (requirements-models.txt)")
    def test_frozen_scorers_reproduce_fixture(self):
        q, h = FIX / "inputs" / "2026-11-28_nba_quotes.json", FIX / "inputs" / "nba_history_through_2026-11-27.csv"
        for model in ("R4", "R3"):
            fresh, exp = fm.run_frozen(model, q, h), self.expected[model]
            self.assertEqual(len(fresh), len(exp))
            for a, b in zip(fresh, exp):
                for k in ("Game", "Market", "Selection", "Odds", "Tier", "Sizing_Status"):
                    self.assertEqual(a[k], b[k], (model, k))
                for k in ("Model_P", "EV", "Full_Kelly", "Model_Home_Margin", "Predicted_Total", "Structural_Home_Win_P"):
                    if a[k] or b[k]:
                        self.assertAlmostEqual(float(a[k]), float(b[k]), delta=1e-9, msg=(model, k))


if __name__ == "__main__":
    unittest.main()
