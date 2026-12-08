"""Exercise R13 conversion and shared pricing with synthetic quote identities.

These fixtures are not authenticated Bovada observations or production inputs.
"""
import unittest
from gambling.betsheets.ncaafb.r13_adapter import convert, CHAMPION_LABEL
from gambling.betsheets.ncaafb.r13_contract_audit import KEY
from gambling.scoring.sheet import assemble

SHADOW = "NCAAFB-KEYAWARE-COHERENT-SLOPE-MLE-SHADOW-v3-20261119"

def fixture(**changes):
    row = dict(date="2026-11-28", tip="2026-11-28 13:00 CT",
               matchup="Army @ Rice", period="Full game", market="Spread",
               side="Away", selection="Army", line="-4.5", odds="-105",
               model_version=SHADOW, tier="Research only", production="NO",
               p_win="0.48457762405704735", p_push="0.0",
               ev="-0.053919876841002745", full_kelly="0.0",
               status="RESEARCH_ONLY")
    row.update(changes)
    identity = {k: row[k] for k in KEY}
    identity.update(event_id="TEST-EVENT", quote_id="TEST-QUOTE",
                    start_utc="2026-11-28T19:00:00Z",
                    quote_as_of_utc="2026-11-28T18:00:00Z")
    return row, identity

class R13AdapterTests(unittest.TestCase):
    def sheet(self, row, identity):
        q, s, ext, report = convert([row], [identity])
        self.assertEqual(len(q), 1)
        self.assertEqual(len(s), 1)
        self.assertFalse(report["production_authorized"])
        out = assemble(q, s, authority=None)
        self.assertEqual(len(out), 1)
        self.assertNotEqual(out[0]["status"], "PRODUCTION_QUALIFIED")
        return out[0], ext

    def test_shadow_reference(self):
        row, identity = fixture()
        out, _ = self.sheet(row, identity)
        self.assertAlmostEqual(out["ev"], float(row["ev"]), places=12)
        self.assertEqual(out["full_kelly"], 0)
        self.assertEqual(out["p_push"], 0)
        self.assertIsNone(out["adjusted_kelly"])

    def test_integer_push(self):
        row, identity = fixture(line="3", p_win=".5", p_push=".1", odds="100", ev=".1")
        out, _ = self.sheet(row, identity)
        self.assertAlmostEqual(out["ev"], .1)
        self.assertAlmostEqual(out["full_kelly"], 1/9)

    def test_conditional_integer(self):
        row, identity = fixture(model_version=CHAMPION_LABEL, tier="B provisional",
                                line="3", odds="100", p_win="", p_push="",
                                conditional_probability=".55", conditional_ev=".1", ev="")
        out, _ = self.sheet(row, identity)
        self.assertEqual(out["probability_basis"], "CONDITIONAL_DECISIVE")
        self.assertIsNone(out["p_push"])
        self.assertAlmostEqual(out["ev"], .1)

    def test_pfpa_zero(self):
        row, identity = fixture(model_version="EXISTING-OU-RESEARCH-UNCHANGED",
                                market="Total", side="Under", selection="Under",
                                line="56.5", odds="-110", tier="Lean", p_win=str(54/99),
                                p_push="0", adjusted_kelly="0", baseline_status="NO_FORECAST_MATCH")
        out, ext = self.sheet(row, identity)
        self.assertAlmostEqual(out["ev"], .041322314049586695)
        self.assertEqual(out["adjusted_kelly"], 0)
        self.assertEqual(next(iter(ext.values()))["baseline_status"], "NO_FORECAST_MATCH")

    def test_missing_identity(self):
        row, _ = fixture()
        q, s, _, report = convert([row], [])
        self.assertEqual((q, s), ([], []))
        self.assertEqual(report["coverage"]["IDENTITY_NOT_SUPPLIED"], 1)

    def test_second_half(self):
        row, identity = fixture(period="2H")
        q, s, _, report = convert([row], [identity])
        self.assertEqual((q, s), ([], []))
        self.assertEqual(report["coverage"]["PERIOD_NOT_REPRESENTABLE"], 1)

    def test_post_start(self):
        row, identity = fixture()
        identity["quote_as_of_utc"] = identity["start_utc"]
        q, s, _, report = convert([row], [identity])
        self.assertEqual((q, s), ([], []))
        self.assertEqual(report["coverage"]["QUOTE_NOT_PREGAME"], 1)

    def test_duplicate_rejected(self):
        row, identity = fixture()
        with self.assertRaises(ValueError):
            convert([row, row], [identity])

    def test_production_rejected(self):
        row, identity = fixture(production="YES")
        with self.assertRaises(ValueError):
            convert([row], [identity])

    def test_champion_substitution_rejected(self):
        row, identity = fixture()
        with self.assertRaises(ValueError):
            convert([row], [identity], champion_label="ARBITRARY")

if __name__ == "__main__":
    unittest.main()
