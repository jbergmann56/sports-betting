# Parlay research — closing checkpoint 2026-12-29 06:00 CT
Night beginning December 28. Entry 554510a88d7d37620fa2273a908f43dbd252df3d; PR31 closed unmerged, PR95 open draft, 105 commits/107 changed files. Re-read pinned opening plan and all eight earlier hourly checkpoints. Entry workflow runs 52506169725 (Research path guard) and 52506169686 (Verify repository contracts) completed successfully. These do not certify the research replay. Opening plan unchanged. Direct git ls-remote again exit 128, could not resolve github.com; no complete checkout. No workflow or operational paths modified.

## E1 — new independent raw custody verification
Hypothesis: byte-distinct snapshots need not contribute independent settlement evidence. Baseline 05:00 metadata/audit reconciliation of three Dec26 captures; raw hashes not then recomputed. At close, recovered original bytes and receipt files from the private source store. A metadata search modified after Dec29 11:00 UTC returned zero; direct folder retrieval found original commitment and Week11 archive despite empty keyword/parent search results. No later review receipt found. Verified raw SHA-256 for all three postseason scoreboards (792516 bytes each, prefixes 0ed379b7, f5154847, 51100453) against associated receipts, original lock against pinned c469dcf1ce1498920bdef2797ac95e05f7403af9fc574581e34aa3d50be3c10b, forward.csv (180847 bytes) against lock, and Week11 scoreboard (1087208 bytes) against its receipt 5c210586eea4c2883e9b9c380df9f2743c7670a95e65b0fbbd38368491f8358d. Six payload hashes checked, all matched; four newly independently verified scoreboard payloads, lock/forward rechecked not new. Week11 archive contains 67 events, observed Dec20 04:43:13.776573 UTC, 315.226255 seconds before forecast seal but AFTER declared Dec15 feature cutoff. This is evidence of recorded archive custody, not historical availability at the cutoff or proof of executable prices.
 
Each postseason snapshot contains 47 events, exactly 34 frozen cohort identities plus 13 others; all 102 repeated cohort event/team identity checks passed. 204 distinct quote IDs, six sides per game. In each snapshot, 10 accepted final games with identical scores, two in progress, 21 scheduled, one kickoff conflict (10-minute discrepancy). Three captures represent 30 repeated accepted final records but only ten distinct physical games. 170.161373 seconds from first to last. From first to second, two event records changed: one in-game clock/status detail and one non-cohort ticket availability field. Second to third, parsed JSON is identical despite distinct raw SHA-256. Zero newly eligible grades. Retain existing quarantine; no source or forecast overwritten. This is a raw-custody diagnostic, not a new independent game sample, model fit, or joint calibration. No private URLs or raw rows published.

### Reproduction
Place private source files in an authorized scratch directory as lock.json, forward.csv, scoreboard1.json through scoreboard3.json (ascending observation times), source1.json through source3.json, week11.json and week11_receipt.json. The following Python audit reproduces the core checks (executed locally with assertions enabled; exit 0). It prints aggregate counts only.
```python
import csv, datetime as dt, hashlib, json, sys
from pathlib import Path
from collections import Counter
p=Path(sys.argv[1]); digest=lambda b:hashlib.sha256(b).hexdigest()
lock_bytes=(p/'lock.json').read_bytes(); lock=json.loads(lock_bytes)
assert digest(lock_bytes)=='c469dcf1ce1498920bdef2797ac95e05f7403af9fc574581e34aa3d50be3c10b'
raw=(p/'forward.csv').read_bytes(); assert digest(raw)==lock['hashes']['forward.csv']
with (p/'forward.csv').open(encoding='utf-8-sig',newline='') as f: rows=list(csv.DictReader(f))
roster={r['espn_id']:r for r in rows}
assert len(rows)==lock['sides']==204 and len(roster)==lock['events']==34
assert len({r['quote_id'] for r in rows})==204
assert set(Counter(r['espn_id'] for r in rows).values())=={6}
assert all((r['away_id'],r['home_id'],r['start_utc'])==(roster[r['espn_id']]['away_id'],roster[r['espn_id']]['home_id'],roster[r['espn_id']]['start_utc']) for r in rows)
def time(t): return dt.datetime.fromisoformat(t.replace('Z','+00:00'))
snapshots=[]; digests=[]; final_keys=[]; states=[]; times=[]; event_maps=[]
for i in range(1,4):
    receipt=json.loads((p/f'source{i}.json').read_bytes()); raw=(p/f'scoreboard{i}.json').read_bytes(); h=digest(raw); assert h==receipt['sha256']; digests.append(h); times.append(time(receipt['observed'])); snap=json.loads(raw); snapshots.append(snap)
    e={x['id']:x for x in snap['events']}; assert len(e)==len(snap['events'])==47 and set(roster)<=set(e); event_maps.append(e)
    counts=Counter(); finals={}
    for k,r in roster.items():
        event=e[k]; competitors={x['homeAway']:x for x in event['competitions'][0]['competitors']}; assert competitors['away']['id']==r['away_id'] and competitors['home']['id']==r['home_id']
        if time(event['date'])!=time(r['start_utc']): counts['kickoff_conflict']+=1; continue
        status=event['status']['type']; counts[status['state']]+=1
        if status['state']=='post':
            assert status['completed']
            finals[k]=(competitors['away']['score'],competitors['home']['score'])
    assert counts=={'post':10,'in':2,'pre':21,'kickoff_conflict':1}
    final_keys.append(finals); states.append(dict(counts))
assert len(set(digests))==3 and all(a<b for a,b in zip(times,times[1:]))
assert final_keys[0]==final_keys[1]==final_keys[2]
changes=[sum(a[k]!=b[k] for k in a) for a,b in zip(event_maps,event_maps[1:])]
week=(p/'week11.json').read_bytes(); receipt=json.loads((p/'week11_receipt.json').read_bytes()); assert digest(week)==receipt['sha256']; week_events=json.loads(week)['events']
assert time(receipt['observed'])<time(lock['sealed'])
print(json.dumps({'scope':'retrospective_custody_only','lock_sha256_match':True,'forward_sha256_match':True,'scoreboard_sha256_matches':3,'week11_sha256_match':True,'week11_events':len(week_events),'week11_receipt_before_seal_seconds':(time(lock['sealed'])-time(receipt['observed'])).total_seconds(),'scoreboard_events_each':47,'cohort_games_each':34,'cohort_identity_checks':102,'state_counts':states,'distinct_accepted_finals':len(final_keys[0]),'repeated_final_records':sum(map(len,final_keys)),'changed_event_records_adjacent':changes,'parsed_snapshots_2_3_equal':snapshots[1]==snapshots[2],'elapsed_seconds':(times[-1]-times[0]).total_seconds(),'hashes':digests,'new_eligible_grades':0},indent=2))
```

