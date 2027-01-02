# September versus October Bovada prices on four opening games

PR #80 base 4730d62ab41c6757a8559194972d7ca9fa8c4399. Compare the September 7, 2024 pregame edition from the [early recovery](2026-12-22-nhl-early-multisport-editions.md) with the October 2 or 7 v4 observation on the same official game, ordered teams and scheduled start. Pair sides only within their respective original captures. De-vig by dividing each implied probability by the sum for both sides. Compute changes in percentage points for the away side or Over only when the line is identical. Whole-goal totals shares are conditional on a decisive outcome.

| Market | Matched lines | Changed side prices on matched lines | Mean absolute change in normalized share |
|---|---:|---:|---:|
| ML | 4/4 | 8/8 | 1.393 pp |
| PL | 4/4 | 6/8 | 0.833 pp |
| Total | 3/4 | 0/6 | 0.000 pp |

St. Louis–Seattle moved from 6 (Over -105) to 5.5 (Over -117), changing both the event being forecast and its push eligibility. Keep the two thresholds distinct in market-relative calibration. This game and Boston–Florida also changed bookmaker event IDs between observations despite identical official identities and scheduled starts. A same-book-ID-only join would discard two of four games; collapsing quote IDs would lose their distinct provenance. Each edition remains an observed snapshot. The four-game descriptive panel gives no closing-price inference, continuous price history, stable uncertainty interval or promotion evidence.

Run the following against the pinned inputs. All 24 side pairs reconciled by physical game, market and side. All 34 scoped NHL tests passed. At 05:30:42 UTC the [official December 21 scoreboard](https://api-web.nhle.com/v1/score/2026-12-21?check=20261222T053042Z) still showed four finals and Carolina–Vegas live. Private capture NHL_FINAL_20261222T053042Z/score.json SHA-256 57bfd5def336c5bf42a068f19a7db16139c629ca6f165276c679004696e39751. The full-slate comparison awaits its final.

```python
import csv,io,subprocess
from collections import Counter
from statistics import mean
base="4730d62ab41c6757a8559194972d7ca9fa8c4399"
folder="docs/research/reproduction/nhl-2026-12-04/"
def rows(name):
    return csv.DictReader(io.StringIO(subprocess.check_output(["git","show",base+":"+folder+name+".csv"]).decode("utf-8-sig")))
def key(r): return r["game_id"],r["market"],r["side"]
early={key(r):r for r in rows("october_2024_early_multisport_sides") if r["capture_utc"]=="20240907174241"}
later={key(r):r for r in rows("wayback_v4_selected_sides") if key(r) in early}
assert len(early)==len(later)==24
def implied(a):
    v=100 if a=="EVEN" else int(a)
    return 100/(100+v) if v>0 else -v/(100-v)
def share(r,s):
    p,q=implied(r["american"]),implied(s["american"])
    return p/(p+q)
for market,side,other in [("Moneyline","A","H"),("Puck Line","A","H"),("Total","O","U")]:
    diffs=[]; counts=Counter()
    for gid in sorted({k[0] for k in early}):
        e,f=early[gid,market,side],early[gid,market,other]
        l,m=later[gid,market,side],later[gid,market,other]
        assert e["capture_utc"]==f["capture_utc"]<l["capture_utc"]==m["capture_utc"]
        assert all(e[k]==l[k] for k in ("league_start_utc","away_abbr","home_abbr"))
        assert e["book_event_id"]==f["book_event_id"] and l["book_event_id"]==m["book_event_id"]
        print("book IDs",gid,e["book_event_id"],l["book_event_id"])
        if (e["handicap"],f["handicap"])!=(l["handicap"],m["handicap"]):
            counts["changed line"]+=1;continue
        delta=100*(share(l,m)-share(e,f))
        diffs.append(abs(delta))
        counts["changed price sides"]+=sum(a["american"]!=b["american"] for a,b in [(e,l),(f,m)])
        print(gid,market,round(delta,3))
    print(market,dict(counts),len(diffs),round(mean(diffs),3) if diffs else None)

```
