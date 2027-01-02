"""Read-only trace of two Oct 24 freeze references; never run archived code."""
import ast
import collections
import csv
import hashlib
import io
import json
from pathlib import Path

PINS = {
    "NBA_V27_2026_10_24_PREGAME_FREEZE_MANIFEST.json": "32271aaddc6378c017c56ac04de76e8fa4d6829b870c839df00f8041f9835acc",
    "nba_v27_oct24_verified_board.py": "a213256e3c8c34577dbdc8f66eaef762890c70a7b8c017e0f11f706961b5cde3",
    "NBA_V27_1_RECONCILED_CHRONOLOGY_10252.csv": "0ef20ced8cf7891186020dd7066d7c5166c23d946b68f0ffc32effde7f5a945f",
    "NBA_V27_1_OCT24_DUAL_MODEL_SCORING_REPLAY.csv": "831d8c96f5d1dde41efe5ac99a9c67c8a4a03942cded65af6eaf0817f25eb975",
}
ROUTES = {
    "chronology_sha256": ("HIST", "NBA_V27_1_RECONCILED_CHRONOLOGY_10252.csv"),
    "prior_replay_sha256": ("REPLAY", "NBA_V27_1_OCT24_DUAL_MODEL_SCORING_REPLAY.csv"),
}

def verify(blobs):
    if set(blobs) != set(PINS):
        raise ValueError("Exact four-source scope required")
    for name, digest in PINS.items():
        if hashlib.sha256(blobs[name]).hexdigest() != digest:
            raise ValueError("Source pin failed: " + name)
    manifest = json.loads(blobs["NBA_V27_2026_10_24_PREGAME_FREEZE_MANIFEST.json"])
    tree = ast.parse(blobs["nba_v27_oct24_verified_board.py"])
    assignments = {
        target.id: node.value
        for node in tree.body if isinstance(node, ast.Assign)
        for target in node.targets if isinstance(target, ast.Name)
    }
    definition = assignments["manifest"]
    fields = {key.value: value for key, value in zip(definition.keys, definition.values)}
    for field, (variable, basename) in ROUTES.items():
        path = assignments[variable]
        if not (isinstance(path, ast.BinOp) and isinstance(path.op, ast.Div)
                and isinstance(path.left, ast.Name) and path.left.id == "B"
                and isinstance(path.right, ast.Constant) and path.right.value == basename):
            raise ValueError("Producer route failed")
        expected = ast.parse("hashlib.sha256(" + variable + ".read_bytes()).hexdigest()", mode="eval").body
        if ast.dump(fields[field]) != ast.dump(expected):
            raise ValueError("Producer digest expression failed")
        if manifest[field] != PINS[basename]:
            raise ValueError("Manifest reference failed")
    chronology = list(csv.DictReader(io.StringIO(blobs[ROUTES["chronology_sha256"][1]].decode("utf-8-sig"))))
    replay = list(csv.DictReader(io.StringIO(blobs[ROUTES["prior_replay_sha256"][1]].decode("utf-8-sig"))))
    if len(chronology) != 10252 or len({r["game_key"] for r in chronology}) != 10252:
        raise ValueError("Chronology key scope")
    dates = [r["date"] for r in chronology]
    if min(dates) != "2018-10-16" or max(dates) != manifest["cutoff"] or any(d >= manifest["date"] for d in dates):
        raise ValueError("Chronology date scope")
    methods = dict(collections.Counter(r["method"] for r in replay))
    if (len(replay) != 48 or len({r["game"] for r in replay}) != 8
            or methods != {"NEW_EXPANDING_FIT_2026": 24, "FROZEN_V27_PARAMS_REBUILT_FEATURES": 24}):
        raise ValueError("Replay scope")
    return {
        "classification": "REFERENCE_IDENTITY_VERIFIED_NOT_ORIGINAL_FIT_CERTIFICATION",
        "source_pins": [{"name": n, "sha256": PINS[n], "bytes": len(blobs[n])} for n in PINS],
        "producer_ast_routes": {k: {"variable": v, "basename": n, "hash_match": True} for k, (v, n) in ROUTES.items()},
        "chronology": {"rows": len(chronology), "unique_game_keys": 10252, "date_min": min(dates), "date_max": max(dates),
                       "columns": list(chronology[0]),
                       "declared_holdout_flags": dict(collections.Counter(r["holdout_flag"] for r in chronology)),
                       "declared_market_eligible_flags": dict(collections.Counter(r["market_model_eligible"] for r in chronology))},
        "replay": {"rows": len(replay), "unique_games": 8, "methods": methods,
                   "columns": list(replay[0]),
                   "market_counts": dict(collections.Counter(r["market"] for r in replay)),
                   "status_counts": dict(collections.Counter(r["status"] for r in replay))},
        "manifest": {k: manifest[k] for k in ("date", "cutoff", "generated_utc", "historical_games", "slate_games", "market_rows",
                    "user_supplied_quotes_no_timestamps", "original_frozen_game_level_feature_parity")},
        "original_fit_membership_verified": False,
        "original_selection_clock_verified": False,
        "new_certified_untouched_pairs": 0,
        "model_metrics_computed": False,
        "archived_code_executed": False,
    }

def run(directory):
    root = Path(directory)
    blobs = {name: (root / name).read_bytes() for name in PINS}
    result = verify(blobs)
    rejected = []
    # Each private artifact must fail closed on byte mutation.
    for name in PINS:
        changed = dict(blobs)
        changed[name] += b"\n"
        try:
            verify(changed)
        except ValueError:
            rejected.append(name)
        else:
            raise RuntimeError("Mutated source accepted")
    try:
        verify({name: b for name, b in blobs.items() if name != next(iter(PINS))})
    except ValueError:
        rejected.append("missing-source")
    else:
        raise RuntimeError("Missing source accepted")
    result["negative_controls"] = {"rejected": rejected, "passed": len(rejected)}
    return result

if __name__ == "__main__":
    import sys
    print(json.dumps(run(sys.argv[1]), indent=2, sort_keys=True))
