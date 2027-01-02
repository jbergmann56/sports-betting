# Reconstructed V13 spread probabilities on four archived 2024–25 boards

PR #80 base 65741d0c7cfef20ffc9231558f2d8944310ccf6c. Use all four regular-season boards after the V13 estimation seasons identified in the [input audit](2026-12-22-nhl-gs-v13-market-inputs.md). Rebuild the five histograms from 2,621 games, convolve once per constituent, and compare home cover probability at the actual half-goal handicap against normalized two-sided Bovada odds in that same archived response. All 40 game inputs passed the ID, two-sided market and pre-slate checks. Histograms and independence assumption follow the [November 14 regression fixture](2026-12-22-nhl-nov14-margin-replay.md).

| Date | Home handicap | V13 home cover | Book no-vig | Difference (percentage points) |
|---|---:|---:|---:|---:|
| 2024-10-09 | -0.5 | 47.35% | 50.00% | -2.65 |
| 2024-12-12 | -4.5 | 42.62% | 47.83% | -5.20 |
| 2024-12-27 | +1.5 | 55.30% | 51.52% | +3.78 |
| 2025-01-16 | -7.5 | 50.85% | 49.57% | +1.28 |

Weighting each slate once, the mean signed difference was -0.70 percentage points and the mean absolute difference was 3.23 points. Leaving out each date in turn gave mean absolute differences of 2.57 to 3.88 points. These are four separate calendar weeks from one previously examined season. The differences measure agreement with the market. Predictive calibration, superiority and profitability require further evidence. No outcomes entered this comparison and no tier, multiplicity test or promotion was assigned. The reconstruction is retrospective.

Next verify special aggregate settlement treatment and identify independent dates for validation. The frozen segment replay still requires the dated original v0.1 registry. For the December 22 prospective window, local Gambling and Downloads and an accessible Drive dated-filename search yielded zero new native Day-0/V15 exports. All 11 pairs are pending.

## Reproduction

Run from the repository root with the original V13 CSV under Downloads and the private archive body cache below. The script checks the training file digest, original bookmaker response digests and bin counts. Verification passed 34 NHL research tests and six Grand Salami tests with unittest discovery in scripts/research (test_nhl*.py) and tests (*salami*.py).

```python
import csv, io, zipfile, hashlib, json
from bisect import bisect_right
from collections import Counter
from pathlib import Path
import numpy as np
downloads=Path.home()/"Downloads"
train=downloads/"NHL_DB_DAY0_MARKET_COMPLETE_AUTH_V13.csv"
assert hashlib.sha256(train.read_bytes()).hexdigest()=="ae2b264667e91ea1fc16e2b35ca9f840ff8624750cd6d84bc5f65ee10ae5df12"
def bucket(p):return bisect_right([.35,.45,.55,.65],p)
counts=np.zeros((5,25))
with train.open(encoding="utf-8-sig",newline="") as f:
    for row in csv.DictReader(f):
        if row["season_end"] not in ("2023","2024") or row["game_type"]!="R" or float(row["ml_eligible"] or 0)!=1: continue
        k=bucket(float(row["market_away_no_vig"]))
        margin=int(float(row["away_goals"])-float(row["home_goals"]))
        counts[k,min(12,max(-12,margin))+12]+=1
assert counts.sum(axis=1).tolist()==[489,754,684,494,200]
pmfs=(counts+100*counts.sum(axis=0)/counts.sum())/(counts.sum(axis=1)[:,None]+100)
def imp(n):return 100/(100+n) if n>0 else -n/(100-n)

gaps=[]
from pathlib import Path
from collections import Counter
from decimal import Decimal
import sys
sys.path.insert(0, "scripts/research")
from recover_nhl_grand_salami_constituents import verified_groups, read_rows
cache = Path.home()/"Documents/ChatGPT/Gambling/outputs/NHL_WAYBACK_COUPON_RECOVERY"
members = read_rows("grand_salami_constituent_total_pairs.csv")
for board in read_rows("grand_salami_archived_slate_scope.csv"):
    events = {str(e["id"]):e for g in verified_groups(cache,board) for e in g["events"]}
    games = [r for r in members if r["response_sha256"] == board["response_sha256"]]
    assert {r["game_id"] for r in games} == set(board["scheduled_game_ids"].split("|"))
    assert len(games) == int(board["scheduled_games"])
    assert int(board["seconds_before_first_league_start"]) > 0
    bins = Counter()
    for row in games:
        event = events[row["game_event_id"]]
        assert event["description"] == row["matchup"] and not event["live"]
        market, = [m for group in event["displayGroups"] if group["description"]=="Game Lines"
                   for m in group["markets"] if m["description"]=="Moneyline" and m["status"]=="O"
                   and m["period"]["main"] and not m["period"]["live"] and m["period"]["description"] in ("Game","Match")]
        implied = {}
        for side in market["outcomes"]:
            price = side["price"]
            assert side["status"]=="O" and side["id"] and price["id"]
            n = Decimal(100 if price["american"]=="EVEN" else price["american"])
            implied[side["type"]] = 100/(100+n) if n>0 else -n/(100-n)
        assert len(market["outcomes"])==2 and set(implied)=={"A","H"}
        p = implied["A"]/sum(implied.values())
        bins[sum(p>=Decimal(t) for t in (".35",".45",".55",".65"))] += 1

    if games[0]['season_phase'] != 'R' or board['slate_date'] < '2024-07-01':
        continue
    spread = [r for r in read_rows('grand_salami_archived_market_sides.csv')
              if r['capture_utc']==board['capture_utc'] and r['book_event_id']==board['book_event_id']
              and r['market']=='Puck Line']
    home, = [r for r in spread if r['side']=='H']
    away, = [r for r in spread if r['side']=='A']
    line=float(home['handicap'])
    assert len(spread)==2 and home['market_id']==away['market_id']
    assert line==-float(away['handicap']) and abs(line)%1==0.5
    def implied_price(r): return imp(100 if r['american']=='EVEN' else int(r['american']))
    book=implied_price(home)/(implied_price(home)+implied_price(away))
    dist=np.array([1.])
    for k,n in sorted(bins.items()):
        for _ in range(n):
            dist=np.convolve(dist,pmfs[k])
    margin=12*len(games)-np.arange(len(dist))
    assert abs(dist.sum()-1)<1e-12
    prob=dist[margin+line>0].sum()
    print(board['slate_date'],line,prob,book,100*(prob-book))
    gaps.append(100*(prob-book))
assert len(gaps)==4
print('Mean signed, absolute and range of leave-one-date-out absolute gaps (pp):',
      np.mean(gaps), np.mean(np.abs(gaps)), [np.mean(np.abs(np.delete(gaps,i))) for i in range(4)])
```
