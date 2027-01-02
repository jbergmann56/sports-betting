# Aggregate spread forecasts at the archived bookmaker handicaps

December 20, 07:11 UTC scheduled run. Open PR #80 base 8d6c2763ae2697295d765e0b4bcfdfe67f61f82b. The previous run completed the December 19 publisher cohort. PuckCast's December 20 dated page still said preliminary and its current page showed December 19. No game-day revision qualified. This run follows up the [fixed-threshold spread study](2026-12-20-nhl-gs-aggregate-spread-srs.md) by evaluating the original home-margin models at actual archive-backed spread lines.

| Slate date | Home handicap | Book no-vig P(home covers) | Pooled | Structural SRS |
|---|---:|---:|---:|---:|
| 2023-11-28 | −1.5 | .52174 | .53608 | .53534 |
| 2023-12-07 | −2.5 | .47826 | .51797 | .54273 |
| 2024-01-11 | −2.5 | .51083 | .51797 | .53584 |
| 2024-01-16 | −4.5 | .50000 | .35788 | .43071 |
| 2024-10-09 | −0.5 | .50000 | .54304 | .48459 |
| 2024-12-12 | −4.5 | .47826 | .44680 | .51390 |
| 2024-12-27 | +1.5 | .51518 | .67203 | .60627 |
| 2025-01-16 | −7.5 | .49567 | .31607 | .43271 |

Eight regular dates (four per season); two playoff dates excluded. Join the physical games to the scheduled IDs and same-coupon aggregate event, capture and market. Normalize the two implied probabilities to remove the book margin. Fit the pooled intercept and original ridge-SRS challenger only on earlier seasons. Threshold is the negative of the signed home handicap. Score one absolute probability gap per slate. Mean absolute gap from market was 4.72 percentage points for structural SRS and 7.68 for pooled. SRS minus pooled gap averaged −0.77 points in season-end 2024 and −5.15 in 2025. Omitting each date and its calendar week in turn gave pooled differences from −3.74 to −1.72 points. These are influence ranges on sparse, previously examined dates. No multiple-testing inference or untouched validation.

Closeness to the market measures agreement; it cannot determine winner prediction accuracy or profitability. The analysis did not grade target outcomes. The model estimates are retrospective; original feature availability at quote time and bookmaker settlement remain unverified. Retain existing authority. Next verify the exact aggregate spread settlement convention and separation from reserved holdouts before outcome scoring. The separate PuckCast game-day cutoff remains 13:00 UTC.

## Reproduction

Run from the repository root with the directory containing the two hash-pinned private V13/V14 CSVs. The three public quote and membership ledgers are pinned by the research base above; each scope row identifies the original capture URL, timestamp and raw response SHA-256. The snippet reproduces the eight rows and means. All 30 scoped tests passed with `python -m unittest discover -s scripts/research -p "test_nhl*.py" -q`. Previously recorded wider-suite exceptions remain open.

```python
import csv,hashlib,math,sys
from pathlib import Path
from datetime import date
from statistics import mean
sys.path.insert(0,"docs/research/reproduction/nhl-gs-2026-12-03")
import aggregate_home_away as m
root=Path(sys.argv[1]); repo=Path("docs/research/reproduction/nhl-2026-12-04")
def table(p):
    with p.open(encoding="utf-8-sig",newline="") as f:return list(csv.DictReader(f))
a=root/"NHL_DB_DAY0_MARKET_COMPLETE_AUTH_V13.csv";b=root/"NHL_GRAND_SALAMI_DAILY_HISTORY_V1.csv"
assert hashlib.sha256(a.read_bytes()).hexdigest()=="ae2b264667e91ea1fc16e2b35ca9f840ff8624750cd6d84bc5f65ee10ae5df12"
assert hashlib.sha256(b.read_bytes()).hexdigest()=="bbb0a6944bae7c4993079d842c3d28732ff9e9e5ccec6ccfc68c1d67f99eae4e"
rows,ledger=m.load(a,b)
ident=table(a)
sides=table(repo/"grand_salami_archived_market_sides.csv")
scope=table(repo/"grand_salami_archived_slate_scope.csv")
def implied(x):
    n=100 if x=="EVEN" else int(x)
    return 100/(100+n) if n>0 else -n/(100-n)
results=[]
for board in table(repo/"grand_salami_archived_total_line_comparison.csv"):
    if board["phase"]!="R":continue
    d=board["slate_date"];eid=board["aggregate_event_id"];yr=int(d[:4])+int(int(d[5:7])>=7)
    [s]=[s for s in scope if s["book_event_id"]==eid]
    assert s["scope_status"]=="SCHEDULE_AND_COUPON_AGREE" and int(s["seconds_before_first_league_start"])>0
    assert set(s["scheduled_game_ids"].split("|"))=={r["game_id"] for r in ident if r["date"]==d}
    pair={r["side"]:r for r in sides if r["book_event_id"]==eid and r["market"]=="Puck Line" and r["capture_utc"]==s["capture_utc"]}
    h,z=pair["H"],pair["A"];line=float(h["handicap"])
    assert line==-float(z["handicap"]) and abs(line)%1==.5 and h["market_id"]==z["market_id"]
    hp,ap=implied(h["american"]),implied(z["american"])
    slate=ledger[yr,d];train=[r for r in rows if r["year"]<yr]
    est=[]
    for flag in (False,True):
        i,k,v=m.fit(train,flag);mu=sum(i+k*r["srs"] for r in slate)
        est.append(1-m.normal_cdf(-line,mu,math.sqrt(v*len(slate))))
    results.append((d,eid,line,hp/(hp+ap),*est))
for r in results:print(*r)
print("mean absolute gaps",*[mean(abs(r[k]-r[3]) for r in results) for k in (4,5)])
```
