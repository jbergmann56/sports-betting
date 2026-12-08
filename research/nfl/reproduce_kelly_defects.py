"""Reproduce the two CP47 defects from the checksum-pinned private archive.

Only the synthetic prefix of the original audit is executed. Its later
hardcoded real-ledger audit is deliberately excluded; archived actual gate
counts are not asserted by this run. No original source bytes are edited.
"""
import argparse
import contextlib
import hashlib
import io
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import zipfile

import numpy as np

from research.nfl.keyed_kelly import optimize_keyed_scenarios

ARCHIVE_SHA = "516fa9be722d76a14e2ad7d57702db5a5ea4820d3435d1856cf68e5273d8c6c2"
AUDIT_SHA = "38788a3e960e825f5695f52d82a5f109266e60f94b10421948b775a28c98e48c"
SOURCE_SHA = "9bd4d4535de6af1c8da96ac240d68f12838e22801618fc9862a977e5e8c6b3e2"


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def exact_case(exposure=0., contracts=("one",), probabilities=None):
    returns = {"win": 10/11, "push": 0., "loss": -1.}
    return dict(
        scenario_ids=list(returns), contract_ids=list(contracts),
        probabilities_by_scenario=probabilities or {"win": .55, "push": .05, "loss": .4},
        returns_by_scenario={s: {c: r for c in contracts} for s, r in returns.items()},
        existing_returns_by_scenario={s: exposure*r for s,r in returns.items()},
        calibration_validated=True)


