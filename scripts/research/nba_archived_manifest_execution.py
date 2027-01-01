"""Outcome-blind archived-manifest provenance projection, not execution certification.

Read only the selected run's manifest chunks from an immutable model snapshot.
Private paths and every non-whitelisted manifest section stay out of stdout.
"""
import argparse
from copy import deepcopy
import hashlib
import json
from pathlib import Path
import re
import sqlite3

SNAP = "ea07be6a7256e109842d756dfa8c3d560c5edae1f238de93bf788d0fc46ab36c"
MANIFEST = "2757602250b66161b0674fb75e59f698310d955d9e029fc5ee7ac8c38a67089d"
RUN = "NBA_LIVE_20261229T130617Z_2026-12-29"
COMMIT = "a49a4a255f3df1a775e8b55cc466081980d8decd"
FIELDS = ("code_commit", "code_uncommitted_changes", "r3_evidence", "model_inputs", "run_validation")
FEATURE_PINS = {
    "R3": "254005df9d13e6fc1f112848db9b55360f14c1af078e85c394d721917112de6e",
    "R4": "3093f53160e0855da80bef927d634893a4691a6a9bfda4a6d4d377807f23ed09",
}
R3_MANIFEST = "0b7a7519c686cd576fe61c1aa01672419eca87720b8f8c39b96de54ca91beb22"
R3_FORECAST = "cb37084823a84f3c3ae4552dcedd11999db20d7d5f37580e47558ca677b394ff"

def require(ok, reason):
    if not ok:
        raise ValueError(reason)

def digest(data):
    return hashlib.sha256(data).hexdigest()

def fingerprint(path, pin):
    with path.open("rb") as stream:
        actual = hashlib.file_digest(stream, "sha256").hexdigest()
    require(actual == pin, "snapshot fingerprint")
    return actual

def project(raw):
    require(digest(raw) == MANIFEST, "manifest fingerprint")
    obj = json.loads(raw)
    # Never traverse non-whitelisted sections.
    return {key: obj[key] for key in FIELDS}

def summarize(q):
    require(set(q) == set(FIELDS), "whitelist scope")
    require(q["code_commit"] == COMMIT, "recorded commit")
    dirty = q["code_uncommitted_changes"]
    require(dirty is None or
            (type(dirty) is list and all(type(v) is str for v in dirty)),
            "dirty field type")
    r3 = q["r3_evidence"]
    require(r3["release_manifest_sha256"] == R3_MANIFEST, "R3 manifest declaration")
    require(r3["forecasts_sha256"] == R3_FORECAST, "R3 forecast declaration")
    require(type(r3["wagering_authorized"]) is bool, "authorization type")
    models = {}
    for model, pin in FEATURE_PINS.items():
        value = q["model_inputs"][model]
        require(value["sha256"] == pin, "feature declaration")
        require(type(value["games"]) is int and type(value["features"]) is int,
                "feature count type")
        models[model] = {k: value[k] for k in (
            "status", "sha256", "games", "features", "max_abs_diff_vs_scorer")}
    validation = q["run_validation"]
    # Explicit output keys: no local release_dir, raw paths, account sections.
    return {
        "recorded_code_commit": q["code_commit"],
        "tracked_dirty_state": "UNKNOWN" if dirty is None else "RECORDED_LIST",
        "tracked_dirty_file_count": None if dirty is None else len(dirty),
        "recorded_r3": {k: r3[k] for k in (
            "status", "release_id", "release_manifest_sha256",
            "forecasts_sha256", "wagering_authorized")},
        "recorded_model_inputs": models,
        "recorded_run_validation": {k: validation[k] for k in (
            "frozen_release_hashes", "history_days_before_slate",
            "quote_source", "quote_freshness", "v1_contract", "dual_run")},
        "scope": list(FIELDS),
        "actual_default_launcher_use_verified": False,
        "actual_executed_local_bytes_authenticated": False,
        "historical_feature_availability_authenticated": False,
        "admissions": 0, "grades": 0, "untouched": 0,
    }

def controls(q, raw, path):
    tests = {}
    cases = []
    bad = deepcopy(q); bad["code_commit"] = "0" * 40
    cases.append(("wrong_recorded_commit", lambda: summarize(bad)))
    bad_dirty = deepcopy(q); bad_dirty["code_uncommitted_changes"] = "[]"
    cases.append(("dirty_string_not_empty_list", lambda: summarize(bad_dirty)))
    missing = deepcopy(q); del missing["code_uncommitted_changes"]
    cases.append(("missing_dirty_field", lambda: summarize(missing)))
    bad_feature = deepcopy(q); bad_feature["model_inputs"]["R3"]["sha256"] = "0" * 64
    cases.append(("changed_feature_declaration", lambda: summarize(bad_feature)))
    leak = deepcopy(q); leak["excluded_synthetic_field"] = {"secret": "fictional"}
    cases.append(("projection_scope_expansion", lambda: summarize(leak)))
    cases.append(("changed_manifest_bytes", lambda: project(raw + b" ")))
    cases.append(("wrong_actual_snapshot_pin", lambda: fingerprint(path, "0" * 64)))
    for name, operation in cases:
        try:
            operation()
        except ValueError:
            tests[name] = True
        else:
            raise AssertionError(name)
    return tests

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--snapshot", required=True)
    parser.add_argument("--private-projection", required=True)
    args = parser.parse_args()
    path = Path(args.snapshot)
    before = fingerprint(path, SNAP)
    db = sqlite3.connect(path.resolve().as_uri() + "?mode=ro&immutable=1", uri=True)
    db.execute("pragma query_only=on")
    require(db.execute("pragma query_only").fetchone()[0] == 1, "query_only")
    try:
        rows = db.execute(
            "SELECT source_sha256 FROM md_run_inputs WHERE run_id=? AND stage_path=?",
            (RUN, "manifest.json")).fetchall()
        require(rows == [(MANIFEST,)], "selected registered manifest")
        raw = b"".join(row[0] for row in db.execute(
            "SELECT data FROM md_source_file_chunks WHERE sha256=? ORDER BY chunk_no",
            (MANIFEST,)))
    finally:
        db.close()
    q = project(raw)
    result = summarize(q)
    result["negative_controls"] = controls(q, raw, path)
    encoded = json.dumps(q, sort_keys=True, separators=(",", ":")).encode()
    private = Path(args.private_projection)
    private.write_bytes(encoded)
    private.chmod(0o600)
    result.update({
        "run_id": RUN, "snapshot_sha256": SNAP, "manifest_sha256": MANIFEST,
        "manifest_bytes": len(raw), "selected_manifests": 1,
        "whitelist_field_count": len(FIELDS),
        "private_projection_sha256": digest(encoded),
        "immutable_before_after_sha": before == fingerprint(path, SNAP),
        "scorer_executed": False,
        "interpretation": "Recorded metadata only. Empty tracked dirty list excludes untracked files and is not execution-time attestation. Run validation labels do not identify actual callback/default launcher use. Feature snapshots are separate prediction-checked replays. Original fitting/selection/nested execution and availability remain open.",
    })
    print(json.dumps(result, indent=2))

if __name__ == "__main__":
    main()
