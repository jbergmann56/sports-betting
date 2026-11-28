"""Stage the checksum-pinned NFL recovery candidate in the existing modeldata store.

This is an evidence import, not a production model release or live scoring command.
"""
from __future__ import annotations

import argparse
import hashlib
import io
import json
import zipfile
from pathlib import Path

from .store import ModelDataError, open_store

ARCHIVE = "NFL_BETSHEET_RECOVERY_CANDIDATE_R2_20261128.zip"
SHA256 = "170f1b5da2e7b17438a34967c71a07c0acb1282ae40e3b8a64b71a877c32c40d"
RELEASES = ("NFL_REV2_CAL_20261024", "NFL_W8_FULL_SLOPE_20261026")
RUNS = {11: "NFL_RECOVERY_R2_20261128_W11", 12: "NFL_RECOVERY_R2_20261128_W12"}
DATASETS = {
    "inputs/history.csv": ("nfl/recovery/history", "games", None),
    "inputs/quotes.csv": ("nfl/recovery/quotes/w12", "odds", "game_key"),
    "inputs/week11_quotes.csv": ("nfl/recovery/quotes/w11", "odds", "game_key"),
}

def digest(data):
    return hashlib.sha256(data).hexdigest()

def verified_members(raw):
    if digest(raw) != SHA256:
        raise ModelDataError("NFL R2 archive checksum mismatch")
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        manifest = json.loads(z.read("manifest.json"))
        files = manifest["files"]
        names = z.namelist()
        if (manifest["status"] != "PROVISIONAL_NOT_CERTIFIED"
                or manifest["production_authority"] is not False
                or len(files) != 23 or len(names) != len(set(names))
                or set(names) != set(files) | {"README.md", "manifest.json"}):
            raise ModelDataError("Unexpected NFL R2 archive structure")
        members = {name: z.read(name) for name in names}
        for name, info in files.items():
            if len(members[name]) != info["bytes"] or digest(members[name]) != info["sha256"]:
                raise ModelDataError(f"NFL R2 member checksum mismatch: {name}")
    return members

def pins_for(week, members):
    omitted = ({"inputs/quotes.csv", "inputs/research_push_proxy.csv", "expected/summary.json"}
               if week == 11 else {"inputs/week11_quotes.csv", "expected/week11_summary.json"})
    pins = {}
    for name, data in members.items():
        if name in omitted:
            continue
        role = ("EXPECTED_OUTPUT" if name.startswith("expected/") else
                "MANIFEST" if name in {"manifest.json", "README.md"} else
                "ARCHIVE" if name.endswith(".zip") else "INPUT")
        pins[name] = (role, digest(data))
    pins[ARCHIVE] = ("ARCHIVE", SHA256)
    return pins

def stage(store, archive, actor="nfl-recovery"):
    raw = Path(archive).read_bytes()
    members = verified_members(raw)
    payload = {ARCHIVE: raw, **members}
    report = {"archive_sha256": SHA256, "files_found": len(payload),
              "manifest_checks_passed": 23, "new_sources": 0, "duplicates_skipped": 0,
              "new_versions": 0, "existing_versions": 0, "new_runs": 0,
              "new_pins": 0, "existing_pins": 0, "conflicts": [],
              "missing_dependencies": [], "runs": RUNS,
              "status": "STAGED_RESEARCH_ONLY", "production_authority": False}
    # One transaction for the entire candidate; any conflict rolls back the import.
    with store.tx():
        known = {r[0] for r in store.fetchall("SELECT release_id FROM model_releases")}
        missing = set(RELEASES) - known
        if missing:
            raise ModelDataError(f"Missing registered releases: {sorted(missing)}")
        for name, data in payload.items():
            sha = digest(data)
            existed = store.fetchone("SELECT sha256 FROM md_source_files WHERE sha256=?", (sha,))
            if existed:
                if store.read_source(sha) != data:
                    raise ModelDataError(f"Stored bytes differ: {name}")
                report["duplicates_skipped"] += 1
            else:
                store.register_source(data, name, "MODEL_INTERNAL",
                    f"Verified NFL R2 {SHA256}: {name}", actor,
                    parent_sha256=None if name == ARCHIVE else SHA256,
                    parent_member_path=None if name == ARCHIVE else name)
                report["new_sources"] += 1
        versions = {}
        for name, (dataset, domain, key) in DATASETS.items():
            sha = digest(members[name])
            store.ensure_dataset(dataset, domain, "NFL", "Provisional NFL recovery input; not published")
            found = store.fetchone("SELECT version_id FROM md_dataset_versions WHERE dataset_id=? AND version_label=?",
                                   (dataset, "R2-20261128"))
            vid = store.import_version(dataset, "R2-20261128", sha, "csv", actor,
                game_key_column=key, notes="Staged; quote timestamps and chronology not certified",
                reviewed_columns={"bet": "Contract display label, not a user wager"} if key else None)
            if store.status(vid) != "STAGED":
                raise ModelDataError(f"Unexpected lifecycle status for {dataset}")
            if not store.verify_version(vid)["lossless"]:
                raise ModelDataError(f"Lossless import failed: {dataset}")
            versions[name] = vid
            report["existing_versions" if found else "new_versions"] += 1
        for week, run_id in RUNS.items():
            existing = store.fetchone("SELECT run_kind,sport,scorer_json FROM md_model_runs WHERE run_id=?", (run_id,))
            scorer = {"archive_sha256": SHA256, "week": week, "season": 2026,
                      "entrypoint": "nfl_run_betsheet.py", "production_authority": False}
            if existing:
                if existing[:2] != ("RESEARCH", "NFL") or json.loads(existing[2]) != scorer or set(store.run_releases(run_id)) != set(RELEASES):
                    raise ModelDataError(f"Conflicting run metadata: {run_id}")
            else:
                store.register_run(run_id, "RESEARCH", RELEASES, {}, scorer, sport="NFL",
                    notes="Provisional replay; no certified as-of cutoff or quote cohort")
                report["new_runs"] += 1
            desired = pins_for(week, members)
            previous = {p: (role, sha, vid) for p, role, sha, vid in store.run_inputs(run_id)}
            if set(previous) - set(desired):
                raise ModelDataError(f"Unexpected existing pins: {run_id}")
            for name, (role, sha) in desired.items():
                vid = versions.get(name)
                if name in previous:
                    if previous[name] != (role, sha, vid):
                        raise ModelDataError(f"Conflicting pin: {run_id}/{name}")
                    report["existing_pins"] += 1
                else:
                    store.pin_input(run_id, name, role, sha, version_id=vid)
                    report["new_pins"] += 1
    return report

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--db", type=Path, required=True, help="Existing migrated local modeldata database or verified copy")
    p.add_argument("--archive", type=Path, required=True)
    p.add_argument("--report", type=Path, required=True)
    args = p.parse_args()
    if not args.db.is_file():
        p.error("Database must already exist; do not create a parallel store")
    store = open_store(args.db, migrate=False)
    try:
        try:
            report = stage(store, args.archive)
        except Exception as exc:
            report = {"status": "FAILED_IMPORT", "production_authority": False,
                      "conflicts_or_missing_dependencies": [str(exc)], "archive": str(args.archive)}
            args.report.write_text(json.dumps(report, indent=2), encoding="utf-8")
            raise
        args.report.write_text(json.dumps(report, indent=2), encoding="utf-8")
        print(json.dumps(report, indent=2))
    finally:
        store.con.close()

if __name__ == "__main__":
    main()
