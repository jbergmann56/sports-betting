# December 30 23:00 CT — E1 Phase 6 numerical replay
Night Dec30–31. Opening plan d7b153cf783e181b9ca93dde99f6d57885460e84 unchanged. Entry 866381947209e89ccd049850fa2e3793c549e783; PR31 closed unmerged, PR95 open draft (119 commits, 121 changed files at entry). Both entry workflows completed success. Objective: test whether the recovered non-receipt-identical Phase 6 code describes the actual historical numerical transformation; no refit, no new scoring for betting, no production changes.

## E1 results
Recovered original private R13 run_receipt.json, model_input.csv (88,301 bytes), board_input.json (19,657), espn_bowls.json (801,371); P6 receipt.json, model.json (132,430), research.csv (184,648). Five file SHA256 fingerprints match their original receipts, model hash also matches release fingerprint, R13 receipt hash matches P6 parent. The postseason.json direct fetch returned 404; not needed for this restricted replay because all 34 included games are neutral and the archived board/ESPN identities supply fixture/venue information. No assertion of complete original publisher replay. Candidate source: https://github.com/jbergmann56/sports-betting/blob/7dabb0272f330e7fff002ee0e3e5b16df661a35b/scripts/research/ncaafb_p6.py and ncaafb_p6_report.py at same ref. Original historical script bytes still unresolved (1/4 input fingerprints reproduced in prior run), 12 historical data pins not verified. Drive searches for ncaafb_p6, schedule_2015.csv, training.csv returned no results; inspected Library results did not contain exact target artifacts. Not proof of absence.

Declared cutoff Dec15 22:18:26Z. R13 schedule has 823 unique IDs, 775 completed, 48 masked future targets. All completed rows passed scheduled start +24h gate and valid final/venue checks. Sum-zero least squares rank 138/138, 138 teams eligible. Original model support 2,851 physical historical records (reflected for symmetry, not 5,702 independent observations). P6 research ledger 210 rows, 204 scored sides (68 per market, 34 physical games), six suspended sides excluded. For scored rows exact board fixture join and neutral ESPN venue. Recomputed strength and expected points at six-decimal precision, analog weights and settlement probability vector using archived model support. Results:
| Field | Exact count /204 | Within 1e-10 /204 | Max absolute deviation |
|---|---:|---:|---:|
| strength_diff | 204 | 204 | 0 |
| expected_points_input | 204 | 204 | 0 |
| effective_games | 162 | 204 | 4.547473508864641e-13 |
| p_win | 181 | 204 | 2.220446049250313e-16 |
| p_push | 196 | 204 | 1.3877787807814457e-17 |
| p_loss | 181 | 204 | 2.220446049250313e-16 |

Initial execution computed rows but failed serializing NumPy integer counts to JSON; added scalar conversion, reran successfully (exit 0). All probability vectors normalized to 1 within 1e-12. No new permanent tests or integrated regression certification. Numeric replay strongly supports the separate P6 transformation on this population despite nonmatching original script fingerprints. It does not certify historical feature availability or demonstrate absence of leakage: source observation after cutoff, schedule+24h is an assumed availability gate, and original source revisions, quote executability, historical training bytes and P7 replay remain unresolved. No new Brier/log loss or outcomes.

