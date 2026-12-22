# Publisher opening and closing prices for ten pre-2023 missing-moneyline games

December 22 overnight run, PR #80 base efbff21a25583cece47fbedfef5917d9f7bd9c96. The [direct V3 repair check](2026-12-22-nhl-pre2023-ml-repair-overlap.md) found no corresponding observation on any of the ten dates. The archived SportsbookReviewsOnline publisher workbooks do have paired visitor and home Open and Close fields for all ten. Four games come from season-end 2021 and six from season-end 2022. The [ten-row ledger](../reproduction/nhl-2026-12-04/pre2023_gap_secondary_ml.csv) preserves all 40 raw prices, workbook filenames, and Excel row numbers. Opening and closing prices remain distinct observations.

Ordered clubs and dates matched uniquely in the two publisher workbooks. Eight publisher finals match the independently verified official finals. The January 13 Montreal–Toronto and March 4 Toronto–Vancouver publisher finals conflict with the official record. Both remain flagged. All ten original gap rows have blank ml_source. The publisher files identify neither the bookmaker per row nor original event IDs, side-price IDs or pregame capture timestamps. Their 2022 archive timestamps authenticate the workbooks. They cannot establish when someone could have observed each price. Zero frozen cells filled and zero Bovada quotes admitted. Use the source map for provenance research only.

The [archived source manifest](../reproduction/nhl-2026-12-04/sbro_publisher_manifest.json) provides the publisher URLs, Internet Archive capture instants, body hashes and retrieval receipts. The statistical task here is exhaustive source reconciliation on the original ten IDs. No model, holdout, scoring or inference entered selection. The next original-cell repair requires evidence identifying the intended source for these ten blank-source records. Use direct book observations as a separately identified cohort if recovered. Frozen v0.1 replay still requires the original dated rule payload.

December 22 native forecast searches in accessible Drive, local Gambling and Downloads produced no new dated export on this run. All 11 pairs remain pending.

## Reproduction

Run the snippet from the repository root with the original gap file and archived workbooks in the named directories. Compare its stdout as CSV with the committed ledger. The workbook loader checks the original archived body digests. Verification passed 34 scoped NHL research tests and four pre-2023 coverage tests with unittest discovery in scripts/research (test_nhl*.py) and tests (*pre2023*.py).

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
for name in {pair[0] for pair in pairs.values()}:
    book = load_workbook(cache / name, read_only=True, data_only=True)
    assert next(book["Sheet1"].values)[8:11] == ("Open","Close","PuckLine")
    book.close()
audit = {r["game_id"]: r for r in read_csv("sbro_publisher_gap.csv")}
writer = csv.writer(sys.stdout, lineterminator="\n")
writer.writerow("game_id,date,away,home,source_file,visitor_excel_row,home_excel_row,visitor_open,home_open,visitor_close,home_close,official_score_check,evidence_class".split(","))
ids = set()
with gap.open(newline="", encoding="utf-8-sig") as source:
    for r in csv.DictReader(source):
        if not {"ml_away","ml_home"}.intersection(r["missing_fields"].split(";")):
            continue
        key = (r["date"],r["away_abbr"],r["home_abbr"])
        game = r["game_id"]
        name, i, v, h = pairs[key]
        match = audit[game]
        assert (match["file"],int(match["visitor_excel_row"])) == (name,i)
        assert not r["ml_source"].strip() and game not in ids
        ids.add(game)
        prices = (v[8], h[8], v[9], h[9])
        assert all(isinstance(x,int) and abs(x)>=100 for x in prices)
        writer.writerow((game,*key,name,i,i+1,*prices,match["result_status"],"SECONDARY_BOOK_UNSPECIFIED"))
assert len(ids)==10
```
