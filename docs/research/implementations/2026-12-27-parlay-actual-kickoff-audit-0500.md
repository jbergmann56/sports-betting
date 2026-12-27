# Parlay research — 2026-12-27 05:00 CT
Night beginning 2026-12-26. Opening plan 0c7690de9f67c59561e34995a943a52b9f7f0e84 unchanged. Entry PR #95 draft open at f4e223344ab3b496d09ad7fc113862206950cdd0 (79 commits, 81 paths, all under research docs/scripts); #31 closed unmerged. Both entry workflows successful. Read previous 04:00 checkpoint. Direct git ls-remote failed DNS again; no full 248-check replay.

## E1/E2 — later raw outcome capture search and actual-kickoff audit
Hypothesis: distinguish scheduled start from actual kickoff and verify no post-start forecast in the 5 provisional games, and correct calendar-block grouping without changing frozen records. Directly inspected Phase 7 parent and sources folders; latest review remains 2026-12-26 06:54 UTC, source capture 06:31 UTC. Drive search of post-midnight UTC modified review/ESPN/phase7 items returned none; Library search for later Phase 7 scoreboard receipt returned no matching capture (10 unrelated/older items). No new raw ESPN response or independent source receipt. This is a bounded search, not proof of nonexistence.

Downloaded original lock and forward CSV (180847 bytes); CSV SHA256 matches lock. All 30 rows from five distinct games match the public scheduled starts, with all actual kickoffs after seal (2026-12-20 04:48:29 UTC); quote 2026-12-20 03:41:49 UTC, declared feature cutoff 2026-12-15 22:18:26 UTC. P6 Joint Analog vs P7 Joint Tilt, research-only. Public official media guide newly corroborates actual starts, all later than scheduled. Public final scores unchanged from 04:00 report.

| Game | Scheduled UTC | Actual UTC | Delay min | Seal-to-actual hours |
|---|---|---|---:|---:|
| Virginia–Northwestern | Dec26 17:00 | Dec26 17:06 | 6 | 156.29194 |
| JMU–Pittsburgh | Dec26 19:00 | Dec26 19:03 | 3 | 158.24194 |
| Illinois–UNC | Dec26 20:30 | Dec26 20:36 | 6 | 159.79194 |
| Marshall–Central Michigan | Dec26 22:30 | Dec26 22:40 | 10 | 161.85861 |
| Minnesota–UCF | Dec27 00:30 | Dec27 00:37 | 7 | 163.80861 |

Mean delay 6.4 min, median 6, range 3–10. All five same CT calendar day, but UTC grouping splits 4+1. In entire frozen 34-game cohort, 9 games have scheduled UTC date different from CT date; 14 UTC blocks vs 11 CT blocks. UTC grouping overstates block count by 27.27% relative to designated CT grouping. Treating the five new games as two separate day blocks would be incorrect. Do not change original scheduled timestamps or existing exclusion; actual kickoff later than schedule is corroboration, not an ESPN revision adjudication. No new certified outcomes; 60 archive-verified settlements + 30 provisional cross-checks unchanged, 15 provisional games total. No new proper-score point estimates; previous pooled Brier differences ML -0.000166, spread +0.002435, total +0.003085 remain provisional. No model fitting, no causal or dependence inference from these calendar counts.

Public sources:
- https://media.bowlseason.com/2026-27/ (Pinstripe and Fenway actual times)
- https://media.bowlseason.com/bowls/dukes-mayo-bowl/?tab=results
- https://media.bowlseason.com/bowls/68-ventures-bowl/?tab=results
- https://media.bowlseason.com/bowls/cactus-bowl/?tab=results
- https://bowlseason.com/sports/bowl/schedule/
- https://www.cbssports.com/college-football/news/college-football-bowl-games-2026-scores-schedule-live-updates/live/

Public Bovada December 27 specials and ordinary football listings checked; no verifiable standard combined quote receipt found. Exclude specials and singles; no observed price imputation. Zero qualifying offers or actual cash P&L. No production changes.

