# Original pre-2023 gap counts and publisher puck-line cells

PR #80 base 8d19976b2a09fd1cb64980854068e5c4ade6b9ae. Counting every semicolon-separated missing_fields entry and checking each row against missing_count gives 1,086 missing cells across the 1,009 original games. The distribution is 1,005 Over prices, 16 Under prices, nine total lines, ten each for away and home moneyline, and twelve each for away puck line, away puck-line price and home puck-line price. Totals account for 1,030 of the 1,086 cells. This inventory describes the supplied gap export.

For all twelve games missing puck lines, the [source map](../reproduction/nhl-2026-12-04/pre2023_gap_secondary_pl.csv) preserves the two cell pairs, worksheet rows, official-result cross-check and any invalid prices. All twelve have opposite signed 1.5-goal handicaps. Nine have both valid American prices and matching official scores. Two more have valid prices but conflicting publisher scores. For Washington at Calgary on March 8, 2022, the home price next to the handicap is literally 17. It fails the American-price validation. The initial strict replay stopped here; the final replay retains the original cell and labels the pair invalid. No inferred digit or price replacement.

All twelve original PL source labels are blank. The [publisher manifests](../reproduction/nhl-2026-12-04/sbro_publisher_manifest.json) authenticate the workbook snapshots; individual book, event/side IDs, and pregame observation times remain unknown. The nine internally consistent publisher pairs qualify only as secondary observations. Zero original repairs and zero added Bovada sides. No model, outcome-based ranking, holdout, tier change or inferential test was involved. Next prioritize first-party capture recovery for the missing Over prices, the largest field cohort. The dated v0.1 dispatch rules remain necessary before unchanged registry replay.

December 22 forecast watch: no matching dated native export in the local Gambling/Downloads filename scan or accessible Drive filename search. All 11 native pairs remain pending.

## Reproduction

Execute from repository root using the unmodified private inputs listed below. Compare stdout to the CSV as records. The replay matched all twelve rows on a second run. Verification passed 34 NHL research tests and four pre-2023 coverage tests using unittest discovery in scripts/research (test_nhl*.py) and tests (*pre2023*.py).

```python
import csv
import hashlib
import sys
from pathlib import Path
from openpyxl import load_workbook

directory = Path("docs/research/reproduction/nhl-2026-12-04")
sys.path.insert(0, str(directory))
from sbro_publisher_gap import lookup, read_csv

cache = Path.home() / "Documents/ChatGPT/Gambling/outputs/NHL_SBRO_PUBLISHER_20261218"
gap = Path.home() / "Downloads/NHL_PRE2023_MARKET_GAP_AUDIT.csv"
assert hashlib.sha256(gap.read_bytes()).hexdigest() == "e6599ac39b42d1ee48f526929fcc63e9f25acbb34a5dd97fc227feed4a40cb03"
pairs = lookup(cache)
for name in {p[0] for p in pairs.values()}:
    book = load_workbook(cache / name, read_only=True, data_only=True)
    assert next(book["Sheet1"].values)[10:13] == ("PuckLine", None, "OpenOU")
    book.close()
audit = {r["game_id"]: r for r in read_csv("sbro_publisher_gap.csv")}
writer = csv.writer(sys.stdout, lineterminator="\n")
writer.writerow("game_id,date,away,home,file,visitor_excel_row,home_excel_row,away_handicap,away_price,home_handicap,home_price,price_status,official_score_check,evidence_class".split(","))
ids = set()
with gap.open(newline="", encoding="utf-8-sig") as source:
    for r in csv.DictReader(source):
        fields = {f for f in r["missing_fields"].split(";") if f.startswith("pl_")}
        if not fields:
            continue
        assert fields == {"pl_away","pl_price_away","pl_price_home"}
        key = (r["date"], r["away_abbr"], r["home_abbr"])
        gid = r["game_id"]
        name, i, v, h = pairs[key]
        match = audit[gid]
        assert (match["file"], int(match["visitor_excel_row"])) == (name,i)
        assert gid not in ids and not r["pl_source"].strip()
        ids.add(gid)
        assert abs(v[10]) == 1.5 and v[10] == -h[10]
        valid = all(isinstance(price,int) and abs(price)>=100 for price in (v[11],h[11]))
        writer.writerow((gid,*key,name,i,i+1,*v[10:12],*h[10:12],"VALID_PAIR" if valid else "INVALID_PRICE",match["result_status"],"SECONDARY_BOOK_UNSPECIFIED"))
assert len(ids)==12

```
