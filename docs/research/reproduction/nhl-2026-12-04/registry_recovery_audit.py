"""Deterministic local recovery audit for the frozen NHL v0.1 registry.

This audit inventories matching filenames and separately records text mentions.
The known post-2025 release and an unverified filename match cannot qualify as
the historical v0.1 payload. A historical match requires an independently
verified historical release checksum.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
from pathlib import Path
from typing import Iterable


EXACT_PAYLOAD_NAMES = {
    "NHL_PROSPECTIVE_CHALLENGER_REGISTRY.xlsx",
    "NHL_PROSPECTIVE_CHALLENGER_REGISTRY.xls",
    "PROSPECTIVE_CHALLENGER_REGISTRY.xlsx",
    "PROSPECTIVE_CHALLENGER_REGISTRY.xls",
    "NHL_PROSPECTIVE_CHALLENGER_REGISTRY.csv",
    "NHL_SEGMENT_ROUTER_V0.1.csv",
    "NHL_SEGMENT_ROUTER_V0.1.json",
    "NHL_SEGMENT_ROUTER_V0.1.xlsx",
}
POST_2025_RELEASE = "NHL-FROZEN-POST-2025-20261006"
POST_2025_SHA256 = {
    "51a7152c44982ed2119e8e457994821b9c2b9c3c5950382f68cefe316c65d9c1",
    "552ea4a524f867356219be692defac19c929c901317db7e76da98f50c686f8ce",
}
REFERENCE_TERMS = (
    "NHL_PROSPECTIVE_CHALLENGER_REGISTRY",
    "PROSPECTIVE_CHALLENGER_REGISTRY",
)
SKIP_DIRECTORIES = {".git", ".hg", ".svn", "node_modules", "__pycache__"}
TEXT_SUFFIXES = {".json", ".md", ".txt", ".csv", ".py", ".toml", ".yaml", ".yml"}
MAX_REFERENCE_BYTES = 25 * 1024 * 1024


def _iter_files(root: Path) -> Iterable[Path]:
    root = root.resolve()
    if not root.exists():
        return
    for directory, dirnames, filenames in os.walk(root):
        dirnames[:] = sorted(name for name in dirnames if name not in SKIP_DIRECTORIES)
        for filename in sorted(filenames):
            path = Path(directory) / filename
            if path.is_file():
                yield path


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def audit(
    roots: Iterable[Path], *, verified_historical_sha256: str | None = None
) -> dict[str, object]:
    if verified_historical_sha256 is not None:
        if not re.fullmatch(r"[0-9a-fA-F]{64}", verified_historical_sha256):
            raise ValueError("historical checksum must be a SHA-256 hex digest")
        verified_historical_sha256 = verified_historical_sha256.lower()
    roots = list(roots)
    files: list[Path] = []
    seen: set[Path] = set()
    for root in roots:
        for path in _iter_files(root):
            resolved = path.resolve()
            if resolved not in seen:
                seen.add(resolved)
                files.append(resolved)
    matching_names = {name.casefold() for name in EXACT_PAYLOAD_NAMES}
    candidates = {path: _sha256(path) for path in files if path.name.casefold() in matching_names}
    historical = []
    unverified = []
    prospective = []
    for path, digest in candidates.items():
        evidence = {"path": str(path), "sha256": digest}
        if digest in POST_2025_SHA256:
            prospective.append({**evidence, "release": POST_2025_RELEASE})
        elif digest == verified_historical_sha256:
            historical.append(evidence)
        else:
            unverified.append(evidence)
    references: list[dict[str, object]] = []
    large_text_files_skipped = 0
    for path in files:
        if path.suffix.lower() not in TEXT_SUFFIXES:
            continue
        try:
            if path.stat().st_size > MAX_REFERENCE_BYTES:
                large_text_files_skipped += 1
                continue
            text = path.read_text(encoding="utf-8", errors="replace")
        except OSError:
            continue
        matched = [term for term in REFERENCE_TERMS if term.lower() in text.lower()]
        if matched and path not in candidates:
            references.append({
                "path": str(path),
                "terms": matched,
                "sha256": _sha256(path),
            })
    return {
        "audit": "NHL-FROZEN-V0-1-REGISTRY-RECOVERY-V2",
        "roots": [str(Path(root).resolve()) for root in roots],
        "exact_payload_files": historical,
        "post_2025_registry_files": prospective,
        "unverified_filename_matches": unverified,
        "reference_only_files": references,
        "large_text_files_skipped": large_text_files_skipped,
        "payload_recovered": bool(historical),
        "missing_evidence": [] if historical else [
            "exact frozen v0.1 registry payload",
            "physical-game/calendar-block keys",
            "quote-linked rows with source URL, retrieval time, bookmaker event ID and market-side quote ID",
        ],
        "missing_data_policy": "BLOCKED; mentions and later registries cannot substitute payload",
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("root", type=Path, nargs="+")
    parser.add_argument(
        "--verified-historical-sha256",
        help="Checksum independently tied to the original historical v0.1 release",
    )
    args = parser.parse_args()
    try:
        result = audit(args.root, verified_historical_sha256=args.verified_historical_sha256)
    except ValueError as error:
        parser.error(str(error))
    print(json.dumps(result, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
