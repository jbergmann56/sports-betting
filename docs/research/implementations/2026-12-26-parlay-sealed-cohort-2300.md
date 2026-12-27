# Parlay research — 2026-12-26 23:00 CT
Night 2026-12-26–27. Entry 36ff73d121b64e3b21867aba901e89e200e116a3, PR #95 open draft (73 commits/75 paths), #31 closed unmerged. Entry CI 2/2 passed (research path guard and repository contracts). Continue opening plan 0c7690de9f67c59561e34995a943a52b9f7f0e84.
## E1/E2: material evidence recovery
Hypothesis: actual pregame sealed forecast files can be recovered from dated adjacent research, not display exports. Drive parent-filter search for the Phase 7 commitment folder returned zero children, but direct folder retrieval exposed nine original files: lock.json and eight named hashed members. Read-only. Recovered exact lock and forward.csv bytes into isolated local environment. Both local SHA-256 checks match independent provider metadata; lock hash also agrees with the Dec26 00:54 gap audit report, and forward.csv hash agrees with lock. Lock 1494 bytes, forward 180847 bytes. Provider creation/modification times Dec20 04:48:29.125 UTC (lock) and 04:48:28.908/913 UTC (forward). No storage locators or raw private rows published. Earlier folder search blanks are not reliable evidence of absence.
Source: adjacent NCAAFB research decision at dd6a9b423d7f824dbeef861bf25457bd3dd7574e, docs/research/decisions/2026-12-19-ncaafb-phase7.md; report describes prospective lock, explicitly retrospective feature reconstruction and archived prices, not contemporaneous executable offers. Retrieved three private Dec26 reports (gap, result-source and fit audit); report-level 10 graded games, 23 pending, one identity/time exception excluded, not independently rerun. Fit audit reports prospective Brier changes +0.00090/+0.00470/+0.00635 (ML/spread/total); not new parlay evidence.
Exact forward audit: 204 rows, 34 unique event and ESPN IDs, six rows per game, 68 each ML/spread/total; 204 unique quote IDs. Both frozen variants NCAAFB_JOINT_ANALOG_P6_20261219_V1 and NCAAFB_P7_JOINT_TILT_20261219_V1 on same rows; 408 probability triples but only 34 games, one common slate lock. All 408 W/P/L triples sum to one within 2.23e-16. All 204 rows chronology passes declared feature cutoff Dec15 22:18:26 UTC, quote Dec20 03:41:49 UTC, receipt 03:43:08.110644, base score 04:25:56.663356, challenger 04:48:28.347240, seal 04:48:29.002828, scheduled starts Dec21 16:00 UTC to Jan3 00:30 UTC. Minimum seal lead 35.19194 hours. All rows non-production, zero adjusted Kelly both variants. 8/8 local assertions below passed. No independent original feature receipt or raw sportsbook quote verification, actual starts not independently verified, no combined offers. Candidate pregame commitment is substantially corroborated; do not count as fully qualified under existing stricter feature/source criteria; overlap with earlier 122 rows/61 games not resolved, no additive cohort counts. Do not use archived singles as executable prices. No grading, fitting or promotion.
## External NBA candidate
Provider metadata exposes SHA-256 and one visible revision (516196 bytes, Dec26 13:04:39.163 UTC); exact original source bytes not independently hashed. Extracted eight distinct data-props-card game identifiers from text (16 kickoff tags previously counted); all eight scheduled times agree with NBA.com schedule https://www.nba.com/schedule/2026. Seven distinct times. Lead 4.92245–14.42245 hours remains. Publisher date page https://theforecastcard.com/nba/2026-12-26 identifies eight games, model V8; publisher methodology https://theforecastcard.com/about describes multiple runs per day. Scheduled times not actual tip-offs; external model not internal champion, no source-side signed freeze. No admission.
## Public market screen
Fresh Dec26 https://www.bovada.lv/sports/specials/parlay-booster, https://static.bovada.lv/sports/specials/parlay-booster, https://www.bovada.lv/sports/specials/2026-specials, https://www.bovada.lv/sports/football/nfl-weekly-specials/futures: promotional or special offers, no qualifying standard receipt. https://www.bovada.lv/help/sports-faq/parlay-betting settlement reference only. Zero admitted combined offers.
## Reproduce (private files required; do not commit them)
```python
import csv, json, hashlib, collections
from datetime import datetime
from pathlib import Path
p=Path('.') 
l=json.loads((p/'lock.json').read_text())
rows=list(csv.DictReader((p/'forward.csv').open(encoding='utf-8-sig')))
d=lambda x:datetime.fromisoformat(x.replace('Z','+00:00'))
seal=d(l['sealed'])
checks={
'lock_digest':hashlib.sha256((p/'lock.json').read_bytes()).hexdigest()=='c469dcf1ce1498920bdef2797ac95e05f7403af9fc574581e34aa3d50be3c10b',
'forward_digest':hashlib.sha256((p/'forward.csv').read_bytes()).hexdigest()==l['hashes']['forward.csv'],
'row_event_counts':len(rows)==l['sides']==204 and len(set(r['event_id'] for r in rows))==l['events']==34 and len(set(r['espn_id'] for r in rows))==34,
'complete_market_grid':all(v==2 for v in collections.Counter((r['event_id'],r['market']) for r in rows).values()) and len(set((r['event_id'],r['market']) for r in rows))==102 and set(r['market'] for r in rows)=={'Moneyline','Spread','Total'},
'unique_quotes':len(set(r['quote_id'] for r in rows))==204,
'chronology':all(d(r['feature_cutoff'])<=d(r['quote_as_of_utc'])<=d(r['received_utc'])<=d(r['score_utc'])<=d(r['candidate_score_utc'])<=seal<d(r['start_utc']) for r in rows),
'probability_simplex':all(all(0<=float(r[f'{v}_p_{k}'])<=1 for k in ('win','loss','push')) and abs(sum(float(r[f'{v}_p_{k}']) for k in ('win','loss','push'))-1)<1e-12 for r in rows for v in ('raw','cal')),
'no_production_or_sizing':all(r['production']=='NO' and float(r['raw_adjusted_kelly'])==float(r['cal_adjusted_kelly'])==0 for r in rows)}
for name,ok in checks.items():
    print(name,ok)
    assert ok,name
print('checks',sum(checks.values()),len(checks))
```
## Status/next
7/16 formal 43.75%; complete V1,V2,V3,V4.1,V4.2a,V4.2c,V4.2d; partial V4.2b,V4.3,V4.5,V4.6,V4.7,V4.8; blocked V4.4,V4.9; pending V4.10. E1/E2 advanced with newly recovered exact bytes, no fully admitted observations; E3/E4 empirical blocked; E5 partial, git ls-remote failed DNS exit128 again. Prior night 81 checks/69 replays not recounted; 8 current source checks, not integrated into 248 regression inventory. Historical 941/939/498 and separate 122/61 unchanged pending dedup; zero authentic combined offers, zero actual cash observations. Next: audit remaining six or seven relevant lock members via direct folder fetch (seven outstanding), locate underlying quote receipt and feature revision files with direct folder retrieval rather than search, reconcile identities against prior cohorts, preserve postponed-event exception. No production/scoring/champion/promotion/sizing/wager changes.
