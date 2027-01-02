"""Bounded recorded registration/origin check. No source bodies or outcomes are queried."""
from copy import deepcopy
import argparse, hashlib, json
from pathlib import Path
import nba_recorded_registration_report as recorded
import nba_prospective_admission as a

RUN = "NBA_LIVE_20261229T130617Z_2026-12-29"
SNAPSHOT_SHA = "ea07be6a7256e109842d756dfa8c3d560c5edae1f238de93bf788d0fc46ab36c"
# Source pins previously published in RESULT_0000.json, not generated from this query.
PINS = {
    "features_R3": {
        "stage_path": "features_r3.csv",
        "sha256": "254005df9d13e6fc1f112848db9b55360f14c1af078e85c394d721917112de6e"
    },
    "features_R4": {
        "stage_path": "features_r4.csv",
        "sha256": "3093f53160e0855da80bef927d634893a4691a6a9bfda4a6d4d377807f23ed09"
    },
    "forecasts_R4": {
        "stage_path": "forecasts.csv",
        "sha256": "0e747cacde6a39eab04fddba571759059c02d274c858697af9576e95a200e5ad"
    },
    "forecasts_R3": {
        "stage_path": "forecasts_r3.csv",
        "sha256": "cb37084823a84f3c3ae4552dcedd11999db20d7d5f37580e47558ca677b394ff"
    },
    "capture_quotes": {
        "stage_path": "inputs/capture_quotes.csv",
        "sha256": "b2d2fdceb6dbbad7b2fba06e693565ff351fb78020e1be87bae2e00dac4246eb"
    },
    "history": {
        "stage_path": "inputs/nba_history_through_2026-12-28.csv",
        "sha256": "70ed43094aa6ef2cf5303a8d14832d11ac663a9070bf8920b26304423fbee84f"
    },
    "manifest": {
        "stage_path": "manifest.json",
        "sha256": "2757602250b66161b0674fb75e59f698310d955d9e029fc5ee7ac8c38a67089d"
    },
    "seal_index": {
        "stage_path": "run_archive.json",
        "sha256": "44f5617165221838651dc4af573b95d7397b562ac7047b14d6aaa33a27f6a0ca"
    }
}
FREEZES = {"R3": "2026-12-29T13:06:30.339230+00:00",
           "R4": "2026-12-29T13:06:24.088633+00:00"}
MODULES = ("nba_recorded_registration_report.py", "nba_prospective_admission.py",
           "nba_audit_report_binding.py", "nba_prospective_evaluation.py",
           "nba_source_seal_reports.py", "nba_pinned_receipt_projection.py",
           "nba_provider_contract_report.py")

def require(ok, message):
    if not ok:
        raise ValueError(message)

def check(projection, freezes):
    require(projection["protocol"] == recorded.PROTOCOL, "protocol")
    require(projection["snapshot_sha256"] == SNAPSHOT_SHA and
            projection["model_run_id"] == RUN, "projection identity")
    cutoff = a.timestamp(projection["input_cutoff_utc"])
    inserted = a.timestamp(projection["run_inserted_utc"])
    require(cutoff <= inserted, "run chronology")
    rows = projection["source_records"]
    require(set(rows) == set(PINS), "eight required source records")
    index = a.timestamp(rows["seal_index"]["first_registered_utc"])
    require(index <= inserted, "index insertion")
    total_origins = 0
    for name, row in rows.items():
        pin = PINS[name]
        require(row["stage_path"] == pin["stage_path"] and
                row["source_sha256"] == pin["sha256"], "source pin/path")
        registered = a.timestamp(row["first_registered_utc"])
        require(registered <= index, "source registered after index")
        expected = f"NBA live run {RUN}: {pin['stage_path']}"
        require(row["provenance"] == expected, "first-run provenance")
        origins = row["origin_input_rows"]
        require(isinstance(origins, list) and bool(origins), "origin rows missing")
        require(len({a.canonical(o) for o in origins}) == len(origins), "duplicate origins")
        for origin in origins:
            require(set(origin) == {"run_id", "stage_path", "inserted_utc"}, "origin schema")
            require(a.timestamp(origin["inserted_utc"]) <= inserted, "later origin")
        matches = [o for o in origins if
                   row["provenance"] == f"NBA live run {o['run_id']}: {o['stage_path']}" and
                   registered <= a.timestamp(o["inserted_utc"]) <= inserted]
        require(bool(matches), "provenance origin not traced")
        require(any(o["run_id"] == RUN and o["stage_path"] == row["stage_path"] and
                    a.timestamp(o["inserted_utc"]) == inserted for o in origins),
                "selected origin missing")
        total_origins += len(origins)
    gaps = {}
    for label in ("R3", "R4"):
        freeze = a.timestamp(freezes[label])
        registered = a.timestamp(rows["forecasts_" + label]["first_registered_utc"])
        require(cutoff <= freeze <= registered <= index <= inserted, "forecast chronology")
        gaps[label] = (registered - freeze).total_seconds()
    return dict(source_records=len(rows), traced_selected_first_sources=len(rows),
                origin_rows=total_origins, registered_by_index=len(rows),
                recorded_forecast_chains=2, freeze_to_registration_seconds=gaps,
                index_to_insertion_seconds=(inserted-index).total_seconds(),
                source_registration_utc={k: r["first_registered_utc"] for k,r in rows.items()})

