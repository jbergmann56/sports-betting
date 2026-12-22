# Parlay research — 2026-12-22 05:00 CT
Night beginning December 21; E1/E2/E3, original plan e5cfd4bbc81416621e61a530e71615870d6c6786 unchanged. Incoming PR #95 open draft/unmerged HEAD d87015da72eb5939d177cf8c47a256125701a38e, 57 commits/59 paths. PR #31 closed unmerged. Both incoming CI workflows (Research path guard; Verify repository contracts) completed successfully.

## Original artifact recovery and authentication
Exact-title Library searches recovered the following private originals, version 1, not just a post-event report. Raw bytes materialized and hashed locally; no underlying files or user records published.
- NCAAFB_WEEK12_FROZEN_FORWARD_FUTURE61_V2.csv (46,953 bytes; Library created 2026-11-19T01:22:00Z).
- NCAAFB_WEEK12_COHERENT_SHADOW_V3_PREGAME.csv (33,391 bytes; created 2026-11-19T14:51:58Z).
- NCAAFB_WEEK12_COHERENT_SHADOW_V3_FREEZE_MANIFEST.json (1,227 bytes; created 2026-11-19T14:52:05Z).
- NCAAFB_SLOPE_SIGNAL_FORWARD_VALIDATION_ROWS.csv and NCAAFB_SLOPE_SIGNAL_FORWARD_AUDIT_V0.json (created Nov 18 18:39:15/16Z).
- NCAAFB_WEEK12_SETTLEMENT_TEMPLATE_V3.csv; NCAAFB_WEEK12_SETTLEMENT_EVALUATOR_V3.py; NCAAFB_COHERENT_SLOPE_REFIT_RESEARCH_V3.md; NCAAFB_WEEK12_FROZEN_FORWARD_V2.json. Existing post-event NCAAFB_WEEK13_FORWARD_CERTIFICATION_AND_BETSHEET_20261124.xlsx used only for the Week12 Settled Frozen aggregate diagnostic.
All four manifest-linked hashes match exactly (V2 source, V3 output, historical features, historical params). 61/61 unique event and physical game IDs; V2/V3 all exact spread/price/receipt and kickoff identities match; template 61/61 empty pending outcomes; all V3 three-way probabilities normalized within 1e-7. Recorded original quote 2026-11-17 13:44:23.846721Z, score write 13:48:06.485673Z, research feature cutoff recorded as completed Week 11 Nov 15; SP+ observation Nov 18 03:21:35Z after quote. V3 freeze 2026-11-19 14:49:08.979391Z, 9.680839 h before first listed kickoff Nov 19 18:30 CT; last Nov 21 21:30 CT. V3 used old quotes 49.079204 h old at freeze, explicitly stale/not authorized. V3 is NCAAFB-KEYAWARE-COHERENT-SLOPE-MLE-SHADOW-v3-20261119, beta 0.3930206998877582, manifest reports 762 training rows. V2 source is the market-anchor research export, not new champion release. Original champion unchanged, Week12 unauthorized. Existing settlement evaluator executed against original unfilled template: 0 verified finals / 61 pending; correctly abstained from metrics/ROI.
This is a strong additional candidate with byte consistency and pregame Library creation chronology, but a self-issued manifest and storage metadata are NOT independent signed time anchors; feature availability, original bookmaker server receipt and actual game start still not independently authenticated. Search of raw quote archive/timestamp terms returned reports and public board exports, no original receipt independently verified this hour. No combined offer recovered. Count 61 distinct game contracts, 122 V2/V3 paired research rows separately from earlier 941/939/498 inventory; never equate rows with independent outcomes. No new actual cash P&L. Current Bovada official rules rechecked Dec 22: https://www.bovada.lv/help/sports-faq/parlay-betting ; standard push/no-action reduces active legs, refund if all removed; pre-match/live SGP differ; not historical price evidence.

