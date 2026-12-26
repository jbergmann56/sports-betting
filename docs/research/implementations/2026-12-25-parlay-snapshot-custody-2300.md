# Parlay research — December 25, 2026, 23:00 CT slot
Night starting December 25; source lookup initiated 22:55 CT. Preserve opening E1–E5 plan (4058524aa7c1a1132a3e253439cb92b76218bab3). #31 closed unmerged, #95 open draft, entry HEAD 147a8ac59cd3de84cc1b5ea44f1b3999ddcc5376 (61 commits, 63 changed files); both Research path guard and Verify repository contracts workflows on entry HEAD confirmed successful. No repeat of opening 8 normalization assertions.

## E1/E2 private custody lookup
Hypothesis: the corrected exchange snapshot could provide original source bytes, but only independent pregame evidence can authenticate their availability. Read main docs/model-data/exchange.md (blob 520dc0858311a9b7d7dc6a9555734bd668c1a6dc). Read-only Drive folder listing found one outbox snapshot folder (corrected Dec 22), zero visible files within it, two NBA historical replay package folders under inbox (zero visible children in either), zero visible files in receipts. Exact manifest filename search yielded zero; catalog/database searches returned unrelated references, not the required raw files. Targeted Library search returned prior research reports and Dec 19 NCAAFB sheet, not the corrected snapshot manifest/catalog or independent timestamp receipt. Do not infer physical deletion from connector visibility. Expected snapshot files: OUTBOX_MANIFEST.json, catalog.csv, gambling.sqlite; 0/3 accessible in this lookup. No snapshot bytes hashed or catalog records inspected. No account data accessed; private locators and source rows excluded from this repository. Documented NBA November 12 replay packages were imported in December, and even independently confirmed receipt times in December would not authenticate original November pregame availability. Prior documented 84 runs/541 sources are not fresh observations.

Public Bovada standard rules checked again Dec 25 (https://static.bovada.lv/help/sports-faq/parlay-betting); push reduction and distinct SGP rules unchanged, examples and payout tables excluded. No new verified standard combined quote; no current market offer inferred from help pages.

## E1 independent boundary regression: uncertainty of actual start
Existing scripts/research/parlay/prospective_timestamp_fixture.py (blob from entry branch, local TSA fixture) checks signed time plus one-second accuracy against a point start. Generalize for research design only: require finite nonnegative uncertainties for both timestamp and actual start; accept chronology only when latest possible anchor time is strictly earlier than earliest possible actual start. Actual start uncertainty must be supported by evidence, not assumed zero. The point comparator is deliberately naive, not a claim about production or existing local TSA fixture. A positive interval check is necessary, not sufficient: signature, trust, actual game identity, source and feature/quote availability still independently required. No policy threshold, release or production change.

Ten synthetic cases, no actual games, prices, model fit, outcomes or account records. Naive point comparator accepted 8/10, strict interval check 2/10; six point-only false eligibility examples under the constructed rules, including three invalid-input cases. Not an empirical false-positive rate. Both uncertainty intervals touching is rejected; missing, negative, nonfinite input fails closed. New checks 10/10 passed using JavaScript:
```js
const cases=[
["clear pregame",80,1,100,0,true,true],
["signed time at kickoff",100,0,100,0,false,false],
["timestamp accuracy touches start",99,1,100,0,true,false],
["actual start lower bound touches anchor",98,0,100,2,true,false],
["both uncertainties overlap",97,2,100,2,true,false],
["both uncertainties separated",95,2,100,2,true,true],
["post-start",101,0,100,0,false,false],
["missing start uncertainty",80,1,100,null,true,false],
["negative accuracy",80,-1,100,0,true,false],
["nonfinite start",80,1,Infinity,0,true,false]
];
const strict=(t,a,s,b)=>[t,a,s,b].every(Number.isFinite)&&a>=0&&b>=0&&t+a<s-b;
const results=cases.map(([name,t,a,s,b,wantPoint,wantStrict])=>({name,point:t<s,interval:strict(t,a,s,b),pass:(t<s)===wantPoint&&strict(t,a,s,b)===wantStrict}));
if(!results.every(x=>x.pass))throw Error("fixture failed");
console.log(results);
```
Units arbitrary seconds from a common epoch. This uses bounded symmetric time uncertainty for illustration; asymmetric intervals can be compared directly. No claim about an official feed's actual precision or empirical calibration. No full repository suite rerun.

## Checkpoint
E1 partial: snapshot access narrowed to missing visible bytes and new interval regression 10/10. E2 partial / actual offer blocked; E3 dependence and proper-score comparison partial, no eligible holdout; E4 exposure risk partial, no executable economic comparison; E5 final certification pending. Formal 7/16 unchanged. Candidate counts 941/939/498, separate NCAAFB 122 rows/61 games unchanged; 0 newly independently authenticated predictions, combined offers or actual cash observations. Night total 18 new synthetic checks across opening and this slot, no duplicate count. V1–3 and V4.1/2a/2c/2d complete; V4.2b/3/5/6/7/8 partial; V4.4/9 blocked; V4.10 pending. Next: determine if authorized private read-only file transfer of corrected snapshot is available (not working database), verify raw manifest/catalog/DB against recorded SHA-256 and inspect qualifying original source pins only if bytes available; otherwise use independent eligible provenance task and avoid repeating identical searches without changed evidence. Request eventual access to snapshot files and trusted pregame receipts; do not publish private bytes. No champion, production, promotion, sizing or wager changes. New report CI pending at writing.
