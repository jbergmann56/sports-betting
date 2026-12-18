"""Verify every selected v2 price against the corresponding archived bookmaker bytes."""
import argparse
import base64
import csv
import gzip
import hashlib
import json
from collections import Counter
from pathlib import Path

DATA = Path(__file__).resolve().parents[2] / "docs/research/reproduction/nhl-2026-12-04"
MANIFEST = DATA / "wayback_pregame_boards_v2_manifest.json"


def one(items):
    value, = items
    return value


def verify(cache):
    prices = []
    for part in json.loads(MANIFEST.read_text())["parts"]:
        filename = part["file"]
        canonical = (DATA / filename).read_bytes().replace(b"\r\n", b"\n")
        if hashlib.sha256(canonical).hexdigest() != part["sha256_lf"]:
            raise ValueError(f"Frozen CSV digest mismatch for {filename}")
        with (DATA / filename).open(newline="", encoding="utf-8") as source:
            prices.extend(csv.DictReader(source))
    sources = {}
    for name in ("capture_manifest", "retry_manifest", "final_retry_manifest"):
        manifest = json.loads((DATA / f"wayback_coupon_{name}.json").read_text())
        for record in manifest if isinstance(manifest, list) else [manifest]:
            digest = record.get("sha256") or record.get("response_sha256")
            if digest:
                sources[record["capture_utc"], record["url"], digest] = record["cdx_digest"]

    payloads = {}
    observed = Counter()
    for row in prices:
        key = row["capture_utc"], row["original_url"], row["response_sha256"]
        if key not in payloads:
            archive_digest = sources[key]
            body = (cache / f"{key[0]}-{archive_digest}.json").read_bytes()
            if (hashlib.sha256(body).hexdigest() != key[2] or
                    base64.b32encode(hashlib.sha1(body).digest()).decode() != archive_digest):
                raise ValueError(f"Archive digest mismatch at {key[0]}")
            payloads[key] = json.loads(gzip.decompress(body) if body.startswith(b"\x1f\x8b") else body)
        event = one(e for group in payloads[key] for e in group["events"] if str(e["id"]) == row["book_event_id"])
        market = one(m for g in event["displayGroups"] if g["description"] == "Game Lines"
                     for m in g["markets"] if str(m["id"]) == row["market_id"])
        side = one(o for o in market["outcomes"] if str(o["id"]) == row["outcome_id"])
        price = side["price"]
        source_values = (event["description"], str(event["startTime"]), market["description"],
                         side["type"], str(price["id"]), str(price.get("handicap", "")), price["american"])
        fields = ("matchup", "book_start_ms", "market", "side", "price_id", "handicap", "american")
        if source_values != tuple(row[f] for f in fields):
            raise ValueError(f"Bookmaker fields differ for outcome {row['outcome_id']}")
        if event["live"] or not market["period"]["main"] or market["period"]["live"] or (
                market["status"], side["status"]) != ("O", "O"):
            raise ValueError(f"Ineligible market state for {row['outcome_id']}")
        observed[row["game_id"], row["market"], row["side"]] += 1
    expected = {(g, m, s) for g in {r["game_id"] for r in prices}
                for m in ("Moneyline", "Puck Line", "Total") for s in ("OU" if m == "Total" else "AH")}
    if set(observed) != expected or set(observed.values()) != {1} or len(observed) != 792:
        raise ValueError("Incomplete or duplicate cohort")
    return len(observed), len(payloads)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("cache", type=Path)
    sides, captures = verify(parser.parse_args().cache)
    print(f"Verified {sides} sides against {captures} selected archive captures.")