## Correction to 04:00 E3 diagnostic
Hypothesis: export timezone labeling can change date-weighted estimates. The original timezone-aware pregame roster joins 61/61 settled workbook rows. Excel serial field labeled KickoffCT in the export matches original UTC wall clock for 61/61 and local wall clock for 0/61 (within one second). Thus the previous report's date groups were UTC dates mislabeled as local dates. Correct prior interpretation: weighting sensitivity remains, but the sign reversal does NOT survive actual CT calendar grouping. Report both explicitly; do not select a preferred timezone retrospectively based on sign.
| Calendar | Date | Games | Market minus shadow mean log loss |
|---|---|---:|---:|
| UTC export | Nov20 | 2 | -0.024041091136701553 |
| UTC export | Nov21 | 43 | 0.006845100453859226 |
| UTC export | Nov22 | 16 | 0.013169759482710389 |
| Original CT kickoff | Nov19 | 1 | 0.016781119656798293 |
| Original CT kickoff | Nov20 | 6 | -0.012859217211379911 |
| Original CT kickoff | Nov21 | 54 | 0.009580508751433167 |
Equal game +0.007491365392883768; equal UTC date -0.0013420770667106462; corrected equal CT date +0.00450080373228385. Shift +0.005842880798994496. Still only three dates; no meaningful temporal inference. This is a retrospective marginal-score arithmetic diagnostic, not joint probability model evaluation or independent settlement authentication. Date of evaluation must be precommitted, preferably consistent with research's America/Chicago slate definition; retain UTC timestamps and explicit conversion. No empirical V3 parlay dependence or economic claims.

