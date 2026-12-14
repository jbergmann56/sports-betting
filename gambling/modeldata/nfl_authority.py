"""NFL data gate (F9): stage ChatGPT's NFL_BETSHEET_AUTHORITY_V1 package and prove the parity from run pins.

Evidence import, not a model release: the package carries ``production_authority: false``. The importer

1. verifies the archive checksum and every member against ``authority_manifest.json``;
2. registers the archive and every member as immutable sources (exact duplicates skipped);
3. stages the history master and the four board quote files as datasets (``nfl/authority_v1/...``, STAGED);
4. registers one RESEARCH run per board against the two slate-cutoff releases, pinning history, board, the archive
   and ChatGPT's recorded outputs (``expected.json``);
5. ``prove`` re-materializes each run from the store alone and replays it through ``gambling.pipeline.nfl`` and the
   dual-run comparison, so parity is shown from database pins, never from loose files.

Never changes a release role, tier or authority. Always run on a copy of ``gambling.sqlite`` first.
"""
from __future__ import annotations

import argparse
import hashlib
import io
import json
import tempfile
import zipfile
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional

from .store import ModelDataError, open_store

ARCHIVE = "NFL_BETSHEET_AUTHORITY_V1.zip"
SHA256 = "6431b1f6e4861e308f203ef4cf9f8f869d921a7779307c43e16c0a8265d297d3"
VERSION = "AUTHORITY_V1"
RELEASES = ("NFL_REV2_CAL_SLATE_20261208", "NFL_W8_FULL_SLOPE_SLATE_20261208")
HISTORY = "inputs/history.csv"
# tag -> (quotes member, NFL week, user-asserted as-of, expected.json key)
BOARDS = {"w11": ("inputs/week11_quotes.csv", 11, "2026-11-22T14:00:00Z"),
          "w12": ("inputs/quotes.csv", 12, "2026-11-28T14:00:00Z"),
          "n17": ("inputs/nov17_quotes.csv", 11, None),
          "n18": ("inputs/nov18_quotes.csv", 11, None)}
NOW = datetime(2026, 11, 28, 14, 0, tzinfo=timezone.utc)
ACTOR = "nfl-authority-gate"


def run_id(tag: str) -> str:
    return f"NFL_AUTHORITY_V1_{tag.upper()}"


