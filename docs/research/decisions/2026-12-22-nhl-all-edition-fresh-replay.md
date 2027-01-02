# Fresh original-response replay for all 218 historical NHL games

PR #80 base b2359305f764a9336f962283a4774a8f569a8eb2. The 26 [complete-slate response receipts](2026-12-22-nhl-complete-slate-retrieval-receipts.md) also cover additional prices outside the selected complete-date portfolio. Twelve distinct response keys remained in the full all-edition ledger. All twelve replayed at their exact archive timestamps with matching SHA-256; one HTTP failure succeeded on retry. The [supplemental receipts](../reproduction/nhl-2026-12-04/historical_remaining_archive_receipts.csv) preserve all thirteen attempts and separate request/completion times. Private original bytes are in Gambling/outputs/NHL_REMAINING_RECEIPTS_20261222T065535Z.

Reconcile every row of historical_market_reference_all_editions.csv to the newly downloaded bodies using the tuple of historical capture timestamp, original URL and expected body digest. Within each body, join each side by bookmaker event ID, market ID and price ID; compare side orientation, raw American price and signed handicap. All 1,392 side observations in 696 two-sided markets match across 232 editions of 218 unique games. The original 26 bodies cover 534 pairs across all editions; the additional twelve cover 162. An edition can cover more games than those selected for a complete date, which explains why the previous complete-date export had only 504 pairs. Count a game once per specified horizon and retain actual timestamps for alternate editions. Closing-price status and forecast issuance remain separate evidence questions.

Zero source mismatches and zero additional games. No target results, model scores or holdout were opened. All 34 scoped NHL research tests passed using unittest discovery in scripts/research (test_nhl*.py). December 22 native forecast watch found no dated export in accessible Drive; eleven pairs remain pending. The dated original segment v0.1 dispatch remains outstanding.

## Reproduction

Use the two private cache directories named below. The final counts are 38 distinct captures, 232 game editions, 218 games and 1,392 matching sides, with an empty missing list.

```python
import csv, hashlib, json, gzip
from collections import defaultdict,Counter
from datetime import datetime
from pathlib import Path
d=Path("docs/research/reproduction/nhl-2026-12-04")
out=Path.home()/"Documents/ChatGPT/Gambling/outputs"
def read(f):
    with (d/f).open(encoding="utf-8-sig",newline="") as src:return list(csv.DictReader(src))
markets=read("historical_market_reference_all_editions.csv")
sources=defaultdict(list)
for m in markets:sources[(m["capture_utc"],m["original_url"],m["response_sha256"])].append(m)
replayed=set();events=set();ngames=set();verified=0
for ledger,cache in [("historical_complete_slate_archive_receipts.csv","NHL_COMPLETE_RECEIPTS_20261222T065314Z"),("historical_remaining_archive_receipts.csv","NHL_REMAINING_RECEIPTS_20261222T065535Z")]:
    for r in read(ledger):
        if r["status"]!="VERIFIED":continue
        k=r["capture_utc"],r["original_url"],r["expected_sha256"]
        assert k not in replayed and datetime.fromisoformat(r["request_utc"])<=datetime.fromisoformat(r["completion_utc"])
        b=(out/cache/(k[0]+".body")).read_bytes();assert hashlib.sha256(b).hexdigest()==k[2]==r["received_sha256"]
        data=json.loads(gzip.decompress(b) if b.startswith(b"\x1f\x8b") else b)
        quotes={}
        for g in data:
            for e in g["events"]:
                for dg in e["displayGroups"]:
                    for m in dg["markets"]:
                        for o in m["outcomes"]:
                            p=o.get("price",{})
                            if p.get("id"):quotes[(str(e["id"]),str(m["id"]),str(p["id"]))]=(o["type"],str(p["american"]),str(p.get("handicap","")))
        for m in sources[k]:
            for side in ("1","2"):
                tag,price,line=quotes[(m["book_event_id"],m["market_id"],m["price_id"+side])]
                assert (tag,price,line)==tuple(m[f+side] for f in ("side","american","line"))
                verified+=1
            events.add((k,m["game_id"]));ngames.add(m["game_id"])
        replayed.add(k)
print(len(replayed),len(events),len(ngames),verified,"missing",[k[0] for k in sources.keys()-replayed])
```
