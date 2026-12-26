"""Golden fixture NBA_CONSOLIDATED_20261128: the consolidated daily NBA betsheet (R4 + R3 + V3).

Inputs: the verified native Bovada capture 20261128T154022Z_b11a20 and the Nov 27 history used by the ChatGPT
handoff fixture. Expected outputs were produced by the real pin-verified frozen R4 and R3 scorers through
``run_nba_daily`` (see the fixture MANIFEST.json).

* Without the model environment: the frozen forecasts are injected and every pipeline output (betsheet.csv,
  fullmarket.csv) must preserve exact categorical and strict numerical parity.
* With it: the frozen scorers are re-executed and must reproduce the expected forecasts and sheets (1e-9;
  the scorers stamp their own run time).
"""
import csv
import hashlib
import json
import math
import tempfile
import unittest
from datetime import datetime
from pathlib import Path

from gambling.models.nba import fullmarket as fm
from gambling.pipeline.nba import run_nba_daily
from tests.test_nba_adapter import MODEL_ENV, registry_authority

# A pipeline regression fixture (not an archived-scorer replay, so not under tests/golden/fixtures).
FIX = Path(__file__).parent / "fixtures" / "nba_consolidated_20261128"
MAN = json.loads((FIX / "MANIFEST.json").read_text(encoding="utf-8"))
HISTORY = (FIX / MAN["history"]["path"]).resolve()
NOW = datetime.fromisoformat(MAN["now_utc"])
STAMPS = {"Frozen_UTC", "score_as_of_utc"}


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def read(p):
    with open(p, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def expected(name):
    return read(FIX / "expected" / name)


def cash_reporting_reference(rows):
    """Project the immutable pre-cash-policy fixture into the new reporting schema."""
    out = []
    rename = {"Historical Hypothetical P&L (units)": "Historical Backtest Cash P&L ($)",
              "Historical Hypothetical P&L per Bet (units)": "Historical Backtest Cash P&L per Bet ($)",
              "Prospective Paper P&L (units)": "Prospective Paper Cash P&L ($)"}
    cash = {"Total Profit/Loss", "Profit/Loss per Bet", *rename.values(),
            "Actual Attributable P&L ($)", "Actual Wager Count"}
    for row in rows:
        projected = {}
        for k, v in row.items():
            k = rename.get(k, k)
            if k == "Actual Attribution Basis":
                v = "accounts database not supplied"
            projected[k] = "UNAVAILABLE" if k in cash else v
            if k == "Dunks & Threes Status":
                projected["Forecast Card EV"] = ""
                projected["Forecast Card Status"] = (
                    "UNAVAILABLE: no contemporaneous Forecast Card capture for this run (public theforecastcard.com "
                    "page; no page saved or fetched for this run)")
                projected["Hoops EV"] = ""
                projected["Hoops Status"] = "UNAVAILABLE: no contemporaneous documented Hoops probabilities supplied"
            if k == "Actual Attributable P&L ($)":
                projected["Actual Attributable P&L per Bet ($)"] = "UNAVAILABLE"
        out.append(projected)
    return out


class ConsolidatedGolden(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.auth = registry_authority()

    def run_pipeline(self, root, **kw):
        return run_nba_daily("2026-11-28", FIX / "inputs" / "quotes.csv", root, None, base_history=HISTORY,
                             authority=self.auth, now=NOW, **kw)

    def test_fixture_integrity(self):
        self.assertEqual(sha(FIX / "inputs" / "quotes.csv"), MAN["capture"]["sha256"])
        self.assertTrue(MAN["capture"]["sha256"].startswith("2d4d8bb951f7a395"))
        self.assertEqual(sha(HISTORY), MAN["history"]["sha256"])
        for name, h in MAN["expected_sha256"].items():
            self.assertEqual(sha(FIX / "expected" / name), h, name)
        self.assertEqual(MAN["releases"]["R3"]["manifest_sha256"], fm.PINNED_MANIFEST["R3"])
        self.assertEqual(MAN["releases"]["R4"]["manifest_sha256"], fm.PINNED_MANIFEST["R4"])

    def test_r3_shadow_under_keeps_only_broad_probability(self):
        # Synthetic structural forecast on a copy of the fixture. A gap over
        # ten points activates V3's tier rule but R3 supplies no native P.
        r3 = expected("forecasts_r3.csv")
        game = r3[0]["Game"]
        for row in r3:
            if row["Game"] == game:
                row["Predicted_Total"] = str(float(row["Market_Total"]) - 11)
                if row["Market"] == "Total":
                    row.update(Tier="Shadow", Model_P="", EV="", Reason="Under rule moved to shadow")
        with tempfile.TemporaryDirectory() as tmp:
            result = self.run_pipeline(Path(tmp), scorer=lambda q, h: expected("forecasts.csv"),
                                       r3_scorer=lambda q, h: r3)
            run = Path(result["run_dir"])
            rows = read(run / "betsheet_v1.csv")
            self.assertEqual(len(rows), 60)
            under = [r for r in rows if r["model_release_id"] == fm.RELEASE_ID["R3"]
                     and r["side"] == "Under" and f"{r['away']} @ {r['home']}" == game]
            self.assertEqual(len(under), 1)
            row = under[0]
            self.assertEqual(row["original_tier"], "Shadow")
            self.assertEqual(row["release_wager_authorized"], "False")
            for field in ("p_win", "ev", "full_kelly", "adjusted_kelly"):
                self.assertEqual(row[field], "", field)
            self.assertTrue(row["research_p_win"])
            self.assertTrue(row["research_ev"])
            self.assertEqual([r["Signal Class"] for r in read(run / "fullmarket.csv")
                              if r["Game"] == game and r["Release ID"] == fm.RELEASE_ID["R3"]
                              and r["Market"] == "Total" and r["Side"] == "Under"],
                             ["Broad-market research"])

    def test_injected_forecasts_reproduce_outputs_cross_platform(self):
        with tempfile.TemporaryDirectory() as tmp:
            m = self.run_pipeline(Path(tmp), scorer=lambda q, h: expected("forecasts.csv"),
                                  r3_scorer=lambda q, h: expected("forecasts_r3.csv"))
            run = Path(m["run_dir"])
            self.assertEqual(sha(run / "inputs" / "2026-11-28_nba_quotes.json"),
                             MAN["expected_sha256"]["2026-11-28_nba_quotes.json"])
            for name in ("forecasts.csv", "forecasts_r3.csv"):
                self.assertEqual(sha(run / name), MAN["expected_sha256"][name], name)
            for name in ("betsheet.csv", "fullmarket.csv"):
                got, want = read(run / name), expected(name)
                if name == "fullmarket.csv":
                    want = cash_reporting_reference(want)
                self.assertEqual(len(got), len(want), name)
                for g, w in zip(got, want):
                    self.assertEqual(list(g), list(w), name)
                    for k in w:
                        if g[k] == w[k]:
                            continue
                        # Only continuous numerical output may differ; all metadata and IDs stay exact.
                        if k not in {"p_win", "p_loss", "p_push", "p_win_given_decisive", "ev", "legacy_ev", "full_kelly", "adjusted_kelly", "EV (per 1u risked)", "EV | Decisive (conditional)", "Full Kelly", "Adjusted Kelly", "P(Win)", "P(Loss)", "P(Push)", "P(Win | Decisive)", "P(Win|Decisive)", "Break-even P(Win|Decisive)", "Probability Edge", "Frozen Scorer EV (cond. non-push)", "Structural Home Win P", "Edge Metric", "Model Home Margin", "Model Total"}:
                            self.fail(f"{name} {k}: {g[k]!r} != {w[k]!r}")
                        self.assertTrue(math.isclose(float(g[k]), float(w[k]), rel_tol=0, abs_tol=1e-9), (name, k, g[k], w[k]))
            self.assertEqual(m["r3_evidence"]["status"], "SCORED_UNCERTIFIED")
            self.assertEqual(m["full_market"]["release_id"], fm.V3_RELEASE_ID)

    def test_sheet_content(self):
        sheet = expected("betsheet.csv")
        self.assertEqual(len(sheet), 60)                           # 5 games x 6 sides x (R4, R3)
        prod = sorted(r["selection"] + " " + r["line"] for r in sheet if r["status"] == "PRODUCTION_QUALIFIED")
        self.assertEqual(prod, ["Brooklyn Nets 6.5", "Milwaukee Bucks 12.0", "Philadelphia 76ers 13.0"])
        self.assertTrue(all(r["model_release_id"] == fm.RELEASE_ID["R4"] for r in sheet
                            if r["status"] == "PRODUCTION_QUALIFIED"))
        r3 = [r for r in sheet if r["model_release_id"] == fm.RELEASE_ID["R3"]]
        self.assertEqual(len(r3), 30)
        self.assertEqual({r["status"] for r in r3 if r["original_tier"] in ("B", "B+")}, {"QUALIFIED_NOT_WAGER_AUTHORIZED"})
        for r in sheet:
            if r["model_status"] in ("SCORED", "CONDITIONAL_SCORED"):
                # every scored row has a known push probability: primary EV is unconditional
                self.assertEqual((r["model_status"], r["ev_basis"]), ("SCORED", "UNCONDITIONAL"))
            if r["push_probability_status"] == "MODEL":     # integer line: V3 push, conditional kept beside it
                pp, pw, pwd = float(r["p_push"]), float(r["p_win"]), float(r["p_win_given_decisive"])
                self.assertAlmostEqual(pw, (1 - pp) * pwd, places=12)
                b = 100 / abs(float(r["american_odds"]))
                self.assertAlmostEqual(float(r["ev"]), b * pw - (1 - pp - pw), places=12)
                if r["legacy_ev"]:   # frozen scorer's own EV, where it reported one, is conditional on decisive
                    self.assertAlmostEqual(float(r["legacy_ev"]), b * pwd - (1 - pwd), places=9)
        mil = next(r for r in sheet if r["selection"] == "Milwaukee Bucks" and r["market"] == "Spread"
                   and r["model_release_id"] == fm.RELEASE_ID["R4"])
        self.assertAlmostEqual(float(mil["ev"]), 0.0406, delta=0.00005)          # ChatGPT handoff, push-aware
        self.assertAlmostEqual(float(mil["legacy_ev"]), 0.042146, delta=0.000001)  # frozen scorer, conditional

    def test_fullmarket_content(self):
        rows = expected("fullmarket.csv")
        self.assertEqual(len(rows), 64)                            # (30 broad + tier rows) per model
        self.assertEqual({r["Release ID"] for r in rows}, set(fm.RELEASE_ID.values()))
        self.assertEqual({r["Probability Framework"] for r in rows}, {f"{fm.V3_LABEL} ({fm.V3_RELEASE_ID})"})
        self.assertEqual({r["Native Tier Check"] for r in rows}, {"MATCH"})
        for r in rows:
            if r["Release ID"] == fm.RELEASE_ID["R3"]:   # R4 segment performance is never assigned to R3
                self.assertEqual((r["Total Profit/Loss"], r["Historical Sample Size"]), ("UNAVAILABLE", "UNAVAILABLE"))
                self.assertFalse(r["Production Qualification"].startswith("PRODUCTION"))
        sheet = {(r["model_release_id"], r["event_id"], r["market"], r["side"]): r for r in expected("betsheet.csv")}
        for r in rows:   # the two outputs agree on the original-tier contracts
            if r["Signal Class"].startswith("Original"):
                eid = r["Contract ID"].split("|")[0]
                s = sheet[(r["Release ID"], eid, r["Market"], r["Side"])]
                self.assertAlmostEqual(float(r["EV (per 1u risked)"]), float(s["ev"]), places=12)
                self.assertAlmostEqual(float(r["Full Kelly"]), float(s["full_kelly"]), places=12)

    def test_workbook_path_uses_the_same_run_outputs(self):
        """nba_fullmarket.build on the daily run: same R3 forecasts (hash-checked), identical full-market rows."""
        from gambling.pipeline import nba_fullmarket as fmp
        with tempfile.TemporaryDirectory() as tmp:
            m = run_nba_daily("2026-11-28", FIX / "inputs" / "quotes.csv", Path(tmp), None, base_history=HISTORY,
                              now=NOW, scorer=lambda q, h: expected("forecasts.csv"),
                              r3_scorer=lambda q, h: expected("forecasts_r3.csv"))
            run = Path(m["run_dir"])
            res = fmp.build([(run, "A", "VERIFIED", "native Bovada capture")], Path(tmp) / "wb", check_r4=False,
                            scored_utc=NOW.isoformat(timespec="seconds"))
            status = {s["Item"]: s["Value"] for s in res["manifest"]["status"]}
            self.assertTrue(status["A: R3 forecasts"].startswith("RUN_FOLDER"))
            self.assertEqual(sha(Path(tmp) / "wb" / "all_scored.csv"), sha(run / "fullmarket.csv"))
            self.assertTrue(all(r["Production Qualification"].startswith(("QUALIFIED_REGISTRY_NOT_SUPPLIED",
                                                                          "BROAD", "QUALIFIED_TIER_NO", "SHADOW"))
                                for r in res["rows"]))   # no registry, no production status
            (run / "forecasts_r3.csv").write_text("tampered", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "hash differs from the run manifest"):
                fmp.build([(run, "A", "VERIFIED", "x")], Path(tmp) / "wb2", check_r4=False)

    @unittest.skipUnless(MODEL_ENV, "model environment not installed (requirements-models.txt)")
    def test_frozen_scorers_reproduce_the_fixture(self):
        with tempfile.TemporaryDirectory() as tmp:
            run = Path(self.run_pipeline(Path(tmp))["run_dir"])
            for name in ("forecasts.csv", "forecasts_r3.csv", "betsheet.csv", "fullmarket.csv"):
                got, want = read(run / name), expected(name)
                if name == "fullmarket.csv":
                    want = cash_reporting_reference(want)
                self.assertEqual(len(got), len(want), name)
                for g, w in zip(got, want):
                    for k in w:
                        if k in STAMPS or g[k] == w[k]:
                            continue
                        try:
                            self.assertLessEqual(abs(float(g[k]) - float(w[k])), 1e-9, (name, k, g[k], w[k]))
                        except ValueError:
                            self.fail(f"{name} {k}: {g[k]!r} != {w[k]!r}")


if __name__ == "__main__":
    unittest.main()
