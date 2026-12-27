# Parlay research — 2026-12-27 03:00 CT
Night beginning 2026-12-26; unchanged E1/E2 opening plan 0c7690de9f67c59561e34995a943a52b9f7f0e84. Entry PR #95 open draft, head 33f3000b6088b8bca9020d7b0552ae5826005c1e, 77 commits/79 paths. PR #31 closed. Both entry workflows completed successfully. Read entry checkpoint, December 22 Week12 recovery report, December 21 closing and individual Nov25/26 NCAABB and NBA pairing reports.

## E1/E2 cross-inventory deduplication
Hypothesis: apparently separate historical evaluation and frozen board cohorts share underlying outcomes; use canonical physical game identity before counting independent games. Recovered Week12 V2 and shadow V3 original CSVs and freeze manifest from private Library version 1; P7 lock, forward, November, bowls and season_tests original files from private Drive. Exact member hashes verified against the two manifests (six CSVs, grouped in two assertions). No private row, account data, or storage locator published. Baseline Week12 122 model rows/61 games (one paired spread record per model per game), Phase 7 204 side records/34 games (two model distributions per side), historical November 322/54, bowls 48/8, season evaluations 3834/1278 including 1161/387 2026 regular season. Phase 6/7 continuity already verified at 02:00. Week12 shadow V3 freeze Nov19 14:49:08 UTC, archived quotes Nov17 13:44:23 UTC, stale; P7 seal Dec20 04:48:29 UTC, archived quotes Dec20 03:41:49 UTC, feature cutoff declared Dec15 22:18:26 UTC. Do not count archived prices as executable. Historical season file has game identifier and year, not independently authenticated kickoff or feature availability. Match Week12 GameID to P7 ESPN IDs and season event IDs; numeric, nonblank, exact string keys. No fuzzy identity joins. Scope 2026 NCAAFB only for cross-inventory overlap; earlier 941 rows consist of NCAABB (246+252) and NBA (443), per prior audited reports, so separate by sport namespace, not a fresh row-level replay of those files. No new combined offers.

| Cohort | Distinct games | CT date blocks | 2026 season overlap |
|---|---:|---:|---:|
| Week12 Nov19–21 | 61 | 3 | 61 |
| November board Nov11–14 | 54 | 4 | 54 |
| December retrospective bowls Dec15–19 | 8 | 4 | 0 |
| P7 forward Dec21–Jan2 | 34 | 11 | 0 |
| 2026 season evaluations | 387 | unavailable in season file | 387 |

All six pairwise intersections among four board cohorts zero by exact game ID. Their union is 157 distinct games. Sum of five 2026 cohort game counts 544; union 429; 115 repeated outcome identities (21.14% of summed count). Week12 and November board are entirely nested in 2026 season evaluation games (61+54). Across all 2024–26 season evaluations plus four boards, 1278+42=1320 distinct game IDs under stated identity mapping; no claim of independent trials. Week12 and P7 forward union 95 distinct games/14 scheduled CT dates, but two different models/protocols, not a pooled prospective validation cohort; one P7 game excluded in prior grading and none of the 95 fully qualified for parlay certification. No results or probabilities used to select rows. Retrospective season overlap does not itself demonstrate training leakage, but prohibits treating those evaluations as independent replications. Preserve model-specific results and cluster repeated observations at physical game/date level. No empirical dependence estimate, economic comparison, or actual cash P&L calculated.

9/9 audit assertions passed (includes repeated integrity checks, not nine new regression tests). No unified 248-check rerun. Public Bovada booster and specials checked Dec27; displayed historical comparison odds and example payouts do not qualify as contemporaneous standard offers. Settlement reference https://www.bovada.lv/help/sports-faq/parlay-betting (push/no action removes legs; all removed refunded). No genuine standard offer admitted.

