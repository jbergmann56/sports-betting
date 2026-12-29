"""Check quote identity across the archived editions and complete-slate ledger."""
import csv
import hashlib
import json
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def read(name):
    path = ROOT / name
    with path.open(encoding="utf-8-sig", newline="") as stream:
        rows = list(csv.DictReader(stream))
    return rows, hashlib.sha256(path.read_bytes()).hexdigest()


def observations(rows):
    for row in rows:
        for side in ("1", "2"):
            identity = (row["book_event_id"], row["market_id"], row["price_id" + side])
            terms = (row["game_id"], row["market"], row["side" + side],
                     row["line" + side], row["american" + side])
            receipt = (row["original_url"], row["capture_utc"], row["response_sha256"])
            if not all(identity + receipt) or not all(terms[i] for i in (0, 1, 2, 4)):
                raise ValueError("Incomplete quote identity or receipt")
            yield identity, terms, receipt


def audit():
    editions, source_hash = read("historical_market_reference_all_editions.csv")
    selected, selected_hash = read("historical_complete_slate_market_pairs_v2.csv")
    by_identity = defaultdict(set)
    by_price = defaultdict(set)
    receipts = defaultdict(set)
    archive = set()
    for identity, terms, receipt in observations(editions):
        archive.add((identity, terms, receipt))
        by_identity[identity].add(terms)
        by_price[identity[2]].add(identity)
        receipts[identity].add(receipt)
    chosen = list(observations(selected))
    return dict(all_editions_sha256=source_hash, complete_slate_sha256=selected_hash,
                archive_side_rows=2 * len(editions), archive_distinct_observations=len(archive),
                distinct_composite_ids=len(by_identity), distinct_price_ids=len(by_price),
                composite_ids_with_multiple_receipts=sum(len(v) > 1 for v in receipts.values()),
                composite_ids_with_conflicting_terms=sum(len(v) > 1 for v in by_identity.values()),
                price_ids_spanning_composite_ids=sum(len(v) > 1 for v in by_price.values()),
                selected_side_rows=len(chosen), selected_distinct_observations=len(set(chosen)),
                selected_observations_missing_from_archive=sum(x not in archive for x in chosen))


if __name__ == "__main__":
    print(json.dumps(audit(), indent=2))
