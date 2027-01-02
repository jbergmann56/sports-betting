# Parlay research — December 26, 2026 00:00 CT checkpoint
Night starting December 25; lookup began December 25 23:57 CT. Opening E1–E5 plan 4058524aa7c1a1132a3e253439cb92b76218bab3 unchanged. #31 closed/unmerged; #95 open draft, entry HEAD 8130a47e66b3e8aa513e4e873a66d78d9e68ae11, 62 commits. Both Verify repository contracts and Research path guard on entry HEAD confirmed completed/success. Prior 18 checks carried forward, not rerun.

## E1/E2 custody and quotes
Read metadata for corrected Dec 22 snapshot folder by exact existing locator (not published): native Drive folder created/modified Dec 22 05:04:10.054Z, not an archive or shortcut; capability/permission details not returned. Folder metadata cannot yield raw member bytes; preceding checkpoint had zero visible member file IDs. No member transfer attempted without a file ID; 0/3 required files remain available (OUTBOX_MANIFEST.json, catalog.csv, gambling.sqlite). No changes to sharing or folder. Need authorized individual file access or private immutable snapshot copy and independently verifiable original receipts. No inference of deletion.
Public current check Dec 25: https://www.bovada.lv/sports/specials/parlay-booster lists promotional combinations, including Dec 26; https://www.bovada.lv/help/sports-faq/parlay-betting explains standard push reductions and approximate payouts, not original captured combined-price receipts. https://hub.bovada.lv/sports/same-game-parlay-vs-regular-parlay/ distinguishes products. Excluded promotion/SGP/generic tables; zero eligible new offers. No account accessed.

## E1 independent feature availability regression
Source inspection at entry HEAD: scripts/research/parlay/prospective_manifest_fixture.py binds feature object with keys game/cutoff and validates cutoff <= prediction asof; integrated_anchor_fixture.py verifies local synthetic anchor timing, not independent original input publication; offer_consistency_gate_20261219.mjs validates feature cutoff <= asof and hashes/claimed times. These are deliberately structural/synthetic gates, not empirical authentication. Existing late-feature check moves claimed cutoff; new diagnostic holds claimed cutoff fixed while changing source receipt availability/revision. Hypothesis: a valid cutoff assertion and exact aggregate feature hash alone do not prove all original feature inputs were available at that cutoff.
Compare deliberately minimal claimed cutoff predicate to proposed isolated source-availability predicate, which requires one matching verified receipt for each required exact source revision and its independently supported availability upper bound at or before cutoff. The fixture assumes an upstream verified flag only for simulation; a real verifier must validate exact raw bytes, trust, source identity, cutoff semantics and completeness of dependencies. Hash strings are synthetic labels, not actual source digests. Equality at cutoff allowed for this illustration of an inclusive cutoff; if source clock precision or cutoff semantics ambiguous, fail closed under actual frozen policy. No new production or certification policy.
13 constructed cases, two hypothetical required input revisions; no actual games, feature values, model scores, quotes or outcomes. 12/13 cutoff-only accepted; 2/13 receipt-aware accepted; 10 cutoff-only counterexamples. 13/13 expected outcomes passed. This is not an empirical leakage rate, calibrated model comparison, or actual cash performance. No full repo regression rerun.

Reproduce with JS:
```js
const h="a".repeat(64),j="b".repeat(64),k="c".repeat(64);
const fixture=()=>({cutoff:100,asof:110,required:[{id:"A",revision:h},{id:"B",revision:j}],receipts:[{id:"A",revision:h,eventAt:70,availableUpper:90,verified:true},{id:"B",revision:j,eventAt:80,availableUpper:99,verified:true}]});
const baseline=f=>f.cutoff<=f.asof;
const gate=f=>{
 if(!Number.isSafeInteger(f.cutoff)||!Number.isSafeInteger(f.asof)||!baseline(f)||!Array.isArray(f.required)||!Array.isArray(f.receipts)||!f.required.length||f.required.length!==f.receipts.length)return false;
 const ids=new Set();
 for(const r of f.required){
  if(typeof r.id!=="string"||!r.id||ids.has(r.id)||!(/^[0-9a-f]{64}$/.test(r.revision)))return false;
  ids.add(r.id);
  const rs=f.receipts.filter(x=>x.id===r.id);
  if(rs.length!==1)return false;
  const x=rs[0];
  if(x.revision!==r.revision||x.verified!==true||!Number.isSafeInteger(x.availableUpper)||x.availableUpper>f.cutoff)return false;
 }
 return true;
};
const cases=[
["complete bound receipts",f=>{},true],
["availability at cutoff",f=>f.receipts[1].availableUpper=100,true],
["late data despite old event",f=>f.receipts[1].availableUpper=101,false],
["later revised bytes",f=>f.receipts[1].revision=k,false],
["missing source",f=>f.receipts.pop(),false],
["duplicate receipt",f=>f.receipts[1]={...f.receipts[0]},false],
["untrusted receipt",f=>f.receipts[1].verified=false,false],
["missing availability",f=>delete f.receipts[1].availableUpper,false],
["nonfinite availability",f=>f.receipts[1].availableUpper=Infinity,false],
["extraneous receipt",f=>f.receipts.push({...f.receipts[0],id:"C"}),false],
["duplicate requirement",f=>f.required[1]={...f.required[0]},false],
["feature cutoff after forecast",f=>f.cutoff=111,false],
["backdated event is not availability",f=>{f.receipts[1].eventAt=1;f.receipts[1].availableUpper=120},false]
];
const results=cases.map(([name,mutate,want])=>{const f=fixture();mutate(f);const b=baseline(f),g=gate(f);if(g!==want)throw Error(name);return {name,baseline:b,gate:g}});
console.log(JSON.stringify({results,checks:results.length,baselineAccepted:results.filter(x=>x.baseline).length,gateAccepted:results.filter(x=>x.gate).length,pointOnly:results.filter(x=>x.baseline&&!x.gate).length},null,2));
```

## Checkpoint
E1 partial: new input-revision availability diagnostic 13/13; private files/independent trust still missing. E2 partial, combined offers blocked. E3 joint dependence/proper-score comparison partial, no qualified holdout; E4 exposure risk partial, no executable economic comparison; E5 final certification pending. 7/16 unchanged: complete V1,V2,V3,V4.1,V4.2a,V4.2c,V4.2d; partial V4.2b,V4.3,V4.5,V4.6,V4.7,V4.8; blocked V4.4,V4.9; pending V4.10. Prior 941 candidates/939 exact joins/498 storage corroborated and separate 122 NCAAFB paired rows/61 games unchanged. Zero new independently authenticated predictions, standard combined offers or actual cash observations. Night total 31 standalone passing checks (8+10+13), not full suite. Next: if private immutable snapshot member IDs or transfer become available, verify recorded digests, source completeness, each exact revision's independently supported availability upper bound and actual start. Otherwise E3/E4 independent concrete gap only, no repeated source search without new lead. No production, champion, sizing, promotion or wagers. No private locators/rows in this report. CI for this report pending.