## Reproduction (research-only, local original receipt-verified files)
Run with Python/NumPy and the seven named archived files in an authorized private directory. Below is the core independent replay; aggregate output only. It intentionally does not emulate the complete publisher/quote validation and is limited to neutral fixtures.
```python
import csv, json, hashlib, math, sys
from pathlib import Path
from datetime import datetime, timedelta
from collections import defaultdict, Counter
import numpy as np
p = Path(sys.argv[1])
read = lambda n: (p/n).read_bytes()
sha = lambda b: hashlib.sha256(b).hexdigest()
js = lambda n: json.loads(read(n))
rows = lambda n: list(csv.DictReader(read(n).decode("utf-8-sig").splitlines()))
stamp = lambda s: datetime.fromisoformat(s.replace("Z", "+00:00"))
r, q = js("run_receipt.json"), js("receipt.json")
assert sha(read("run_receipt.json")) == q["parent_receipt"] and not r["playoffs_added"]
for n in ("model_input.csv", "board_input.json", "espn_bowls.json"):
    assert sha(read(n)) == r["files"][n]
for n in ("model.json", "research.csv"):
    assert sha(read(n)) == q["outputs"][n]
assert sha(read("model.json")) == q["model_sha256"]
schedule = rows("model_input.csv")
assert len({g["game_id"] for g in schedule}) == len(schedule)
completed = [g for g in schedule if g["completed"] == "True"]
pending = {g["game_id"]:g for g in schedule if g["completed"] == "False"}
assert len(completed)+len(pending)==len(schedule)
assert all(not g["away_points"] and not g["home_points"] for g in pending.values())
cutoff = stamp(r["feature_cutoff"])
ix = {t:i for i,t in enumerate(sorted({g[k] for g in completed for k in ("a","h")}))}
x = np.zeros((len(completed)+1,len(ix))); y=np.zeros(len(x)); x[-1]=1
totals=defaultdict(list)
for i,g in enumerate(completed):
    assert stamp(g["start_date"])+timedelta(hours=24)<=cutoff
    assert g["neutral_site"] in ("True","False")
    a,h=g["a"],g["h"]; ap,hp=float(g["away_points"]),float(g["home_points"])
    assert a!=h and ap!=hp and min(ap,hp)>=0 and all(map(math.isfinite,(ap,hp)))
    x[i,ix[a]],x[i,ix[h]]=1,-1
    y[i]=ap-hp+(2.5 if g["neutral_site"]=="False" else 0)
    totals[a].append(ap+hp); totals[h].append(ap+hp)
beta,_,rank,_=np.linalg.lstsq(x,y,rcond=None)
assert rank==len(ix)
table={t:(beta[i],np.mean(totals[t])) for t,i in ix.items() if len(totals[t])>=3}
board={(g["tip"],g["away"]+" @ "+g["home"]):g["reference_id"] for g in js("board_input.json")}
neutral={e["id"]:e["competitions"][0]["neutralSite"] for e in js("espn_bowls.json")["events"]}
model=js("model.json")
data=np.array([g[3:] for g in model["support"]],float)
strength,points,margin,total=np.vstack([data,data*[-1,1,-1,1]]).T
rr=rows("research.csv"); errors=defaultdict(list); counts=Counter(); games=set()
for g in rr:
    if g["status"]!="SCORED_EV": continue
    f=pending[board[g["tip"],g["matchup"]]]; a,h=f["a"],f["h"]
    assert neutral[g["espn_id"]] is True
    s=round(float(table[a][0]-table[h][0]),6)
    t=round(float((table[a][1]+table[h][1])/2),6)
    d=((strength-s)/model["bandwidth"][0])**2+((points-t)/model["bandwidth"][1])**2
    for scale in model["scales"]:
        w=np.exp(-.5*d/scale**2); w/=w.sum()
        ess=1/np.square(w.reshape(2,-1).sum(axis=0)).sum()
        if ess>=model["min_games"]: break
    else: raise ValueError("ESS unsupported")
    m=g["market"]; side=g["side"]; line=float(g["line"]) if g["line"] else None
    edge=total-line if m=="Total" else margin.copy()
    if side in ("Under","Home"): edge=-edge
    if m=="Spread": edge=edge+line
    probs=[float(w[z].sum()) for z in (edge>0,edge==0,edge<0)]
    assert abs(sum(probs)-1)<1e-12
    for k,v in zip(("strength_diff","expected_points_input","effective_games","p_win","p_push","p_loss"),(s,t,ess,*probs)):
        errors[k].append(abs(v-float(g[k])))
    counts[m]+=1; games.add(g["event_id"])
print(len(games),dict(counts),{k:(float(max(v)),int(sum(i==0 for i in v)),int(sum(i<=1e-10 for i in v))) for k,v in errors.items()})
```

## E2/E5 and remaining plan
Fresh public source comparison: https://www.bovada.lv/sports/specials/parlay-booster versus https://static.bovada.lv/sports/specials/parlay-booster : Dec30 cross-sport three matches, two original/boosted discrepancies with declared reference times 10:45 vs 03:00 ET; Miami-Utah six matched promotions no displayed price discrepancies; dated Dec30 soccer six matches, three boosted differences; NBA five matched identities, one boosted difference, one different identity on each source. December31 dated page contains promotional categories, not executable receipts. A third-party same-game pick listing does not establish original bookmaker custody. No qualifying offers admitted. Direct git ls-remote failed 128 DNS, entry CI 2/2 succeeded, no consolidated receipt. Prior 41/260 core tests, 287 inventory incl 27 self-tests. Evidence unchanged: 34 frozen games, 10 strict, 1 supplemental, 12 provisional, 11 pending, zero qualified joint observations; Brier deltas P7-P6 strict +.000896468,+.004695844,+.006350462; provisional -.002456359,+.000533948,+.000265132. No new economic or P&L evaluation. Formal 7/16 complete unchanged: E1 advanced numerical replay; E2 partial; E3 pending; E4 blocked; E5.1 blocked; E5.3 pending. Next: compare exact P7 lock to P6 replay output, identify P7 transformation bytes and perform independent replay; verify historical training input bytes and seek original timestamped evidence. No wager, production, model role, sizing or account-data changes.