## E2/E3/E4 — evidence and decision
Fresh public check: Dec29 dated primary booster and static specials still show the same four soccer promotions, generic booster endpoint still Dec28, main sports page singles only. Exclude promotions, inferred prices, stale sources; zero genuine standard combined offers admitted. Sources https://www.bovada.lv/sports/specials/parlay-booster/tuesday-december-29th-202612292300 and https://static.bovada.lv/sports/specials . No new eligible joint calibration or matched-exposure economic estimates or actual cash P&L. Phase6 Joint Analog vs Phase7 Joint Tilt frozen; declared cutoff Dec15 16:18 CT; quotes Dec19 21:41 CT; seal 22:48 CT; independent historical feature availability and executable price remain unverified. The original Dec26 fit audit reports 3834 historical market rows over 1278 games; all metrics reconstructed within 1e-12 conditional on original features, not independent historical availability. Existing 10-game strict Brier deltas +.00090,+.00470,+.00635 (half multiclass convention), paired 4000 resamples all intervals span zero. Two provisional Dec28 games at 23:00 had full-multiclass deltas -.00392648,-.00191387,-.01663992; do not pool with the strict cohort or count opposing sides as independent. No new empirical score computation at close.

## Overnight summary
Opening plan recorded before analysis. All hourly reports 22,23,00,01,02,03,04,05 present at entry; no missing checkpoint identified, but complete replay failed to run. E5.1/E5.2: 10 classifier tests and 9 identity adapter contracts passed, 19 distinct new permanent cases (inventory 268->287, +7.09%). Four additional midnight diagnostics not counted. Actual partial integration 01:00: original wrapper 33/260 vs new 41/260, +8 cases/+3.08pp; 219 blocked, zero observed assertion failures; not fully certified. Separate legacy replay 27/158 at 02:00 and existing 28/28 fixture cases at 03:00 not added to top-level total or prior-night cumulative inventory. 04:00 30/30 declared sources independently hashed and manifest committed. 05:00 actual CI audit found 2181 not-skipped of 2474 ordinary tests, 293 skipped; no new consolidated credit. Latest entry workflows both green. E1: 23:00 two provisional games, 12 sides, one date block, no strict admissions; 05:00 historical metadata reconciliation, 06:00 actual byte and identity audit. Cohort opening 10 strict/1 supplemental/5 provisional/18 pending -> 10/1/7/16, strict sides 60, supplemental 6, provisional 30->42. 95 candidate games, 204 single quote sides unchanged. E2: no new independently frozen cohort or genuine combined offer. E3/E4: 0 qualified parlay observations, no matched economic test. E5.3: full certification pending. Milestones 7/16 unchanged: complete V1,V2,V3,V4.1,V4.2a,V4.2c,V4.2d; partial V4.2b,V4.3,V4.5,V4.6,V4.7,V4.8; blocked V4.4,V4.9; pending V4.10. Next: one authorized checkout run using existing 30-file manifest, 260/260 plus separate 27/27 self-tests, complete outputs, zero blocked/failed/error and identity mismatches. Continue independent evidence recovery when blocked; no repeat isolated replays, no workflow changes. Missing original later outcomes, independent historical feature revision receipts and genuine standard combined quote evidence. No production code, champions, probabilities, sizing, wagers, promotion or personal data changes. Closing report CI not yet known.
