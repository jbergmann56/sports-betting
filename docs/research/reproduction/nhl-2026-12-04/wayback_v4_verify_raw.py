"""Check each historical selected NHL side against its retained bookmaker body."""
import csv
import gzip
import hashlib
import json
import sys
from collections import defaultdict
from pathlib import Path


def verify(cache, ledger):
    groups = defaultdict(list)
    for row in ledger:
        groups[row["response_sha256"]].append(row)
    bodies = {}
    for path in cache.iterdir():
        if path.is_file():
            digest = hashlib.sha256(path.read_bytes()).hexdigest()
            if digest in groups:
                bodies[digest] = path
    missing = groups.keys() - bodies.keys()
    if missing:
        raise ValueError(f"Missing retained response(s): {sorted(missing)}")
    compressed = 0
    for digest, rows in groups.items():
        raw = bodies[digest].read_bytes()
        if hashlib.sha256(raw).hexdigest() != digest:
            raise ValueError("Body changed during verification")
        if raw.startswith(b"\x1f\x8b"):
            raw = gzip.decompress(raw)
            compressed += 1
        blocks = json.loads(raw)
        wanted = {r["book_event_id"] for r in rows}
        quotes = defaultdict(list)
        for block in blocks:
            for event in block.get("events", []):
                if str(event["id"]) not in wanted:
                    continue
                for display in event["displayGroups"]:
                    for market in display["markets"]:
                        for side in market["outcomes"]:
                            price = side.get("price") or {}
                            key = tuple(map(str, (event["id"], market["id"], side["id"], price.get("id"))))
                            quotes[key].append((event, display, market, side, price))
        for r in rows:
            key = tuple(r[k] for k in ("book_event_id","market_id","outcome_id","price_id"))
            [match] = quotes[key]
            event, display, market, side, price = match
            period = market.get("period") or {}
            if (event.get("type") != "GAMEEVENT" or event.get("sport") != "HCKY"
                    or event.get("status") != "U" or event.get("live") is not False
                    or display.get("description") != "Game Lines"
                    or market.get("status") != "O" or side.get("status") != "O"
                    or period.get("description") != "Game" or period.get("main") is not True
                    or period.get("live") is not False):
                raise ValueError(f"Unexpected event, period or open status for {key}")
            if r["side"] in ("A", "H"):
                competitors = [c for c in event["competitors"] if c["id"] == side.get("competitorId")]
                if len(competitors) != 1 or competitors[0].get("home") is not (r["side"] == "H"):
                    raise ValueError(f"Competitor orientation mismatch for {key}")
            if (str(event["startTime"]) != r["book_start_ms"]
                    or market["description"] != r["market"] or side["type"] != r["side"]
                    or str(price["american"]) != r["american"]
                    or str(price.get("handicap", "")) != r["handicap"]):
                raise ValueError(f"Source field mismatch for {key}")
    return len(groups), compressed, sum(map(len, groups.values()))


if __name__ == "__main__":
    with Path(__file__).with_name("wayback_v4_selected_sides.csv").open(newline="", encoding="utf-8-sig") as f:
        print("bodies / gzip bodies / verified sides:", verify(Path(sys.argv[1]), csv.DictReader(f)))
