"""Pinned bridge to the private NHL V11 release; never grants wagering authority.

The public repository contains metadata and this adapter, not the private release
ZIP or account history. No network download, pickle execution or SQLite writes
occur during verification. Run mode delegates to the unchanged V11 entry point.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import subprocess
import sqlite3
import sys
import tempfile
import zipfile
from pathlib import Path, PurePosixPath

PACKAGE = "NHL_BETSHEET_AUTHORITY_V11"
ZIP_SHA = "9a07e822a91341d8a4f48825e48bba278ca67a7af401f8a69953f88c35ef879a"
MANIFEST_SHA = "877d0231c1ef35c18b01202c7e0e9117177a13e1603c5dcef00726ee910ecdb7"
MODEL_FILES = (
    "models/FROZEN_DAY0_SEGMENT_PARAMETERS.json",
    "models/FROZEN_day0_production.py",
    "models/NHL_OU_CONDITIONAL_COUNT_V6.joblib",
    "models/PRIOR_SRS_FROZEN.csv",
    "models/grand_salami/margin_pmf.json",
    "models/grand_salami/training_2621.csv",
    "models/model_nhl.py",
    "models/segment_nhl.py",
)


def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def verified_members(path: Path) -> dict[str, bytes]:
    """Verify exact trusted archive and every manifest member before extraction."""
    raw = Path(path).read_bytes()
    if sha(raw) != ZIP_SHA:
        raise ValueError("NHL V11 archive SHA-256 mismatch")
    import io
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        files = {}
        for entry in z.infolist():
            name = PurePosixPath(entry.filename)
            if (name.is_absolute() or ".." in name.parts or len(name.parts) < 2
                    or name.parts[0] != PACKAGE or "\\" in entry.filename
                    or entry.is_dir() or (entry.external_attr >> 16) & 0o170000 == 0o120000):
                raise ValueError("unexpected archive member")
            relative = "/".join(name.parts[1:])
            if relative in files:
                raise ValueError("duplicate archive member")
            files[relative] = z.read(entry)
    manifest_raw = files["AUTHORITY_MANIFEST.json"]
    if sha(manifest_raw) != MANIFEST_SHA:
        raise ValueError("NHL V11 manifest SHA-256 mismatch")
    hashes = json.loads(manifest_raw)["sha256"]
    if len(hashes) != 161 or set(files) != set(hashes) | {"AUTHORITY_MANIFEST.json"}:
        raise ValueError("NHL V11 manifest coverage mismatch")
    for name, digest in hashes.items():
        if sha(files[name]) != digest:
            raise ValueError(f"NHL V11 member SHA-256 mismatch: {name}")
    return files


def register_models(store, members: dict[str, bytes], actor: str) -> dict:
    """Only the eight explicit model members enter md_source_files; no account or ZIP bytes."""
    result = {"new": [], "duplicates": [], "conflicts": [], "missing": [],
              "checksum_verified": [], "model_promotion": False}
    if not actor.strip():
        raise ValueError("actor required")
    with store.tx():
        for name in MODEL_FILES:
            data = members[name]
            digest = sha(data)
            previous = store.fetchone("SELECT sha256 FROM md_source_files WHERE sha256 = ?", (digest,))
            registered = store.register_source(
                data, name, "MODEL_INTERNAL",
                f"{PACKAGE}.zip sha256={ZIP_SHA}; member={name}", actor)
            if registered != digest or store.read_source(digest) != data:
                raise ValueError(f"store readback mismatch: {name}")
            result["duplicates" if previous else "new"].append(name)
            result["checksum_verified"].append({"name": name, "sha256": digest})
    result["files_found"] = len(MODEL_FILES)
    return result


def resolve_models(store, members: dict[str, bytes]) -> dict[str, bytes]:
    """Read registered model members from the shared store; fail closed on missing bytes."""
    resolved = dict(members)
    for name in MODEL_FILES:
        digest = sha(members[name])
        data = store.read_source(digest)
        if sha(data) != digest or data != members[name]:
            raise ValueError(f"shared modeldata mismatch: {name}")
        resolved[name] = data
    return resolved


def run_daily(members, *, date, board, source, nhl_db, accounts_db, output,
              kind="normalized", gs_spec=None, external_specs=(), csv_only=False):
    """Local saved-board research runner. Explicit state and account paths required.

    V11 has a different state schema than the shared md_* database. Do not pass
    the shared database as NHL state until a reviewed schema adapter exists.
    """
    board, nhl_db, accounts_db, output = map(
        lambda p: Path(p).resolve(), (board, nhl_db, accounts_db, output))
    if nhl_db == accounts_db:
        raise ValueError("NHL state and accounts databases must be separate")
    if not all(p.is_file() for p in (board, nhl_db, accounts_db)):
        raise FileNotFoundError("board and both explicit state databases are required")
    for db, required in ((accounts_db, 'actual_tickets'), (nhl_db, 'games')):
        with sqlite3.connect(db.as_uri() + '?mode=ro', uri=True) as con:
            if not con.execute('SELECT 1 FROM sqlite_master WHERE type=? AND name=?', ('table', required)).fetchone():
                raise ValueError(f'Not a compatible V11 database: {required}')
    if output.exists():
        raise FileExistsError(output)
    with tempfile.TemporaryDirectory(prefix="nhl-v11-") as temp:
        root = Path(temp)
        for name, data in members.items():
            # The archive is private. Do not stage account records, runtime DBs
            # or nested evidence archives other than the required model source.
            if name.startswith("state/"):
                continue
            if name == "ledgers/actual.csv":
                # V11 reads the schema from this CSV at import; keep header only.
                data = data.splitlines(keepends=True)[0]
            if name.startswith("source_archives/") and name != "source_archives/NHL_MODEL_CURRENT_AUTHORITATIVE.zip":
                continue
            dest = root / name
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_bytes(data)
        args = [sys.executable, str(root / "run_daily.py"), "--date", date,
                "--board", str(board), "--kind", kind, "--source", source,
                "--db", str(nhl_db), "--actual-db", str(accounts_db),
                "--output", str(output)]
        if gs_spec:
            args += ["--gs-spec", str(Path(gs_spec).resolve())]
        for spec in external_specs:
            args += ["--external-spec", str(Path(spec).resolve())]
        if csv_only:
            args.append("--csv-only")
        return subprocess.run(args, cwd=root, check=False).returncode


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--archive", type=Path, required=True)
    sub = p.add_subparsers(dest="command", required=True)
    sub.add_parser("verify")
    imp = sub.add_parser("register")
    imp.add_argument("--modeldata-db", type=Path, required=True)
    imp.add_argument("--actor", required=True)
    run = sub.add_parser("run")
    for name in ("date", "board", "source", "nhl-db", "accounts-db", "output"):
        run.add_argument("--" + name, required=True)
    run.add_argument("--kind", choices=("normalized", "native", "legacy"), default="normalized")
    run.add_argument("--gs-spec")
    run.add_argument("--external-spec", action="append", default=[])
    run.add_argument("--csv-only", action="store_true")
    mode = run.add_mutually_exclusive_group(required=True)
    mode.add_argument("--modeldata-db", type=Path)
    mode.add_argument("--archive-only", action="store_true", help="Explicit isolated offline replay")
    a = p.parse_args()
    members = verified_members(a.archive)
    if a.command == "verify":
        print(json.dumps({"package": PACKAGE, "sha256": ZIP_SHA, "verified_members": len(members)-1,
                          "authority": "OFFLINE_RESEARCH", "model_promotion": False}, indent=2))
        return 0
    if a.command == "register":
        if not a.modeldata_db.is_file():
            raise FileNotFoundError("existing migrated modeldata DB required")
        from gambling.modeldata import open_store
        store = open_store(a.modeldata_db, migrate=False)
        try:
            print(json.dumps(register_models(store, members, a.actor), indent=2))
        finally:
            store.con.close()
        return 0
    if a.modeldata_db:
        if not a.modeldata_db.is_file():
            raise FileNotFoundError("existing migrated modeldata DB required")
        from gambling.modeldata import open_store
        store = open_store(a.modeldata_db, migrate=False)
        try:
            members = resolve_models(store, members)
        finally:
            store.con.close()
    return run_daily(members, date=a.date, board=a.board, source=a.source, nhl_db=a.nhl_db,
                     accounts_db=a.accounts_db, output=a.output, kind=a.kind, gs_spec=a.gs_spec,
                     external_specs=a.external_spec, csv_only=a.csv_only)


if __name__ == "__main__":
    sys.exit(main())
