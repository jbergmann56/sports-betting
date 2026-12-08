"""Materialize the frozen V11 research runtime from pinned modeldata sources.

The original private ZIP is needed once for registration, not for daily scoring.
Only explicitly pinned runtime assets are imported; the two historical CSVs
carry observation flags and remain in the private modeldata store. Account
records, whole source archives and runtime databases are never imported here.
"""
from __future__ import annotations

import argparse
import io
import json
import sqlite3
import sys
import tempfile
import zipfile
from pathlib import Path

from . import v11_bridge as bridge

PINS_PATH = Path(__file__).with_name("v11_runtime_pins.json")
NESTED = "source_archives/NHL_MODEL_CURRENT_AUTHORITATIVE.zip"
NESTED_PREFIX = NESTED + "!"
HEADERS = {"ledgers/actual.csv", "ledgers/paper.csv"}


def pins():
    p = json.loads(PINS_PATH.read_text(encoding="utf-8"))
    if p["source_archive_sha256"] != bridge.ZIP_SHA:
        raise ValueError("runtime and archive authority pins disagree")
    return p


def expected(p):
    return {**p["runtime_files"], **{NESTED_PREFIX + k: v for k, v in p["nested_members"].items()}}


def verify_assets(assets, p):
    hashes = expected(p)
    if set(assets) != set(hashes):
        raise ValueError("runtime member coverage mismatch")
    for name, digest in hashes.items():
        if bridge.sha(assets[name]) != digest:
            raise ValueError(f"runtime member checksum mismatch: {name}")


def collect(archive, p):
    members = bridge.verified_members(Path(archive))
    assets = {k: (members[k].splitlines(keepends=True)[0] if k in HEADERS else members[k])
              for k in p["runtime_files"]}
    if bridge.sha(members[NESTED]) != p["source_nested_archive_sha256"]:
        raise ValueError("nested archive checksum mismatch")
    with zipfile.ZipFile(io.BytesIO(members[NESTED])) as z:
        for k in p["nested_members"]:
            assets[NESTED_PREFIX + k] = z.read(k)
    verify_assets(assets, p)
    return assets


def register(store, assets, p, actor):
    if not actor.strip():
        raise ValueError("actor required")
    verify_assets(assets, p)
    report = {"files_found": len(assets), "new": [], "duplicates": [], "conflicts": [],
              "missing": [], "checksum_verified": [], "model_promotion": False}
    with store.tx():
        for name, digest in expected(p).items():
            data = assets[name]
            prior = store.fetchone("SELECT sha256 FROM md_source_files WHERE sha256 = ?", (digest,))
            sensitivity = ("CONTAINS_USER_OBSERVATION_FLAGS"
                           if name.startswith(NESTED_PREFIX) and name.endswith(".csv") else "MODEL_INTERNAL")
            registered = store.register_source(data, name, sensitivity,
                f"{bridge.PACKAGE}.zip sha256={bridge.ZIP_SHA}; member={name}; headers only for ledgers", actor)
            if registered != digest or store.read_source(digest) != data:
                raise ValueError(f"runtime source readback mismatch: {name}")
            report["duplicates" if prior else "new"].append(name)
            report["checksum_verified"].append({"name": name, "sha256": digest})
    return report


def resolve(store, p):
    assets = {name: store.read_source(digest) for name, digest in expected(p).items()}
    verify_assets(assets, p)
    return assets


def stage_members(assets, p):
    """Rebuild only the nested members used by the unchanged structural scorer."""
    verify_assets(assets, p)
    members = {k: assets[k] for k in p["runtime_files"]}
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", compression=zipfile.ZIP_DEFLATED) as z:
        for name in sorted(p["nested_members"]):
            info = zipfile.ZipInfo(name, (1980, 1, 1, 0, 0, 0))
            info.compress_type = zipfile.ZIP_DEFLATED
            z.writestr(info, assets[NESTED_PREFIX + name])
    members[NESTED] = buf.getvalue()
    # This is a derived minimal runtime manifest, not the original V11 manifest.
    members["AUTHORITY_MANIFEST.json"] = json.dumps({
        "package": bridge.PACKAGE, "derived_runtime": True,
        "source_archive_sha256": p["source_archive_sha256"],
        "source_nested_archive_sha256": p["source_nested_archive_sha256"],
        "nested_members": p["nested_members"],
        "sha256": {k: bridge.sha(v) for k, v in members.items()},
    }, sort_keys=True).encode()
    return members


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--modeldata-db", required=True, type=Path)
    subs = parser.add_subparsers(dest="command", required=True)
    imp = subs.add_parser("register")
    imp.add_argument("--archive", required=True, type=Path)
    imp.add_argument("--actor", required=True)
    subs.add_parser("verify")
    run = subs.add_parser("run")
    for name in ("date", "board", "source", "accounts-db", "output"):
        run.add_argument("--" + name, required=True)
    state = run.add_mutually_exclusive_group(required=True)
    state.add_argument("--nhl-db", help="Explicit compatibility DB for isolated replay")
    state.add_argument("--state-sha256", help="Pinned research checkpoint from modeldata")
    run.add_argument("--kind", choices=("normalized", "native", "legacy"), default="normalized")
    run.add_argument("--gs-spec")
    run.add_argument("--external-spec", action="append", default=[])
    run.add_argument("--csv-only", action="store_true")
    args = parser.parse_args()
    if not args.modeldata_db.is_file():
        raise FileNotFoundError("existing migrated modeldata database required")
    p = pins()
    from gambling.modeldata import Store, open_store
    if args.command == "register":
        store = open_store(args.modeldata_db, migrate=False)
        try:
            print(json.dumps(register(store, collect(args.archive, p), p, args.actor), indent=2))
        finally:
            store.con.close()
        return 0
    from contextlib import closing
    with closing(sqlite3.connect(args.modeldata_db.resolve().as_uri() + "?mode=ro", uri=True)) as con:
        assets = resolve(Store(con), p)
    if args.command == "verify":
        print(json.dumps({"verified_runtime_members": len(assets), "archive_required": False,
                          "model_promotion": False}, indent=2))
        return 0
    def run_state(nhl_db):
        return bridge.run_daily(stage_members(assets, p), date=args.date, board=args.board,
            source=args.source, nhl_db=nhl_db, accounts_db=args.accounts_db, output=args.output,
            kind=args.kind, gs_spec=args.gs_spec, external_specs=args.external_spec, csv_only=args.csv_only)
    if args.nhl_db:
        return run_state(args.nhl_db)
    from . import v11_state
    with tempfile.TemporaryDirectory(prefix="nhl-derived-state-") as d:
        with closing(sqlite3.connect(args.modeldata_db.resolve().as_uri() + "?mode=ro", uri=True)) as con:
            state_path = v11_state.materialize(Store(con), args.state_sha256, Path(d) / "nhl.sqlite")
        status = run_state(state_path)
        # Receipt lives outside the frozen V11 outputs; never edit their hashes.
        output = Path(args.output)
        if output.is_dir():
            (output / "modeldata_state_pin.json").write_text(json.dumps({
                "state_sha256": args.state_sha256, "derived_state": True,
                "archive_required": False, "exit_code": status,
                "model_promotion": False}, indent=2))
        return status


if __name__ == "__main__":
    sys.exit(main())
