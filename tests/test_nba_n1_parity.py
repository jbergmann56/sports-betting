"""NBA migration N1: the NBA entry points agree on identical inputs (docs/migration/NBA_RUNTIME_MIGRATION_PLAN_2026-12-07.md).

Board: the verified Nov 28 native capture (fixture nba_consolidated_20261128) and the same board in the pasted
12-field JSON form. Compares

1. runtime (``nba_runtime``) pasted JSON vs captured CSV: every model field equal; only provenance differs;
2. daily pipeline sheet (``gambling daily NBA`` betsheet.csv, 54 shared columns) vs runtime rows (66 NBA columns):
   same contract x release coverage, identical P/EV/Kelly/tier on every row the frozen scorer evaluated.

Known divergences found by N1 are asserted explicitly. N2 resolved D1-D3 in the v1 row contract
(tests/test_betsheet_contract_v1.py); this test still pins the *runtime's own output*, which keeps the legacy labels
until the single writer (N4) replaces it, so it changes only then.
"""
import csv
import json
import tempfile
import unittest
from collections import Counter
from pathlib import Path

from tests.test_nba_adapter import MODEL_ENV

FIX = Path(__file__).parent / "fixtures"
GOLDEN = FIX / "nba_consolidated_20261128"
HISTORY = FIX / "nba_20261128_handoff" / "inputs" / "nba_history_through_2026-11-27.csv"
SNAPSHOT_AS_OF = "2026-11-28T15:33:34Z"   # capture manifest snapshot_as_of (min = max)
PROVENANCE_ONLY = {"Evidence Category", "Tip CT", "Verification Status", "Event ID", "Price ID", "Contract ID",
                   "Quotes SHA-256"}
MODEL_FIELDS = (("p_win", "P(Win)"), ("p_push", "P(Push)"), ("p_loss", "P(Loss)"), ("ev", "EV (per 1u risked)"),
                ("full_kelly", "Full Kelly"), ("adjusted_kelly", "Adjusted Kelly"))


def read(p):
    with open(p, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def num(x):
    return "" if x in ("", None) else f"{float(x):g}"


def daily_key(r):
    return (f"{r['away']} @ {r['home']}", r["market"], r["side"], num(r["line"]), num(r["american_odds"]),
            r["model_release_id"])


def runtime_key(r):
    return (r["Game"], r["Market"], r["Side"], num(r["Line"]), num(r["American Odds"]), r["Release ID"])


@unittest.skipUnless(MODEL_ENV, "model environment not installed (requirements-models.txt)")
class NbaN1Parity(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from gambling.pipeline import nba_runtime as rt
        cls.tmp = tempfile.TemporaryDirectory()
        root = Path(cls.tmp.name)
        now = json.loads((GOLDEN / "MANIFEST.json").read_text(encoding="utf-8"))["now_utc"][:19] + "+00:00"
        rt.score(GOLDEN / "inputs" / "quotes.csv", root / "capture", HISTORY, date="2026-11-28",
                 verification="VERIFIED", note="native capture", scored_utc=now)
        rt.score(GOLDEN / "expected" / "2026-11-28_nba_quotes.json", root / "paste", HISTORY,
                 as_of_utc=SNAPSHOT_AS_OF, verification="PROVISIONAL", note="same board pasted", scored_utc=now)
        cls.capture = read(root / "capture" / "all_scored.csv")
        cls.paste = read(root / "paste" / "all_scored.csv")
        cls.daily = read(GOLDEN / "expected" / "betsheet.csv")

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def test_paste_and_capture_differ_only_in_provenance(self):
        key = lambda r: (r["Game"], r["Market"], r["Side"], r["Line"], r["Model Name"], r["Probability Basis"])  # noqa: E731
        cap, pas = {key(r): r for r in self.capture}, {key(r): r for r in self.paste}
        self.assertEqual(set(cap), set(pas))
        self.assertEqual(len(cap), 64)
        differing = {f for k in cap for f in cap[k] if cap[k][f] != pas[k][f]}
        self.assertEqual(differing, PROVENANCE_ONLY)
        # a pasted 12-field board has no start time: stated as unknown, never invented
        self.assertEqual({r["Tip CT"] for r in self.paste}, {"UNKNOWN (not supplied)"})

    def test_daily_sheet_and_runtime_cover_the_same_contracts(self):
        broad = {runtime_key(r) for r in self.capture if r["Signal Class"] == "Broad-market research"}
        self.assertEqual({daily_key(r) for r in self.daily}, broad)
        self.assertEqual(len(broad), 60)   # 30 quoted sides x (R4 champion, R3 challenger)

    def test_evaluated_rows_identical(self):
        orig = {runtime_key(r): r for r in self.capture if r["Signal Class"] == "Original production tier"}
        scored = [r for r in self.daily if r["p_win"]]
        self.assertEqual({daily_key(r) for r in scored}, set(orig))
        for r in scored:
            o = orig[daily_key(r)]
            self.assertEqual(r["original_tier"], o["Original Tier"])
            for a, b in MODEL_FIELDS:
                self.assertLessEqual(abs(float(r[a]) - float(o[b])), 1e-15, (daily_key(r), a))
        self.assertEqual(Counter(r["status"] for r in scored),
                         Counter({"PRODUCTION_QUALIFIED": 3, "QUALIFIED_NOT_WAGER_AUTHORIZED": 1}))

    def test_quote_identity_agrees(self):
        ids = {daily_key(r): r["quote_id"] for r in self.daily}
        for r in self.capture:
            self.assertEqual(ids[runtime_key(r)], "BOVADA:" + r["Price ID"])

    def test_known_divergences(self):
        """N1 findings. When N2 resolves one, update this test in the same PR."""
        broad = {runtime_key(r): r for r in self.capture if r["Signal Class"] == "Broad-market research"}
        not_eval = [daily_key(r) for r in self.daily if r["status"] == "NOT_EVALUATED_BY_MODEL"]
        self.assertEqual(len(not_eval), 30)
        # D1: the runtime labels sides the frozen scorer never evaluated as original tier "Pass"
        self.assertEqual(Counter(broad[k]["Original Tier"] for k in not_eval), Counter({"Pass": 30}))
        # D2: same Adjusted Kelly value, two vocabularies for "not portfolio-certified"
        ak_daily = {r["adjusted_kelly_certification"] for r in self.daily if r["adjusted_kelly"]}
        ak_rt = {r["Adjusted Kelly Status"].split(":")[0] for r in self.capture
                 if r["Signal Class"] == "Original production tier"}
        self.assertEqual((ak_daily, ak_rt), ({"LEGACY_NOT_PORTFOLIO_CERTIFIED"}, {"SHADOW_ONLY"}))
        # D3: the daily sheet carries no broad V3 probability; the runtime gives one on every row (research only)
        self.assertEqual(sum(1 for r in self.daily if not r["p_win"]), 56)
        self.assertTrue(all(r["P(Win)"] for r in broad.values()))


if __name__ == "__main__":
    unittest.main()
