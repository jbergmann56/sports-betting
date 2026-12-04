"""Audit rendered historical Bovada NHL HTML without promoting its quotes.

Saved HTML can expose event links and rendered market prices, but it is not a
provenance-complete quote cohort unless retrieval time and market-side quote
IDs are present. This parser reports partial reconstruction diagnostics only;
it never emits model rows or treats file metadata as quote time.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
from pathlib import Path


EVENT_HREF = re.compile(
    r'href="https://www\.bovada\.lv/sports/hockey/nhl/([^"#]+)"', re.I
)
EVENT_SUFFIX = re.compile(r"-(\d{12})$")
MARKET_HEADER = re.compile(
    r"<sp-multi-market-header[\s\S]*?<span[^>]*>([^<]+)</span>", re.I
)
PRICE_SPAN = re.compile(r'<span class="bet-price">', re.I)
SAVED_URL = re.compile(r"saved from url=\(\d+\)([^\n<\"]+)", re.I)
QUOTE_ID_ATTRIBUTE = re.compile(
    r"(?:data-)?(?:quote[_-]?id|market[_-]?side[_-]?quote[_-]?id)\s*=", re.I
)
RETRIEVAL_ATTRIBUTE = re.compile(
    r"(?:retrieval|capture|quote[_-]?as[_-]?of)[_-]?(?:time|timestamp|at)\s*=", re.I
)


def _sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def audit(path: Path) -> dict[str, object]:
    raw = path.read_bytes()
    html = raw.decode("utf-8", errors="replace")
    slugs = [match.group(1) for match in EVENT_HREF.finditer(html)]
    event_ids = sorted({suffix.group(1) for slug in slugs
                        if (suffix := EVENT_SUFFIX.search(slug))})
    headers = sorted({match.group(1).strip() for match in MARKET_HEADER.finditer(html)})
    source_match = SAVED_URL.search(html)
    quote_ids = bool(QUOTE_ID_ATTRIBUTE.search(html))
    retrieval_time = bool(RETRIEVAL_ATTRIBUTE.search(html))
    return {
        "audit": "NHL-HISTORICAL-HTML-SNAPSHOT-AUDIT-2026-12-04",
        "file": str(path.resolve()),
        "sha256": _sha256(raw),
        "source_url": source_match.group(1).strip() if source_match else None,
        "event_ids": event_ids,
        "event_count": len(event_ids),
        "market_families": headers,
        "rendered_price_spans": len(PRICE_SPAN.findall(html)),
        "market_side_quote_id_present": quote_ids,
        "retrieval_timestamp_present": retrieval_time,
        "bookmaker_event_id_present": bool(event_ids),
        "coverage_status": "PARTIAL_RENDERED_SNAPSHOT_NOT_FULL_SLATE",
        "provenance_status": (
            "PROVENANCE_COMPLETE_CANDIDATE" if quote_ids and retrieval_time and event_ids
            else "RESEARCH_ONLY_BLOCKED_MISSING_RETRIEVAL_TIME_OR_MARKET_SIDE_QUOTE_ID"
        ),
        "production_authority_changed": False,
        "missing_data_policy": "NO_QUOTE_OR_PROBABILITY_SYNTHESIS",
    }


def compare_snapshots(left: Path, right: Path) -> dict[str, object]:
    """Compare two saved files without treating either copy as quote time."""
    left_bytes = left.read_bytes()
    right_bytes = right.read_bytes()
    identical = left_bytes == right_bytes
    return {
        "left": str(left.resolve()),
        "right": str(right.resolve()),
        "left_sha256": _sha256(left_bytes),
        "right_sha256": _sha256(right_bytes),
        "left_bytes": len(left_bytes),
        "right_bytes": len(right_bytes),
        "content_identical": identical,
        "independent_sample_eligible": False,
        "sample_counting_rule": (
            "COLLAPSE_IDENTICAL_CONTENT_TO_ONE_SNAPSHOT"
            if identical else
            "DO_NOT_INFER_INDEPENDENCE; REQUIRE_SEPARATE_RETRIEVAL_PROVENANCE"
        ),
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("html", type=Path)
    args = parser.parse_args()
    print(json.dumps(audit(args.html), indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
