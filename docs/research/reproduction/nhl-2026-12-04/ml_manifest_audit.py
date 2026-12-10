"""Audit extracted later ML V3 manifest members and missing source artifacts."""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest()


def audit(directory: Path) -> dict[str, object]:
    directory = Path(directory)
    manifest_path = directory / "NHL_ML_MODEL_V3_MANIFEST.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    files = {
        str(path.relative_to(directory)): sha256(path)
        for path in sorted(directory.rglob("*"))
        if path.is_file() and path.name != manifest_path.name
    }
    raw_matches = sorted(name for name, digest in files.items() if digest == manifest.get("raw_sha256"))
    script_matches = sorted(name for name, digest in files.items() if digest == manifest.get("script_sha256"))
    source_members = sorted(name for name in files if name.endswith(".py"))
    return {
        "audit": "NHL-ML-V3-MANIFEST-AUDIT-2026-12-04",
        "directory": str(directory),
        "manifest_sha256": sha256(manifest_path),
        "manifest_master_sha256": manifest.get("master_sha256"),
        "manifest_raw_sha256": manifest.get("raw_sha256"),
        "manifest_script_sha256": manifest.get("script_sha256"),
        "file_count": len(files),
        "files": files,
        "raw_hash_matches": raw_matches,
        "script_hash_matches": script_matches,
        "source_members": source_members,
        "offline_source_recovered": bool(raw_matches and script_matches and source_members),
        "production_authority_changed": False,
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("directory", type=Path)
    args = parser.parse_args()
    print(json.dumps(audit(args.directory), indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
