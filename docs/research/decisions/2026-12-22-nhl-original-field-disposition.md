# Field-level disposition of the original pre-2023 NHL market gaps

PR #80 base f9689230e08bdaa7eb188bef1c401c142133ac42. The [October 7 continuation chat](https://chatgpt.com/c/6ac676b4-1c2c-83e9-a231-0e371361862f) names the gap audit as the recovered artifact. Its handoff, message d8db1280-5d0f-44ae-8e40-80856e9fc4d6, calls for field-level disposition and before/after missingness. No attachments were surfaced there. The two reviewed betsheet chats supplied December 18 and December 21 context in the returned messages. The Drive filename recheck yielded no December 22 native export. All eleven pairs remain pending.

The [field-level ledger](../reproduction/nhl-2026-12-04/pre2023_original_field_disposition.csv) enumerates all 1,086 original missing cells across 1,009 physical games. The key is official game ID plus missing field. Each row points to a publisher workbook, visitor row and comparison field. For home-side values use the following row. For totals the visitor/home adjacent price is retained under its raw side name. It cannot certify Over/Under orientation. The score-consistency flag is an independent source warning, never a criterion for including a gap. Use the [archive manifest](../reproduction/nhl-2026-12-04/sbro_publisher_manifest.json) for body hashes and retrieval times.

| Season end | Missing before | Secondary observations | Invalid publisher prices | Original cells missing after |
|---|---:|---:|---:|---:|
| 2021 | 986 | 985 | 1 | 986 |
| 2022 | 100 | 99 | 1 | 100 |

The 1,084 secondary observations include cells with blank or differing original source, uncertain side mapping or conflicting publisher final. They are available for lineage review only. Malformed prices are preserved literally. A verified Bovada observation from another edition remains a separate market record. No outcome, model, tier, holdout scoring or production authorization was used. New first-party or original source evidence can now be reconciled directly to each open cell. Frozen v0.1 replay remains gated on the original complete rule release.

Reproduction from repository root with the original private gap CSV follows. Two runs produced identical UTF-8 LF bytes (SHA-256 dc38e3994705f0bcf0df6fde6531d9c69e8933c720768be9daae9a595c0b6974). All 34 scoped NHL research tests and four pre-2023 coverage tests passed via unittest discovery in scripts/research (test_nhl*.py) and tests (*pre2023*.py).

```python
import csv,hashlib
from pathlib import Path
from collections import Counter
d=Path("docs/research/reproduction/nhl-2026-12-04")
gap=Path.home()/"Downloads/NHL_PRE2023_MARKET_GAP_AUDIT.csv"
assert hashlib.sha256(gap.read_bytes()).hexdigest()=="e6599ac39b42d1ee48f526929fcc63e9f25acbb34a5dd97fc227feed4a40cb03"
def records(path):
    with path.open(encoding="utf-8-sig",newline="") as f:return list(csv.DictReader(f))
def index(name):return {r["game_id"]:r for r in records(d/name)}
pub=index("sbro_publisher_gap.csv")
ml=index("pre2023_gap_secondary_ml.csv")
pl=index("pre2023_gap_secondary_pl.csv")
fields={"ml_away":"visitor_close","ml_home":"home_close","pl_away":"away_handicap","pl_price_away":"away_price","pl_price_home":"home_price","total_line":"visitor_total","over_price":"visitor_price_raw","under_price":"home_price_raw"}
rows=[]
for g in records(gap):
    gid=g["game_id"]
    for field in g["missing_fields"].split(";"):
        market="ml" if field.startswith("ml_") else "pl" if field.startswith("pl_") else "total"
        obs=({"ml":ml,"pl":pl,"total":pub}[market])[gid]
        p=pub[gid]; raw=obs[fields[field]]
        status="SECONDARY_ONLY"
        if field!="total_line" and field!="pl_away":
            try:valid=abs(int(raw))>=100
            except ValueError:valid=False
            if not valid:status="INVALID_PUBLISHER_PRICE"
        src=g[market+"_source"]
        rows.append((gid,g["season_end"],g["date"],field,src,p["file"],p["visitor_excel_row"],fields[field],raw,p["result_status"],status,"MISSING"))
assert len(rows)==len(set((r[0],r[3]) for r in rows))==1086
assert len({r[0] for r in rows})==1009
with (d/"pre2023_original_field_disposition.csv").open("w",encoding="utf-8",newline="") as f:
    w=csv.writer(f,lineterminator="\n");w.writerow("game_id,season_end,date,original_missing_field,original_source,publisher_workbook,visitor_excel_row,publisher_field,publisher_raw_value,official_score_check,publisher_status,original_after_audit".split(","));w.writerows(rows)
print(Counter((r[1],r[10]) for r in rows))
```