## Reproducible audit
Executed 10/10 assertions using original private files, public schedule-only fixture and Python stdlib; some checks repeat prior integrity tests. Use Python 3.9+ and IANA timezone data. No private source data published.

```python
import csv,json,hashlib,datetime as d,statistics as s
from pathlib import Path
from zoneinfo import ZoneInfo
import sys
p=Path(sys.argv[1]); l=json.loads((p/'lock.json').read_bytes())
assert hashlib.sha256((p/'forward.csv').read_bytes()).hexdigest()==l['hashes']['forward.csv']
r=list(csv.DictReader((p/'forward.csv').open(encoding='utf-8-sig',newline='')))
t=d.datetime.fromisoformat; ct=ZoneInfo('America/Chicago'); seal=t(l['sealed'])
f={
'Virginia @ Northwestern':('2026-12-26T17:00:00+00:00','2026-12-26T17:06:00+00:00'),
'James Madison @ Pittsburgh':('2026-12-26T19:00:00+00:00','2026-12-26T19:03:00+00:00'),
'Illinois @ North Carolina':('2026-12-26T20:30:00+00:00','2026-12-26T20:36:00+00:00'),
'Marshall @ Central Michigan':('2026-12-26T22:30:00+00:00','2026-12-26T22:40:00+00:00'),
'Minnesota @ Central Florida':('2026-12-27T00:30:00+00:00','2026-12-27T00:37:00+00:00')}
rr=[x for x in r if x['matchup'] in f]
assert len(rr)==30
assert len({x['espn_id'] for x in rr})==5
assert len({x['quote_id'] for x in rr})==30
assert all(t(x['start_utc'])==t(f[x['matchup']][0]) for x in rr)
assert all(seal<t(f[x['matchup']][1]) for x in rr)
assert all(t(x['quote_as_of_utc'])<seal for x in rr)
assert all(t(f[x['matchup']][1]).astimezone(ct).date()==d.date(2026,12,26) for x in rr)
assert all(len([x for x in rr if x['matchup']==m and x['market']==market])==2 for m in f for market in ['Moneyline','Spread','Total'])
assert all(x['production']=='NO' for x in rr)
delays=[(t(a)-t(b)).total_seconds()/60 for b,a in f.values()]
leads=[(t(a)-seal).total_seconds()/3600 for b,a in f.values()]
print('delay min/mean/median/max',min(delays),s.mean(delays),s.median(delays),max(delays))
print('seal lead min/max',min(leads),max(leads))
print('five UTC/CT blocks',len({t(a).date() for _,a in f.values()}),len({t(a).astimezone(ct).date() for _,a in f.values()}))
print('all UTC/CT blocks',len({t(x['start_utc']).date() for x in r}),len({t(x['start_utc']).astimezone(ct).date() for x in r}))
print('shifted games',len({x['espn_id'] for x in r if t(x['start_utc']).date()!=t(x['start_utc']).astimezone(ct).date()}))
```

## Checkpoint and remaining plan
E1 partial: historical availability not established, R13 13/30 verified. E2 partial: 95 distinct frozen NCAAFB candidates (204 sealed Phase7 selections; 204 source-confirmed singles; 60 archived grades + 30 provisional), original 941/939/498 and historical/retrospective counts unchanged. E3 empirical pending; E4 blocked; E5 partial. Formal 7/16 unchanged: V1,V2,V3,V4.1,V4.2a,c,d complete; V4.2b,V4.3,V4.5–8 partial; V4.4,V4.9 blocked; V4.10 pending. 84 successful audit-group executions tonight (74 prior +10), not distinct regression additions. Next: at close reconcile verified nightly evidence and regression inventory; carry forward raw later outcome receipt, pinned historical feature availability and genuine contemporaneous combined offers. Keep CT grouping explicit in empirical validation; no promotion, automatic wagers, changes to sport champions, or account data publication.
