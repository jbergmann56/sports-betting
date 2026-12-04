"""Deterministic local recovery audit for the frozen NHL v0.1 registry.

This audit is deliberately evidence-negative: it searches supplied local roots
for the exact registry payload names and separately records text-only mentions.
It never treats a mention, later registry, or filename fragment as recovered
payload. Connected Drive and GitHub API searches are recorded separately by the
research decision because this offline runner has no network side effects.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
from pathlib import Path
from typing import Iterable


EXACT_PAYLOAD_NAMES = {
    "NHL_PROSPECTIVE_CHALLENGER_REGISTRY.xlsx",
    "NHL_PROSPECTIVE_CHALLENGER_REGISTRY.xls",
    "PROSPECTIVE_CHALLENGER_REGISTRY.xlsx",
    "PROSPECTIVE_CHALLENGER_REGISTRY.xls",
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


def audit(roots: Iterable[Path]) -> dict[str, object]:
    roots = list(roots)
    files: list[Path] = []
    seen: set[Path] = set()
    for root in roots:
        for path in _iter_files(root):
            resolved = path.resolve()
            if resolved not in seen:
                seen.add(resolved)
                files.append(resolved)
    payloads = [path for path in files if path.name in EXACT_PAYLOAD_NAMES]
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
        if matched and path not in payloads:
            references.append({
                "path": str(path),
                "terms": matched,
                "sha256": _sha256(path),
            })
    return {
        "audit": "NHL-FROZEN-V0-1-REGISTRY-RECOVERY-2026-12-04",
        "roots": [str(Path(root).resolve()) for root in roots],
        "exact_payload_files": [
            {"path": str(path), "sha256": _sha256(path)} for path in payloads
        ],
        "reference_only_files": references,
        "large_text_files_skipped": large_text_files_skipped,
        "payload_recovered": bool(payloads),
        "missing_evidence": [] if payloads else [
            "exact frozen v0.1 registry payload",
            "physical-game/calendar-block keys",
            "quote-linked rows with source URL, retrieval time, bookmaker event ID and market-side quote ID",
        ],
        "missing_data_policy": "BLOCKED; mentions and later registries cannot substitute payload",
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("root", type=Path, nargs="+")
    args = parser.parse_args()
    print(json.dumps(audit(args.root), indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
