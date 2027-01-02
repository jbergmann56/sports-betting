# Parlay research — 2026-12-27 23:00 CT checkpoint
Night beginning Dec 27; unchanged opening plan 236761adfec71a5216bdaa4d6e786e06d4e894f9. PR95 draft open, entry 3b1b7574611e617806c65364ac02cf717f7cb100 (83 commits, 85 paths, all under docs/research or scripts/research); PR31 closed. Both entry CI workflows passed. Read opening checkpoint and prior 03:00 deduplication report. Direct git ls-remote failed DNS; full 248-case replay not run.

## E1/E2 source refresh
Direct listing of Phase7 research and sources folders: latest research folder modified Dec26 20:46:27 UTC; latest strict review contains review.json, grades.csv and games.csv, modified Dec26 20:41:49 UTC, before completion of all five publicly corroborated games. Drive search for phase7/scoreboard/availability/review names modified after Dec26 20:46:28 UTC returned zero. No later original final-score receipt located; absence not proven. Preserve 60 strict, six supplemental-only, 30 provisional selections; 18 games pending in 34-game cohort. Historical feature availability remains unverified. No new scores or forecasts.
Current public Bovada Dec27 booster listings (including Dec28 specials) at https://static.bovada.lv/sports/specials/parlay-booster and https://www.bovada.lv/sports/specials/parlay-booster: promotional and historical reference prices excluded, no authenticated standard offer. Two variants disagree on one promotional price, additional evidence against treating them as immutable receipts. Current primary rules https://www.bovada.lv/help/sports-faq/parlay-betting document 2–16 legs, push/no-action reduction and all-removed refund; older hub article says 12 maximum. Prefer primary current rules for reference, no production changes. No combined offers admitted.

## E5: full overlap matrix assertion on original data
Hypothesis: duplicate physical games inflate sample counts; exact original frozen V2/shadow V3 Week12 and P7 retrospective/forward/season members reproduce the previous matrix. Retrieved all three Week12 Library files version 1 (manifest + CSVs), and original Drive lock + four P7 CSV members. Verified six CSV SHA256 hashes against the respective manifests and P7 lock against provider checksum. No private rows published.
Week12 V2/shadow V3 61 games, 122 model rows, Nov19–21; quote Nov17 13:44:23 UTC, freeze Nov19 14:49:08 UTC. P7 raw Phase6/cal Phase7, 204 forward selections across 34 games Dec21–Jan2; quote Dec20 03:41:49 UTC, seal Dec20 04:48:29 UTC, declared cutoff Dec15 22:18:26 UTC; historical feature availability/price executability unproven. November 322 rows/54 games; bowls 48/8; season 3834/1278 across 2024–26, including 387 in 2026. Exact numeric ESPN physical game identifiers; no outcome-driven exclusions; no fuzzy joins or cross-model pooling.

| Cohort | Week12 | Nov | Bowls | Forward | Season2026 |
|---|---:|---:|---:|---:|---:|
| Week12 | 61 | 0 | 0 | 0 | 61 |
| Nov | 0 | 54 | 0 | 0 | 54 |
| Bowls | 0 | 0 | 8 | 0 | 0 |
| Forward | 0 | 0 | 0 | 34 | 0 |
| Season2026 | 61 | 54 | 0 | 0 | 387 |

All ten pairwise intersections asserted and passed; five union/count assertions passed: 429 distinct 2026 vs 544 summed appearances (115 duplicates; 26.81% overstatement vs union), 157 board union, 95 forward candidate union, 1278 historical unique games, 1320 all-season-plus-board union. Seven additional grouped provenance/identity checks passed (lock digest, two Week12 file digests, paired Week12 records, four P7 member digests, expected cohort sizes, numeric IDs). 22 total assertion executions, 15 intersection/union/count checks; some repeat previous checks, not new permanent suite count. This closes the explicit original-data overlap assertion gap identified last night; calendar assertion gap was addressed at 22:00. No independent outcomes added, no calibration or economic test executed, no inference of independence from disjoint IDs.

## Reproduce (authorized original files only)
Python standard library; paths provided locally, no private input bundled. Expected counts are pinned cohort-specific regression fixtures, not assumptions for future cohorts.
```python
import csv,json,hashlib,itertools,sys
from pathlib import Path
p,w=map(Path,sys.argv[1:3])
def rows(path):
    with path.open(encoding='utf-8-sig',newline='') as f:
        return list(csv.DictReader(f))
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
l=json.loads((p/'lock.json').read_text())
m=json.loads((w/'NCAAFB_WEEK12_COHERENT_SHADOW_V3_FREEZE_MANIFEST.json').read_text())
assert sha(p/'lock.json')=='c469dcf1ce1498920bdef2797ac95e05f7403af9fc574581e34aa3d50be3c10b'
assert sha(w/m['source_frozen_v2'])==m['source_frozen_v2_sha256']
assert sha(w/m['output_file'])==m['output_sha256']
a,b=rows(w/m['source_frozen_v2']),rows(w/m['output_file'])
assert len(a)==len(b)==61 and {(r['EventID'],r['GameID']) for r in a}=={(r['event_id'],r['game_id']) for r in b}
fs={n:rows(p/n) for n in ['november.csv','bowls.csv','forward.csv','season_tests.csv']}
assert all(sha(p/n)==l['hashes'][n] for n in fs)
coh={'week12':{r['GameID'] for r in a},**{n.split('.')[0]:{r['espn_id'] for r in fs[n]} for n in ('november.csv','bowls.csv','forward.csv')},'season2026':{r['event'] for r in fs['season_tests.csv'] if r['year']=='2026'}}
assert [len(v) for v in coh.values()]==[61,54,8,34,387]
assert all(k.isdigit() for v in coh.values() for k in v)
expected={('week12','season2026'):61,('november','season2026'):54}
for x,y in itertools.combinations(coh,2):
    n=len(coh[x]&coh[y])
    assert n==expected.get((x,y),0),(x,y,n)
    print('PASS intersection',x,y,n)
assert len(set.union(*coh.values()))==429
assert len(set.union(*(coh[k] for k in ('week12','november','bowls','forward'))))==157
assert len(coh['week12']|coh['forward'])==95
allseason={r['event'] for r in fs['season_tests.csv']}
assert len(allseason)==1278
assert len(allseason|set.union(*coh.values()))==1320
```

## Checkpoint
E1/E2 partial; E5 advanced, both targeted private replay gaps closed, permanent integration pending; E3 empirical pending; E4 blocked. 7/16 unchanged: V1–3,V4.1,V4.2a,c,d complete; V4.2b,V4.3,V4.5–8 partial; V4.4,V4.9 blocked; V4.10 pending. 95 frozen candidate games; 204 verified singles quotes; zero genuine combined offers, zero fully qualified parlay observations, zero actual cash P&L added. Tonight 12 + 22 = 34 grouped assertion executions (not distinct regression additions). Next: retrieve pinned research runners via connector and dependencies, attempt exact-commit replay without git checkout if feasible; separate blocked original availability and later outcome receipts. No production, model, sizing, wagering, account data or authorization changes.
