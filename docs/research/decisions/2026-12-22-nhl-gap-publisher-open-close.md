# Which publisher snapshot matches the retained line and Under price?

PR #80 base 8aa50cc99e645aeff81b4608556e91359fc94672. For each of the 990 games with an absent Over and the explicit flancast archive label, reopen the digest-verified original SBRO workbook, match date and ordered clubs, then compare the retained total line and Under price separately to each snapshot. Require both team rows at the same line and compare the home-row adjacent price with the retained Under. Use the [publisher capture receipts](../reproduction/nhl-2026-12-04/sbro_publisher_manifest.json) and [field-source audit](2026-12-22-nhl-gap-workbook-ou-cells.md).

| Season end | Games | Match close only | Match both | Match open only | Neither |
|---|---:|---:|---:|---:|---:|
| 2021 | 942 | 816 | 126 | 0 | 0 |
| 2022 | 48 | 41 | 7 | 0 | 0 |
| Total | 990 | 857 | 133 | 0 | 0 |

All 990 retained line/Under combinations agree with the closing columns. Opening versus closing is identifiable from these fields on 857 games. For all 133 ambiguous games the visitor price also has the same value at both snapshots. Thus choosing between those two editions does not change the candidate visitor-side number for any of the 133. One closing visitor price (game 2020020759) is the malformed literal a100. No correction was imputed.

This establishes consistency of the retained values with the publisher's closing data across both seasons. It does not establish per-side label, sportsbook identity or original observation time. The 989 parsable counterparts remain secondary data. Zero original prices repaired. No outcomes, probabilities, model selection or holdout tests were used. For these games, further matching on closing versus opening numbers cannot supply the missing provenance. Seek original publisher field definitions and book-specific records instead. The dated v0.1 registry remains outstanding.

December 22 forecast watch: accessible Drive's dated NHL filename query found no native export. All 11 pairs remain pending. Verification passed 34 scoped NHL research and four pre-2023 coverage tests using unittest discovery in scripts/research (test_nhl*.py) and tests (*pre2023*.py).

## Reproduction

Run from the repository root with the original private gap audit and publisher cache.

```python
import csv, hashlib, sys
from collections import Counter
from pathlib import Path
from decimal import Decimal, InvalidOperation

base = Path("docs/research/reproduction/nhl-2026-12-04")
sys.path.insert(0, str(base))
from sbro_publisher_gap import lookup
cache = Path.home() / "Documents/ChatGPT/Gambling/outputs/NHL_SBRO_PUBLISHER_20261218"
pairs = lookup(cache)
gap = Path.home() / "Downloads/NHL_PRE2023_MARKET_GAP_AUDIT.csv"
assert hashlib.sha256(gap.read_bytes()).hexdigest() == "e6599ac39b42d1ee48f526929fcc63e9f25acbb34a5dd97fc227feed4a40cb03"
def number(value):
    try:
        return Decimal(str(value))
    except InvalidOperation:
        return None
counts = Counter()
conflicts = Counter()
with gap.open(encoding="utf-8-sig", newline="") as source:
    for r in csv.DictReader(source):
        if "over_price" not in r["missing_fields"].split(";") or r["total_source"] != "SportsbookReview archive via flancast90; book unspecified":
            continue
        name, row, away, home = pairs[r["date"],r["away_abbr"],r["home_abbr"]]
        line, under = map(number, (r["total_line"], r["under_price"]))
        assert line is not None and under is not None
        hits = {}
        for label,i in (("open",12),("close",14)):
            if number(away[i]) == line == number(home[i]) and number(home[i+1]) == under:
                hits[label] = number(away[i+1])
        status = "+".join(hits) or "neither"
        counts[r["season_end"],status] += 1
        if len(hits) == 2:
            conflicts[r["season_end"],"different" if hits["open"] != hits["close"] else "same"] += 1
        if "close" in hits and (hits["close"] is None or abs(hits["close"])<100):
            print("invalid closing visitor price",r["game_id"],repr(away[15]))
assert sum(counts.values()) == 990
print(sorted(counts.items()))
print(sorted(conflicts.items()))
```