def reproduce(archive):
    archive = Path(archive)
    raw = archive.read_bytes()
    if sha(raw) != ARCHIVE_SHA:
        raise ValueError("ARCHIVE_HASH_MISMATCH")
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        audit = z.read("audit.py")
        source = z.read("recovered_sizing/nfl_calibration_v2.py")
        if sha(audit) != AUDIT_SHA or sha(source) != SOURCE_SHA:
            raise ValueError("SOURCE_HASH_MISMATCH")
        members = ("audit.py", "nfl_sizing_gate.py", "test_nfl_sizing_gate.py",
                   "recovered_sizing/nfl_calibration_v2.py")
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            for name in members:
                target = root / name
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_bytes(z.read(name))
            env = dict(os.environ, OPENBLAS_NUM_THREADS="1")
            test = subprocess.run(
                [sys.executable, "-m", "unittest", "-v", "test_nfl_sizing_gate"],
                cwd=root, env=env, capture_output=True, text=True)
            if test.returncode:
                raise RuntimeError(test.stdout + test.stderr)
            log = test.stdout + test.stderr
            if "Ran 7 tests" not in log or not log.rstrip().endswith("OK"):
                raise RuntimeError("UNEXPECTED_ORIGINAL_TEST_COUNT")
            # Exact audit statements through both defect assertions; exclude
            # all real-ledger reads and original validation.json writes.
            prefix = audit.decode().split("# Frozen gate on actual archived records,")[0]
            if len(prefix) == len(audit.decode()):
                raise ValueError("AUDIT_BOUNDARY_NOT_FOUND")
            namespace = {"__file__": str(root/"audit.py"), "__name__": "__cp47_synthetic__"}
            sys.path.insert(0, str(root))
            try:
                with contextlib.redirect_stdout(io.StringIO()):
                    exec(compile(prefix, str(root/"audit.py"), "exec"), namespace)
            finally:
                sys.path.pop(0)
    original = {key: namespace[key] for key in
                ("base", "same", "ind", "aligned", "misaligned", "duplicate")}
    exact = float(namespace["exact"])
    a = original["aligned"]["fractions"]["one"]
    wrong = original["misaligned"]["fractions"]["one"]
    # The candidate receives the same sampled marginals as the original base.
    counts = np.bincount(namespace["ix"], minlength=3) / namespace["N"]
    sampled_p = dict(zip(("win", "push", "loss"), counts.tolist()))
    sampled = optimize_keyed_scenarios(**exact_case(probabilities=sampled_p))
    sampled_exposure = optimize_keyed_scenarios(**exact_case(.04, probabilities=sampled_p))
    true_base = optimize_keyed_scenarios(**exact_case())
    true_exposure = optimize_keyed_scenarios(**exact_case(.04))
    reorder = exact_case(.04)
    reorder["existing_returns_by_scenario"] = dict(reversed(list(reorder["existing_returns_by_scenario"].items())))
    reorder["scenario_ids"].reverse()
    permuted = optimize_keyed_scenarios(**reorder)
    try:
        optimize_keyed_scenarios(**exact_case(contracts=("duplicate", "duplicate")))
    except ValueError as error:
        duplicate_rejection = str(error)
    else:
        raise AssertionError("DUPLICATE_IDS_NOT_REJECTED")
    unique = optimize_keyed_scenarios(**exact_case(contracts=("ml", "spread")))
    scalar_return = namespace["R"][namespace["ix"], 0]
    correct_existing = namespace["e"]
    def aligned_growth(f):
        return float(np.log(1 + correct_existing + scalar_return*f).mean())
    result = {
        "schema_version": 1, "run_id": "NFL_KELLY_DEFECT_REPRODUCTION_20261204",
        "scope": "SYNTHETIC_ONLY_NO_ACTUAL_ALLOCATION",
        "archive_sha256": ARCHIVE_SHA, "audit_sha256": AUDIT_SHA,
        "optimizer_source_sha256": SOURCE_SHA,
        "original_tests": {"passed": 7, "failures": 0, "log": log},
        "original_synthetic_draws_per_case": namespace["N"],
        "original_synthetic_cases": original,
        "reversed_exposure": {
            "aligned_fraction": a, "misaligned_fraction": wrong,
            "absolute_fraction_error": wrong-a,
            "aligned_expected_log_growth": aligned_growth(a),
            "misaligned_fraction_evaluated_on_correct_exposure": aligned_growth(wrong),
            "growth_loss_on_correct_exposure": aligned_growth(a)-aligned_growth(wrong)},
        "duplicate_ids": {
            "input_contract_count": 2, "returned_key_count": len(original["duplicate"]["fractions"]),
            "returned_fraction_sum": sum(original["duplicate"]["fractions"].values()),
            "internal_total_inferred_from_loss_state": 1-original["duplicate"]["minimum_bankroll_multiple"]},
        "candidate_exact": {
            "analytical_single_fraction": exact,
            "single": true_base, "same_contract_existing_004": true_exposure,
            "permuted": permuted, "duplicate_id_rejection": duplicate_rejection,
            "two_unique_identical_contracts": unique},
        "candidate_same_sample": {
            "probabilities": sampled_p, "single": sampled, "existing_004": sampled_exposure,
            "base_fraction_difference": sampled["fractions"]["one"]-original["base"]["fractions"]["one"],
            "existing_fraction_difference": sampled_exposure["fractions"]["one"]-a},
        "original_archive_unchanged": sha(archive.read_bytes()) == ARCHIVE_SHA,
        "actual_ledger_gate_rerun": False, "frozen_authority_payloads_reverified": False,
        "real_allocation_computed": False, "prospective_forecasts_added": 0,
        "production_authority": False, "wagering_authorized": False}
    if not result["original_archive_unchanged"]:
        raise ValueError("ARCHIVE_CHANGED")
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archive", required=True)
    parser.add_argument("--output", required=True)
    args = parser.parse_args()
    result = reproduce(args.archive)
    with open(args.output, "x", encoding="utf-8") as output:
        json.dump(result, output, indent=2, allow_nan=False)
        output.write("\n")
    print(json.dumps({
        "original_tests": 7, "reversed_exposure": result["reversed_exposure"],
        "duplicate_ids": result["duplicate_ids"],
        "same_sample_parity": result["candidate_same_sample"]["base_fraction_difference"],
        "exact_candidate_fraction": result["candidate_exact"]["single"]["fractions"]["one"],
        "exact_candidate_existing_fraction": result["candidate_exact"]["same_contract_existing_004"]["fractions"]["one"],
        "archive_unchanged": result["original_archive_unchanged"]}, indent=2))
