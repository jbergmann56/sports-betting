"""Bounded recorded registration/origin check. No source bodies or outcomes are queried."""
from copy import deepcopy
import argparse, hashlib, json
from pathlib import Path
import nba_recorded_registration_report as recorded
import nba_prospective_admission as a

RUN = "NBA_LIVE_20261231T130427Z_2026-12-31"
SNAPSHOT_SHA = "1af66bb0a74570638db30c907be16a52a5fc1fabfbaf7ef9fd37f63798570a56"
# Source pins previously published in night-20261231/RESULT_0500.json, not generated from this query.
PINS = {
    "features_R3": {
        "stage_path": "features_r3.csv",
        "sha256": "1ce7f6cbcf5acbaf53d240b9e031daeab477afca1e78fa9fa7bfd520e001db19"
    },
    "features_R4": {
        "stage_path": "features_r4.csv",
        "sha256": "73ce2eb31a39a375ccd4d99040ca2fd2f67dd4d1698098969df77d1f1305cebc"
    },
    "forecasts_R4": {
        "stage_path": "forecasts.csv",
        "sha256": "e41920a268de1f6bc1ea0f8bc4f406002e67be82dfef018078b4ac64e121c6fa"
    },
    "forecasts_R3": {
        "stage_path": "forecasts_r3.csv",
        "sha256": "5823166d5f0825ab159bdec3d9f459e9aaf56aa572df1038d759f70eeb40eabc"
    },
    "capture_quotes": {
        "stage_path": "inputs/capture_quotes.csv",
        "sha256": "734adfddde08ba390965b0e216762cea0d1a92cec200b71fc0a33e4b17019cbf"
    },
    "history": {
        "stage_path": "inputs/nba_history_through_2026-12-30.csv",
        "sha256": "04c56ac8ed39ff67276edf25fdce1aac11a9648a026fca9e3d9764bf413250a8"
    },
    "manifest": {
        "stage_path": "manifest.json",
        "sha256": "d38b336ef0840e052d64f6011a48f2fe1070550d5586f07ea91ff1001090b8d2"
    },
    "seal_index": {
        "stage_path": "run_archive.json",
        "sha256": "cd3b731e7d3c97c0d13cfe625977080e721e467c52fde7d2448070b3265dee04"
    }
}
FREEZES = {} # Freeze chronology unavailable in this metadata-only iteration.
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
    return dict(source_records=len(rows), traced_selected_first_sources=len(rows),
                origin_rows=total_origins, registered_by_index=len(rows),
                recorded_forecast_chains=0, freeze_to_registration_seconds=None,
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
    reject("late_core_registration", lambda v,c: v["source_records"]["history"].update(first_registered_utc="2027-01-02T00:00:00+00:00"))
    reject("missing_origin", lambda v,c: v["source_records"]["capture_quotes"].update(origin_input_rows=[]))
    reject("duplicate_origin", lambda v,c: v["source_records"]["manifest"]["origin_input_rows"].append(deepcopy(v["source_records"]["manifest"]["origin_input_rows"][0])))
    reject("changed_source_pin", lambda v,c: v["source_records"]["forecasts_R3"].update(source_sha256="0"*64))
    reject("cutoff_after_insertion", lambda v,c: v.update(input_cutoff_utc="2027-01-02T00:00:00+00:00"))
    reject("later_origin", lambda v,c: v["source_records"]["features_R4"]["origin_input_rows"][0].update(inserted_utc="2027-01-02T00:00:00+00:00"))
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
    result.update(protocol="NBA_DEC31_REGISTRATION_ORIGINS_V1", model_run_id=RUN,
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