## Executed reproducible audit
Run with private local source directory containing P7 lock.json, forward.csv, november.csv, bowls.csv, season_tests.csv, and files/ containing Week12 manifest and its two forecast CSVs. Python standard library; aggregate output only.
```python
import csv, json, hashlib, collections, itertools, sys
from pathlib import Path
from datetime import datetime
from zoneinfo import ZoneInfo
p=Path(sys.argv[1]); w=p/'files'; ct=ZoneInfo('America/Chicago')
def rows(path):
    with path.open(encoding='utf-8-sig',newline='') as f: return list(csv.DictReader(f))
def sha(path): return hashlib.sha256(path.read_bytes()).hexdigest()
def check(name,cond):
    assert cond,name
    print('PASS',name)
def day(s):return datetime.fromisoformat(s.replace('Z','+00:00')).astimezone(ct).date().isoformat()
lock=json.loads((p/'lock.json').read_text()); m=json.loads((w/'NCAAFB_WEEK12_COHERENT_SHADOW_V3_FREEZE_MANIFEST.json').read_text()); a=rows(w/m['source_frozen_v2']); b=rows(w/m['output_file']); fs={n:rows(p/n) for n in ('november.csv','bowls.csv','forward.csv','season_tests.csv')}
check('week12 source and shadow pinned hashes',sha(w/m['source_frozen_v2'])==m['source_frozen_v2_sha256'] and sha(w/m['output_file'])==m['output_sha256'])
check('four phase7 member hashes',all(sha(p/n)==lock['hashes'][n] for n in fs))
check('week12 paired event and game keys',len(a)==len(b)==61 and len({r['GameID'] for r in a})==len({r['game_id'] for r in b})==61 and {(r['EventID'],r['GameID']) for r in a}=={(r['event_id'],r['game_id']) for r in b})
check('week12 paired kickoff agreement', {(r['GameID'],r['KickoffCT']) for r in a}=={(r['game_id'],r['kickoff_ct']) for r in b})
coh={'week12':{r['GameID'] for r in a},**{n.split('.')[0]:{r['espn_id'] for r in fs[n]} for n in ('november.csv','bowls.csv','forward.csv')},'season2026':{r['event'] for r in fs['season_tests.csv'] if r['year']=='2026'}}
check('nonblank numeric event identifiers',all(all(k.isdigit() for k in s) for s in coh.values()))
check('expected distinct event sizes',[len(x) for x in coh.values()]==[61,54,8,34,387])
check('week12 spread-only roster versus p7 forward disjoint',not coh['week12']&coh['forward'])
check('p7 board quote IDs unique',all(len({r['quote_id'] for r in fs[n]})==len(fs[n]) for n in ('november.csv','bowls.csv','forward.csv')))
check('season game market keys unique',len({(r['year'],r['event'],r['market']) for r in fs['season_tests.csv']})==len(fs['season_tests.csv'])==3834)
print('pairs',[(x,y,len(coh[x]&coh[y])) for x,y in itertools.combinations(coh,2)])
print('all union',len(set.union(*coh.values())),'nonseason union',len(set.union(*(coh[k] for k in ('week12','november','bowls','forward')))))
for k in ('week12','november','bowls','forward'):
    if k=='week12': dates=collections.Counter(day(r['KickoffCT']) for r in a)
    else:
        d={r['espn_id']:day(r['start_utc']) for r in fs[k+'.csv']}; dates=collections.Counter(d.values())
    print(k,'date blocks',len(dates),'first/last',min(dates),max(dates),'overlap season',len(coh[k]&coh['season2026']))
print('season all unique',len({(r['year'],r['event']) for r in fs['season_tests.csv']}))
print('qualified observations added',0)
```

## Checkpoint
E1/E2 advanced exact physical event reconciliation; E3 empirical pending; E4 blocked; E5 partial. 63 successful audit-check group executions tonight including repeated integrity checks, not distinct regression additions. Formal 7/16 unchanged: V1,V2,V3,V4.1,V4.2a,c,d complete; V4.2b,V4.3,V4.5–8 partial; V4.4,V4.9 blocked; V4.10 pending. Historical 941/939/498, separate 122/61, sealed 204/34, historical 3834/1278, retrospective 370/62, external NBA 8, raw singles 204 and previously regraded 60 retained with new overlap restriction; do not add to an independent sample. Zero fully qualified new parlay observations, genuine combined offers, actual cash P&L. Next: recover pinned historical feature-input manifest/availability receipts; if unavailable update forward outcome archive without modifying frozen predictions, preserve excluded game exception. Full latest-checkout regression not attempted this slot, previous DNS limitation unverified anew. No production, model, sizing, wager, authorization or private data changes.
