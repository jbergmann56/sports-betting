"""Deterministic local recovery audit for the frozen NHL v0.1 registry.

This audit inventories matching filenames and separately records text mentions.
The known post-2025 release and an unverified filename match cannot qualify as
the historical v0.1 payload. A historical match requires an independently
verified historical release checksum.
"""

from __future__ import annotations

import argparse
import hashlib
import io
import json
import os
import re
import zipfile
import xml.etree.ElementTree as ET
from pathlib import Path
from pathlib import PurePosixPath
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
MAX_ARCHIVE_BYTES = 300 * 1024 * 1024
MAX_ARCHIVE_MEMBER_BYTES = 25 * 1024 * 1024
ARCHIVE_SUFFIXES = {".zip", ".xlsx", ".xlsm", ".docx", ".pptx"}
WORKBOOK_SUFFIXES = {".xlsx", ".xlsm"}
WORKBOOK_NAMESPACE = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
REGISTRY_SHEET_PATTERN = re.compile(
    r"(?:^|[\s_-])(?:registry|router)(?:$|[\s_-])|"
    r"segment.*(?:registry|router)|(?:registry|router).*segment",
    re.IGNORECASE,
)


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


def _sha256_bytes(payload: bytes) -> str:
    return hashlib.sha256(payload).hexdigest()


def _workbook_registry_sheets(payload: bytes) -> list[str]:
    """Read worksheet names only; never execute workbook formulas or macros."""
    try:
        with zipfile.ZipFile(io.BytesIO(payload)) as workbook:
            root = ET.fromstring(workbook.read("xl/workbook.xml"))
    except (KeyError, ET.ParseError, zipfile.BadZipFile, OSError):
        return []
    names = []
    for sheet in root.findall(f"{WORKBOOK_NAMESPACE}sheets/{WORKBOOK_NAMESPACE}sheet"):
        name = sheet.attrib.get("name", "")
        if REGISTRY_SHEET_PATTERN.search(name):
            names.append(name)
    return names


def _archive_candidates(path: Path, matching_names: set[str]) -> dict[str, object]:
    payloads: list[dict[str, str]] = []
    references: list[dict[str, object]] = []
    workbooks: list[dict[str, object]] = []
    members_scanned = 0
    large_members_skipped = 0
    try:
        with zipfile.ZipFile(path) as archive:
            for info in archive.infolist():
                if info.is_dir():
                    continue
                members_scanned += 1
                member_path = f"{path}!{info.filename}"
                suffix = PurePosixPath(info.filename).suffix.casefold()
                base_name = PurePosixPath(info.filename).name.casefold()
                needs_payload = base_name in matching_names
                needs_reference = suffix in TEXT_SUFFIXES
                needs_workbook = suffix in WORKBOOK_SUFFIXES
                if not (needs_payload or needs_reference or needs_workbook):
                    continue
                if info.file_size > MAX_ARCHIVE_MEMBER_BYTES:
                    large_members_skipped += 1
                    continue
                try:
                    content = archive.read(info)
                except (OSError, RuntimeError, zipfile.BadZipFile):
                    continue
                if needs_payload:
                    payloads.append({"path": member_path, "sha256": _sha256_bytes(content)})
                if needs_reference:
                    text = content.decode("utf-8", errors="replace")
                    matched = [term for term in REFERENCE_TERMS if term.casefold() in text.casefold()]
                    if matched and not needs_payload:
                        references.append({
                            "path": member_path,
                            "terms": matched,
                            "sha256": _sha256_bytes(content),
                        })
                if needs_workbook:
                    registry_sheets = _workbook_registry_sheets(content)
                    if registry_sheets:
                        workbooks.append({
                            "path": member_path,
                            "sha256": _sha256_bytes(content),
                            "registry_like_sheets": registry_sheets,
                        })
    except (OSError, zipfile.BadZipFile, PermissionError) as error:
        return {
            "payloads": payloads,
            "references": references,
            "workbooks": workbooks,
            "members_scanned": members_scanned,
            "large_members_skipped": large_members_skipped,
            "error": type(error).__name__,
        }
    return {
        "payloads": payloads,
        "references": references,
        "workbooks": workbooks,
        "members_scanned": members_scanned,
        "large_members_skipped": large_members_skipped,
        "error": None,
    }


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
    candidate_evidence: list[dict[str, str]] = [
        {"path": str(path), "sha256": _sha256(path)}
        for path in files
        if path.name.casefold() in matching_names
    ]
    references: list[dict[str, object]] = []
    registry_workbooks: list[dict[str, object]] = []
    archive_errors: list[dict[str, str]] = []
    archive_containers_scanned = 0
    archive_members_scanned = 0
    large_archive_members_skipped = 0
    for path in files:
        suffix = path.suffix.casefold()
        if suffix in ARCHIVE_SUFFIXES:
            try:
                if path.stat().st_size > MAX_ARCHIVE_BYTES:
                    continue
            except OSError:
                continue
            archive_containers_scanned += 1
            scan = _archive_candidates(path, matching_names)
            archive_members_scanned += int(scan["members_scanned"])
            large_archive_members_skipped += int(scan["large_members_skipped"])
            references.extend(scan["references"])
            registry_workbooks.extend(scan["workbooks"])
            if scan["error"]:
                archive_errors.append({"path": str(path), "error": str(scan["error"])})
            candidate_evidence.extend(scan["payloads"])
        if suffix in WORKBOOK_SUFFIXES:
            try:
                if path.stat().st_size <= MAX_ARCHIVE_MEMBER_BYTES:
                    workbook_sheets = _workbook_registry_sheets(path.read_bytes())
                    if workbook_sheets:
                        registry_workbooks.append({
                            "path": str(path),
                            "sha256": _sha256(path),
                            "registry_like_sheets": workbook_sheets,
                        })
            except OSError:
                pass
    historical = []
    unverified = []
    prospective = []
    seen_candidates: set[tuple[str, str]] = set()
    for evidence in candidate_evidence:
        key = (evidence["path"], evidence["sha256"])
        if key in seen_candidates:
            continue
        seen_candidates.add(key)
        digest = evidence["sha256"]
        if digest in POST_2025_SHA256:
            prospective.append({**evidence, "release": POST_2025_RELEASE})
        elif digest == verified_historical_sha256:
            historical.append(evidence)
        else:
            unverified.append(evidence)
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
        if matched and path.name.casefold() not in matching_names:
            references.append({
                "path": str(path),
                "terms": matched,
                "sha256": _sha256(path),
            })
    return {
        "audit": "NHL-FROZEN-V0-1-REGISTRY-RECOVERY-V3",
        "roots": [str(Path(root).resolve()) for root in roots],
        "exact_payload_files": historical,
        "post_2025_registry_files": prospective,
        "unverified_filename_matches": unverified,
        "reference_only_files": references,
        "registry_workbooks_with_matching_sheet_names": registry_workbooks,
        "archive_containers_scanned": archive_containers_scanned,
        "archive_members_scanned": archive_members_scanned,
        "large_archive_members_skipped": large_archive_members_skipped,
        "unreadable_archives": archive_errors,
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