def digest(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def verified_members(raw: bytes, expected_sha256: str = SHA256) -> dict:
    if digest(raw) != expected_sha256:
        raise ModelDataError("NFL Authority V1 archive checksum mismatch")
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        names = z.namelist()
        if len(names) != len(set(names)) or "authority_manifest.json" not in names:
            raise ModelDataError("Unexpected NFL Authority V1 archive structure")
        manifest = json.loads(z.read("authority_manifest.json"))
        if manifest.get("production_authority") is not False or manifest.get("wagering_authorized") is not False:
            raise ModelDataError("Authority V1 manifest claims authority; refusing to stage it as evidence")
        files = manifest["files"]
        if set(names) != set(files) | {"authority_manifest.json"}:
            raise ModelDataError("Authority V1 members differ from authority_manifest.json")
        members = {n: z.read(n) for n in names}
    for n, want in files.items():
        if digest(members[n]) != want:
            raise ModelDataError(f"Authority V1 member checksum mismatch: {n}")
    return members


def stage(store, archive: Path, expected_json: Path, *, expected_sha256: str = SHA256) -> dict:
    raw, expected = Path(archive).read_bytes(), Path(expected_json).read_bytes()
    members = verified_members(raw, expected_sha256)
    exp = json.loads(expected)
    if set(exp.get("runs", {})) != set(BOARDS):
        raise ModelDataError("expected.json does not hold the four Authority V1 boards")
    payload = {ARCHIVE: raw, **members, "expected.json": expected}
    report = {"archive_sha256": expected_sha256, "files_found": len(payload), "manifest_checks_passed": len(members) - 1,
              "new_sources": 0, "duplicates_skipped": 0, "new_versions": 0, "existing_versions": 0, "new_runs": 0,
              "new_pins": 0, "existing_pins": 0, "conflicts": [], "missing_dependencies": [],
              "runs": {t: run_id(t) for t in BOARDS}, "status": "STAGED_RESEARCH_ONLY", "production_authority": False,
              "authority_changes": "none"}
    with store.tx():
        known = {r[0] for r in store.fetchall("SELECT release_id FROM model_releases")}
        missing = set(RELEASES) - known
        if missing:
            raise ModelDataError(f"Missing registered releases: {sorted(missing)}")
        for name, data in payload.items():
            sha = digest(data)
            if store.fetchone("SELECT sha256 FROM md_source_files WHERE sha256=?", (sha,)):
                if store.read_source(sha) != data:
                    raise ModelDataError(f"Stored bytes differ: {name}")
                report["duplicates_skipped"] += 1
            else:
                store.register_source(data, name, "MODEL_INTERNAL", f"NFL Authority V1 {expected_sha256}: {name}",
                                      ACTOR, parent_sha256=None if name in (ARCHIVE, "expected.json") else expected_sha256,
                                      parent_member_path=None if name in (ARCHIVE, "expected.json") else name)
                report["new_sources"] += 1
        datasets = {HISTORY: ("nfl/authority_v1/history", "games", None)}
        datasets.update({q: (f"nfl/authority_v1/quotes/{t}", "odds", "game_key") for t, (q, _, _) in BOARDS.items()})
        versions = {}
        for name, (ds, domain, key) in datasets.items():
            sha = digest(members[name])
            store.ensure_dataset(ds, domain, "NFL", "NFL Authority V1 input; staged evidence, not published")
            found = store.fetchone("SELECT version_id FROM md_dataset_versions WHERE dataset_id=? AND version_label=?",
                                   (ds, VERSION))
            vid = store.import_version(ds, VERSION, sha, "csv", ACTOR, game_key_column=key,
                                       notes="Staged; research evidence only",
                                       reviewed_columns={"bet": "Contract display label, not a user wager"} if key else None)
            if not store.verify_version(vid)["lossless"]:
                raise ModelDataError(f"Lossless import failed: {ds}")
            versions[name] = vid
            report["existing_versions" if found else "new_versions"] += 1
        for tag, (q, week, as_of) in BOARDS.items():
            rid = run_id(tag)
            scorer = {"archive_sha256": expected_sha256, "board": tag, "week": week, "as_of_utc": as_of, "season": 2026,
                      "entrypoint": "gambling.pipeline.nfl.run_nfl_week", "production_authority": False}
            existing = store.fetchone("SELECT run_kind,sport,scorer_json FROM md_model_runs WHERE run_id=?", (rid,))
            if existing:
                if existing[:2] != ("RESEARCH", "NFL") or json.loads(existing[2]) != scorer \
                        or set(store.run_releases(rid)) != set(RELEASES):
                    raise ModelDataError(f"Conflicting run metadata: {rid}")
            else:
                store.register_run(rid, "RESEARCH", RELEASES, {}, scorer, sport="NFL",
                                   notes="Authority V1 board replay; parity with ChatGPT recorded outputs")
                report["new_runs"] += 1
            desired = {HISTORY: ("INPUT", digest(members[HISTORY]), versions[HISTORY]),
                       q: ("INPUT", digest(members[q]), versions[q]),
                       "expected.json": ("EXPECTED_OUTPUT", digest(expected), None),
                       ARCHIVE: ("ARCHIVE", expected_sha256, None)}
            previous = {p: (role, sha, v) for p, role, sha, v in store.run_inputs(rid)}
            if set(previous) - set(desired):
                raise ModelDataError(f"Unexpected existing pins: {rid}")
            for p, (role, sha, vid) in desired.items():
                if p in previous:
                    if previous[p] != (role, sha, vid):
                        raise ModelDataError(f"Conflicting pin: {rid}/{p}")
                    report["existing_pins"] += 1
                else:
                    store.pin_input(rid, p, role, sha, version_id=vid)
                    report["new_pins"] += 1
    return report


def prove(store, *, now: Optional[datetime] = None) -> dict:
    """Replay each pinned board from the store alone and compare with the pinned ChatGPT outputs."""
    from gambling.pipeline.nfl_dualrun import dual_run
    out = {"boards": {}, "matches": 0, "total": 0, "all_exact": True, "source": "database pins (md_run_inputs)"}
    for tag, (q, week, as_of) in BOARDS.items():
        rid = run_id(tag)
        with tempfile.TemporaryDirectory() as d:
            work = Path(d)
            store.materialize_run(rid, work / "pins")
            exp = json.loads((work / "pins" / "expected.json").read_text(encoding="utf-8"))["runs"][tag]["rows"]
            rep = dual_run(work / "pins" / q, week, as_of, exp, work / "pins" / HISTORY, work / "out",
                           now=now or NOW)
        ok = not rep["mismatches"] and rep["inventory_exact"] and rep["matches"] == len(exp) and rep["n"] > 0
        out["boards"][tag] = {"run_id": rid, "matches": rep["matches"], "expected": len(exp),
                              "mismatches": len(rep["mismatches"]), "app_only_challenger": len(rep["app_only_challenger"]),
                              "app_only_champion": len(rep["app_only_champion"]), "duplicates": len(rep["duplicates"]),
                              "exact": ok}
        out["matches"] += rep["matches"]
        out["total"] += len(exp)
        out["all_exact"] &= ok
    return out


def pin_daily_run(store, run_dir: Path) -> dict:
    """Pin the exact inputs and outputs of one live NFL run (``md_model_runs`` kind LIVE, ``md_run_inputs``,
    ``md_run_releases``). The run is reproducible from the store: board, schedule snapshot, scorer board and the
    recorded sheet are stored byte for byte. Idempotent; a second call with the same run changes nothing."""
    from gambling.pipeline.nfl import SHEET_RELEASES
    run_dir = Path(run_dir)
    manifest = json.loads((run_dir / "manifest.json").read_text(encoding="utf-8"))
    if manifest.get("sport") != "NFL":
        raise ModelDataError(f"{run_dir} is not an NFL run")
    rid = f"NFL_LIVE_{manifest['run_id']}_{manifest['slate_date']}"
    board_raw = next((run_dir / "inputs").glob("board_raw.*"))
    files = {"inputs/" + board_raw.name: ("INPUT", board_raw),
             "inputs/board_capture.csv": ("INPUT", run_dir / "inputs" / "board_capture.csv"),
             "inputs/board.json": ("INPUT", run_dir / "inputs" / "board.json"),
             "inputs/games_snapshot.csv": ("INPUT", run_dir / "inputs" / "games_snapshot.csv"),
             "betsheet_v1.csv": ("EXPECTED_OUTPUT", run_dir / "betsheet_v1.csv"),
             "manifest.json": ("MANIFEST", run_dir / "manifest.json")}
    nfelo = run_dir / "inputs" / "nfelo_games.csv"
    if nfelo.is_file():                      # comparison baseline, stored by the run when it was used
        files["inputs/nfelo_games.csv"] = ("INPUT", nfelo)
    new = existing = 0
    with store.tx():
        for name, (_, path) in files.items():
            data = Path(path).read_bytes()
            if store.fetchone("SELECT sha256 FROM md_source_files WHERE sha256=?", (digest(data),)):
                continue
            store.register_source(data, name, "MODEL_INTERNAL", f"NFL live run {rid}: {name}", ACTOR)
        scorer = {"pipeline": manifest["pipeline"], "week": manifest["week"], "code_commit": manifest.get("code_commit"),
                  "slate_boundary": manifest["inputs"]["schedule"]["slate_boundary"],
                  "source_kind": manifest["inputs"]["board"]["source_kind"], "production_authority": False}
        store.register_run(rid, "LIVE", SHEET_RELEASES, {}, scorer, sport="NFL",
                           input_cutoff_utc=manifest["inputs"]["capture_quotes_csv"].get("quote_as_of_utc_max"),
                           notes="Live NFL run pinned by the daily pipeline")
        previous = {p: (role, sha) for p, role, sha, _ in store.run_inputs(rid)}
        for name, (role, path) in files.items():
            sha = digest(Path(path).read_bytes())
            if name in previous:
                if previous[name] != (role, sha):
                    raise ModelDataError(f"Conflicting pin: {rid}/{name}")
                existing += 1
            else:
                store.pin_input(rid, name, role, sha)
                new += 1
    return {"run_id": rid, "new_pins": new, "existing_pins": existing}


def stage_reference(store, nflverse_games: Optional[Path] = None, nfelo_games: Optional[Path] = None) -> dict:
    """Register the NFL reference inputs the scorer reads (nflverse schedule/results, pinned nfelo file) as
    point-in-time dataset versions. Every distinct file content is its own version (``SNAPSHOT_<sha8>``); an unchanged
    file adds nothing. nfelo stays a comparison baseline: no scoring authority."""
    items = [(nflverse_games, "nfl/nflverse/games", "games", "nflverse games.csv (schedule, results; public)"),
             (nfelo_games, "nfl/nfelo/games", "ratings", "nfelo public ratings file (comparison baseline only)")]
    out = {"new_versions": 0, "existing_versions": 0, "versions": {}}
    with store.tx():
        for path, ds, domain, desc in items:
            if path is None:
                continue
            data = Path(path).read_bytes()
            sha = digest(data)
            if not store.fetchone("SELECT sha256 FROM md_source_files WHERE sha256=?", (sha,)):
                store.register_source(data, Path(path).name, "PUBLIC_MARKET", f"{desc}: {Path(path).name}", ACTOR)
            store.ensure_dataset(ds, domain, "NFL", desc)
            label = f"SNAPSHOT_{sha[:8]}"
            found = store.fetchone("SELECT version_id FROM md_dataset_versions WHERE dataset_id=? AND version_label=?",
                                   (ds, label))
            vid = store.import_version(ds, label, sha, "csv", ACTOR, notes="Reference input snapshot")
            if not store.verify_version(vid)["lossless"]:
                raise ModelDataError(f"Lossless import failed: {ds}")
            out["existing_versions" if found else "new_versions"] += 1
            out["versions"][ds] = {"version_id": vid, "label": label, "sha256": sha}
    return out


def main(argv=None) -> int:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--db", type=Path, required=True, help="Existing migrated database or a verified COPY of it")
    p.add_argument("--archive", type=Path, required=True)
    p.add_argument("--expected", type=Path, required=True, help="expected.json (ChatGPT recorded outputs)")
    p.add_argument("--report", type=Path, required=True)
    p.add_argument("--prove", action="store_true", help="also replay every pinned board from the store")
    p.add_argument("--nflverse-games", type=Path, help="data/nfl/nflverse_games.csv to register as a snapshot")
    p.add_argument("--nfelo-games", type=Path, help="pinned nfelo_games.csv to register as a snapshot")
    args = p.parse_args(argv)
    if not args.db.is_file():
        p.error("Database must already exist; do not create a parallel store")
    store = open_store(args.db, migrate=False)
    try:
        report = stage(store, args.archive, args.expected)
        if args.nflverse_games or args.nfelo_games:
            report["reference_inputs"] = stage_reference(store, args.nflverse_games, args.nfelo_games)
        if args.prove:
            report["proof"] = prove(store)
        args.report.write_text(json.dumps(report, indent=2, default=str), encoding="utf-8")
        print(json.dumps(report, indent=2, default=str))
        return 0 if not args.prove or report["proof"]["all_exact"] else 1
    finally:
        store.con.close()


if __name__ == "__main__":
    raise SystemExit(main())