def controls(projection):
    negative = {}
    def reject(name, mutate):
        value, clocks = deepcopy(projection), deepcopy(FREEZES)
        mutate(value, clocks)
        try:
            check(value, clocks)
        except (ValueError, KeyError, TypeError):
            negative[name] = True
        else:
            raise AssertionError(name + " accepted")
    reject("foreign_provenance", lambda v,c: v["source_records"]["features_R3"].update(provenance="foreign"))
    reject("late_core_registration", lambda v,c: v["source_records"]["history"].update(first_registered_utc="2027-01-01T00:00:00+00:00"))
    reject("missing_origin", lambda v,c: v["source_records"]["capture_quotes"].update(origin_input_rows=[]))
    reject("duplicate_origin", lambda v,c: v["source_records"]["manifest"]["origin_input_rows"].append(deepcopy(v["source_records"]["manifest"]["origin_input_rows"][0])))
    reject("changed_source_pin", lambda v,c: v["source_records"]["forecasts_R3"].update(source_sha256="0"*64))
    reject("cutoff_after_insertion", lambda v,c: v.update(input_cutoff_utc="2027-01-01T00:00:00+00:00"))
    reject("later_origin", lambda v,c: v["source_records"]["features_R4"]["origin_input_rows"][0].update(inserted_utc="2027-01-01T00:00:00+00:00"))
    reject("freeze_after_registration", lambda v,c: c.update(R3="2027-01-01T00:00:00+00:00"))
    return negative

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--snapshot", required=True)
    parser.add_argument("--private-projection", required=True)
    args = parser.parse_args()
    raw = recorded.extract(args.snapshot, SNAPSHOT_SHA, RUN)
    projection = json.loads(raw)
    result = check(projection, FREEZES)
    negative = controls(projection)
    try:
        recorded.extract(args.snapshot, "0"*64, RUN)
    except ValueError:
        negative["wrong_snapshot_pin"] = True
    else:
        raise AssertionError("wrong snapshot accepted")
    Path(args.private_projection).write_bytes(raw)
    base = Path(recorded.__file__).parent
    identities = {n: hashlib.sha256((base/n).read_bytes()).hexdigest() for n in MODULES}
    result.update(protocol="NBA_FIRST_REGISTRATION_ORIGINS_V1", model_run_id=RUN,
        snapshot_sha256=SNAPSHOT_SHA, input_cutoff_utc=projection["input_cutoff_utc"],
        run_inserted_utc=projection["run_inserted_utc"],
        projection_sha256=hashlib.sha256(raw).hexdigest(), module_sha256=identities,
        positive_control=True, negative_controls=negative,
        immutable_before_after_pin=True, source_bodies_queried=0, outcomes_queried=0,
        full_registration_producer_invoked=False, full_source_provider_reports_produced=False,
        admissions=0, graded_games=0, certified_untouched=0,
        limitation="Recorded provenance and chronology only; independent archival time, original training exclusion, historical feature truth, full capture ordering, report binding and private admission remain open.")
    print(json.dumps(result, sort_keys=True, indent=2))

if __name__ == "__main__":
    main()
