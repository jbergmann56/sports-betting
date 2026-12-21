# December 21 MomentumNHL pregame probability and goal enrollment

08:00 UTC check, open PR #80 base f5492f8. MomentumNHL's displayed slate advanced to December 21. Freeze its five published game-card probability vectors and expected-goal pairs for prospective evaluation. The page lists morning decisions as pending and displays an update label of December 20, 11:15 AM EST. The observation time establishes availability; model generation time and binary version are unverified. PuckCast's current predictions page still explicitly named December 20. Its five previously frozen December 21 early probabilities remain a different horizon.

## Reproduce with the private NHL_DEC21_CHECK_0800 capture folder

```python
import csv, hashlib, json, re, sys
from datetime import datetime, timezone, timedelta
from pathlib import Path
from bs4 import BeautifulSoup
d=Path(sys.argv[1])
def source(name,digest):
    b=(d/name).read_bytes()
    assert hashlib.sha256(b).hexdigest()==digest
    return b
html=source("momentum.html","a83ad55494df661b43136760846c8cb0bac426f24077f53be4aec91fb703482b")
board=json.loads(source("score.json","17847b889c46218cdf624e6f1b373933658d70074b6c51235c6ca6d61069cf4c"))
s=" ".join(BeautifulSoup(html,"html.parser").stripped_strings)
assert "Today's NHL Predictions Dec 21, 2026" in s
pattern=r"(\d+:\d+ [AP]M) PT [^%]+? Expected goals ([\d.]+) \S+ ([\d.]+) Pregame win probability ([A-Z]{3}) ([\d.]+)% ([A-Z]{3}) ([\d.]+)%"
cards=re.findall(pattern,s)
by_team={(g["awayTeam"]["abbrev"],g["homeTeam"]["abbrev"]):g for g in board["games"]}
assert len(cards)==len(by_team)==5 and {(c[3],c[5]) for c in cards}==set(by_team)
with Path(sys.argv[2]).open("x",newline="") as f:
    w=csv.writer(f,lineterminator="\n")
    w.writerow(["game_id","away","home","start_utc","p_away","p_home","away_expected_goals","home_expected_goals"])
    for clock,x,y,a,pa,h,ph in cards:
        g=by_team[a,h]
        start=datetime.fromisoformat(g["startTimeUTC"])
        assert g["gameDate"]=="2026-12-21" and g["gameState"]=="FUT" and g["gameScheduleState"]=="OK"
        assert start.astimezone(timezone(timedelta(hours=-8))).strftime("%I:%M %p").lstrip("0")==clock
        assert start>datetime.fromisoformat("2026-12-21T08:00:13.875443+00:00")
        assert 0<float(pa)<100 and abs(float(pa)+float(ph)-100)<1e-8 and min(float(x),float(y))>0
        w.writerow([g["id"],a,h,g["startTimeUTC"],f"{float(pa)/100:.3f}",f"{float(ph)/100:.3f}",x,y])
```

The [five-game ledger](../reproduction/nhl-2026-12-04/momentum_dec21_pregame.csv) matches every official game and scheduled start. All five favorites agree with the early PuckCast forecast. The mean absolute difference in home probability is 3.63 percentage points; the largest is Florida, 51.7% versus 60.39%. MomentumNHL goal projections span 5.62 to 6.72, versus the frozen prior-slate mean of 6.44444. These differences describe forecasts only. No outcomes, errors or uncertainty intervals are available at enrollment. After official finals, grade all five home probabilities once against the neutral baseline and goal projections against the previously frozen point benchmarks. Compare game-day publishers on identical games once eligible PuckCast data arrive. A single date offers no week-level interval or multiple-testing selection.

Files and per-response URLs are in private Gambling/outputs/NHL_DEC21_CHECK_0800. PuckCast capture 08:00:08.991463 UTC (a43dc764e731b1c516cc240b064d334cfb54aab101f8e8a22809e15bf0ad38b9); MomentumNHL 08:00:13.312345 UTC; official NHL schedule 08:00:13.875443 UTC. The latter two hashes are pinned in the extractor. All 30 scoped tests passed with python -m unittest discover -s scripts/research -p "test_nhl*.py" -q, and the extractor verified five distinct team pairs, schedule clocks and complete complementary probabilities. The native totals replication still requires independent pregame Day-0 and V15 outputs. No production changes.
