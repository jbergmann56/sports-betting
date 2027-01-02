import importlib.util
import unittest
from pathlib import Path


HERE = Path(__file__).resolve().parent
SPEC = importlib.util.spec_from_file_location(
    "gate", HERE / "nhl_gs_protocol_manifest_gate_20261221.py"
)
MOD = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MOD)


class GrandSalamiManifestGateTest(unittest.TestCase):
    def test_complete_control_is_eligible(self) -> None:
        result = MOD.validate_manifest(MOD.baseline_manifest())
        self.assertTrue(result["eligible"])
        self.assertEqual(result["blocked_reasons"], [])

    def test_every_mutation_fails_closed_and_retains_expected_reasons(self) -> None:
        matrix = MOD.cases()
        self.assertEqual(len(matrix), 13)
        for row in matrix[1:]:
            self.assertFalse(row["eligible"], row["case"])
            self.assertTrue(row["expected_blockers_retained"], row["case"])

    def test_compound_failure_does_not_short_circuit(self) -> None:
        row = next(x for x in MOD.cases() if x["case"].startswith("compound_"))
        self.assertEqual(len(row["expected_blockers"]), 3)
        self.assertTrue(set(row["expected_blockers"]).issubset(row["blocked_reasons"]))

    def test_summary_preserves_zero_real_evidence(self) -> None:
        summary = MOD.analyze()["summary"]
        self.assertEqual(summary["mutants"], 12)
        self.assertEqual(summary["mutants_rejected"], 12)
        self.assertEqual(summary["mutants_with_all_expected_blockers_retained"], 12)
        self.assertEqual(summary["prospective_dates_added"], 0)
        self.assertEqual(summary["real_prices_used"], 0)
        self.assertEqual(summary["outcomes_used"], 0)


if __name__ == "__main__":
    unittest.main()