## Reproduction
Python 3, artifact_tool for read-only spreadsheet access. Use private original files in a local folder, not public fixtures containing source rows. The following is the executed audit; only aggregate results emitted.
```python
import csv, json, hashlib, sys, math
from pathlib import Path
from datetime import datetime, timezone, timedelta
from collections import defaultdict
from artifact_tool import Blob, SpreadsheetFile
p=Path(sys.argv[1]); checks=[]
def ck(name,condition):
    if not condition: raise AssertionError(name)
    checks.append(name)
def read(n):
    with (p/n).open(newline='') as f:return list(csv.DictReader(f))
def dt(s):return datetime.fromisoformat(s)
m=json.loads((p/'NCAAFB_WEEK12_COHERENT_SHADOW_V3_FREEZE_MANIFEST.json').read_text())
for name,key in [('source_frozen_v2','source_frozen_v2_sha256'),('output_file','output_sha256'),('source_historical_features','source_historical_features_sha256'),('source_params','source_params_sha256')]:
    ck('hash '+name,hashlib.sha256((p/m[name]).read_bytes()).hexdigest()==m[key])
a=read(m['source_frozen_v2']); b=read(m['output_file']); t=read('NCAAFB_WEEK12_SETTLEMENT_TEMPLATE_V3.csv')
A={r['EventID']:r for r in a}; B={r['event_id']:r for r in b}; T={r['event_id']:r for r in t}
ck('unique 61-game roster',len(a)==len(b)==len(t)==len(A)==len(B)==len(T)==61 and A.keys()==B.keys()==T.keys() and len({r['GameID'] for r in a})==61)
fields=[('GameID','game_id'),('Away','away'),('Home','home'),('KickoffCT','kickoff_ct'),('QuoteCapturedUTC','quote_captured_utc'),('AwaySpread','away_spread'),('AwaySpreadOdds','away_spread_odds'),('HomeSpread','home_spread'),('HomeSpreadOdds','home_spread_odds')]
ck('paired exact contracts',all(all((float(r[x])==float(B[k][y]) if x in {'AwaySpread','AwaySpreadOdds','HomeSpread','HomeSpreadOdds'} else r[x]==B[k][y]) for x,y in fields) for k,r in A.items()))
ck('template identities and blank outcomes',all(all(A[k][x]==r[y] for x,y in fields[:4]) and not r['final_away_score'] and not r['final_home_score'] and r['game_status']=='PENDING' for k,r in T.items()))
freeze=dt(m['freeze_created_utc']); first=min(dt(r['KickoffCT']) for r in a); last=max(dt(r['KickoffCT']) for r in a)
ck('recorded chronology',all(dt(r['QuoteCapturedUTC'])<=dt(r['ModelScoredUTC'])<freeze<dt(r['KickoffCT']) and dt(B[k]['freeze_created_utc'])==freeze for k,r in A.items()))
ck('research only',all(r['ProductionAuthorized']=='0' and r['ActualScoreStatus']=='PENDING_RESEARCH_NO_RESULTS_IMPORTED' and B[k]['research_status']=='NOT_AUTHORIZED_STALE_NOV17_PRICE' and B[k]['actual_score_status']=='PENDING' for k,r in A.items()))
ck('normalized V3 probabilities',all(all(0<=float(r[x])<=1 for x in ('p_away_cover','p_push','p_home_cover')) and abs(sum(float(r[x]) for x in ('p_away_cover','p_push','p_home_cover'))-1)<1e-7 for r in b))
ck('same shadow model',all(r['model_id']==m['model_id'] and abs(float(r['model_retrained_beta'])-m['beta'])<1e-8 for r in b))
w=SpreadsheetFile.import_xlsx(Blob.load(str(p/'NCAAFB_WEEK13_FORWARD_CERTIFICATION_AND_BETSHEET_20261124.xlsx'))); rows=w.worksheets.get_item('Week12 Settled Frozen').get_range('A2:M62').values
ck('settled roster match',len(rows)==61 and {str(r[0]) for r in rows}==A.keys() and all(str(r[1])==A[str(r[0])]['GameID'] for r in rows))
local_matches=utc_matches=0; utc_groups=defaultdict(list); ct_groups=defaultdict(list); differences=[]
for r in rows:
    k=str(r[0]); kickoff=dt(A[k]['KickoffCT']); wall=datetime(1899,12,30)+timedelta(days=float(r[2]))
    local_matches+=abs((wall-kickoff.replace(tzinfo=None)).total_seconds())<1
    utc_matches+=abs((wall-kickoff.astimezone(timezone.utc).replace(tzinfo=None)).total_seconds())<1
    d=float(r[12]); utc_groups[str(wall.date())].append(d); ct_groups[str(kickoff.date())].append(d); differences.append(d)
ck('score differences reconcile',all(abs(float(r[10])-float(r[11])-float(r[12]))<1e-10 for r in rows))
ck('export clock identity',utc_matches==61 and local_matches==0)
def stats(g):return {k:{'n':len(v),'mean':sum(v)/len(v)} for k,v in sorted(g.items())}
def mean(g):return sum(sum(v)/len(v) for v in g.values())/len(g)
print(json.dumps({'checks':checks,'first':first.isoformat(),'last':last.isoformat(),'freeze_margin_h':(first-freeze).total_seconds()/3600,'quote_age_at_freeze_h':(freeze-dt(a[0]['QuoteCapturedUTC'])).total_seconds()/3600,'utc_matches':utc_matches,'local_matches':local_matches,'export_date':stats(utc_groups),'canonical_ct_date':stats(ct_groups),'game_mean':sum(differences)/61,'export_date_mean':mean(utc_groups),'ct_date_mean':mean(ct_groups)},indent=2))
```

## Checkpoint
14/14 new audit assertions passed, plus original evaluator pending-template abstention verified separately. Tonight cumulative assertions 75/75 (previous 61 plus 14); unified 158 + 9 prior, not rerun. E1/E2 advanced candidate recovery but empirical qualification blocked, E3 corrected timezone diagnostic, E4 partial, E5 next closing reconciliation. Formal 7/16 complete unchanged: V1,V2,V3,V4.1,V4.2a,V4.2c,V4.2d complete; V4.2b,V4.3,V4.5–8 partial; V4.4,V4.9 blocked; V4.10 pending. Next: document remaining gate requirements, distinguish storage chronology and independently anchored bytes, reconcile corrected date results in closing report. Original source recovery is significant, but qualified predictions and combined offers still zero. No changes to production, models, wagering or private data disclosure.
