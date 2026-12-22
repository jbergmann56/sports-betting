# Parlay research — 2026-12-22 01:00 checkpoint
Research night 2026-12-21. Opening plan e5cfd4bbc81416621e61a530e71615870d6c6786; incoming HEAD 239217dfdd1ac735debe48a247da6f954c928ab9. PR #31 closed unmerged; PR #95 open draft, 53 commits/55 paths. Previous CI both completed success. E1–E5 unchanged.

## E3 / V4.5–6: irregular calendar weighting and structural pilot/holdout checks
Hypothesis: equal weighting of batches with unequal coverage changes the equal-date estimand; preserving calendar gaps and date weights is necessary but does not guarantee calibrated inference. Baseline V3 independence vs same-marginal challenger, paired joint log-loss difference. No actual predictions, features, quote times, combined odds or cash P&L used. Structural fixtures are invented score differences only. Model/quote eligibility remains upstream and unverified.

Executed dependency-free JavaScript below. Fixed synthetic 200 calendar days, 20 ten-day batches alternating 2 and 8 observed dates, 100 eligible dates, standardized score difference means -0.3 and +0.3 respectively, stationary Gaussian AR(1) residuals with rho=0 or .6, seed 2026122201, 10,000 paths each, 20,000 total. True eligible-date mean .18, equal-batch estimand 0. Missing calendar days are not zero observations. Compared date-weighted mean and equal-batch mean; naive iid t interval vs cluster-score sandwich ratio SE with t(19) multiplier; both intervals target eligible-date mean. This is a sensitivity example, not a calibrated inferential method; sandwich assumes independent clusters and finite-sample coverage can fail. No actual sports dependence estimated. Nominal coverage 95%; Monte Carlo SE at most 0.5 percentage points. Equal date mean weights each date equally after aggregation of unique paired targets; same physical game on different dates rejected in this draft. Exact paired-target identity and authenticated custody must be verified upstream; structural split gate cannot establish those. Gap length and uncertainty method still to be chosen using eligible pilot data, not holdout.

Actual executed output:
```json
{
  "passed": [
    "equal date estimand",
    "unequal batch counterexample",
    "calendar gaps retained",
    "duplicate target rejected",
    "cross-date shared game rejected",
    "invalid date rejected",
    "one batch inference abstains",
    "valid split",
    "insufficient gap rejected",
    "shared game rejected",
    "late policy rejected",
    "post-start scoring rejected",
    "unavailable pilot outcomes rejected",
    "simulation target and weighting"
  ],
  "example": {
    "n": 4,
    "B": 2,
    "mean": 1.5,
    "equalBatch": 1,
    "clusterSE": 0.75,
    "blocks": [
      [
        0,
        {
          "n": 1,
          "sum": 0
        }
      ],
      [
        1,
        {
          "n": 3,
          "sum": 6
        }
      ]
    ]
  },
  "results": [
    {
      "rho": 0,
      "R": 10000,
      "dateMean": 0.17852481837515935,
      "equalBatchMean": -0.0009300842245386924,
      "dateRMSE": 0.10038676869543234,
      "equalBatchRMSE": 0.22017703506968495,
      "naiveCoverage": 0.9546,
      "clusterCoverage": 0.9606,
      "naiveWidth": 0.4070217631528281,
      "clusterWidth": 0.4479526673093656
    },
    {
      "rho": 0.6,
      "R": 10000,
      "dateMean": 0.17696594019529263,
      "equalBatchMean": -0.0016678476070294175,
      "dateRMSE": 0.17102059473673245,
      "equalBatchRMSE": 0.25503057879749647,
      "naiveCoverage": 0.7582,
      "clusterCoverage": 0.9428,
      "naiveWidth": 0.4024173184413213,
      "clusterWidth": 0.6981738533709746
    }
  ]
}
```
14 assertions, including deterministic unequal weighting, preserved gaps, duplicate/cross-date rejection, invalid dates, abstention with one batch, chronological split, shared-game exclusion, policy freeze before scoring, scoring before start, pilot outcomes available before freeze. These are new structural/design checks, not additions to the prior 158+9 suite. No repeated prior tests. Date-weighted cluster interval is illustrative only; no recommendation to adopt fixed ten-day batches. No independent preregistration yet.

## E1/E2
Targeted library search for independent timestamped original manifest / signed .tsr/.ots and genuine combined-offer receipts surfaced previously reviewed November 9/10 offer reports, November 10 retrospective overlay and NHL workbook with unverified quotes. No new qualifying evidence in returned results; not exhaustive. Public Bovada standard parlay rules checked 2026-12-22: https://www.bovada.lv/help/sports-faq/parlay-betting ; pushes/no action reduce active legs, all removed returns stake; separate same-game rules. Rules do not authenticate historical offers. No private content copied. 941 candidate records, 939 quote joins, 498 storage corroborated, 0 independently authenticated predictions/combined offers. NCAABB V4/V5 and NBA R3/R4 prior cohorts remain unqualified; no new model fit, calibration, empirical risk, or cash P&L.

## Reproduction
Run the following JavaScript with Node.js; no dependencies.
```js
function day(s) {
  if (!/^\d{4}-\d{2}-\d{2}$/.test(s)) throw Error("bad calendar label");
  const t=Date.parse(s+"T00:00:00Z");
  if (!Number.isFinite(t)||new Date(t).toISOString().slice(0,10)!==s) throw Error("invalid calendar day");
  return t/86400000;
}

function aggregate(rows,origin,width) {
  if(!Number.isInteger(width)||width<1||!rows.length) throw Error("empty or invalid width");
  const dates=new Map(),seen=new Set(),gameDates=new Map();
  for(const r of rows){
    const d=day(r.date); if(d<day(origin)||!r.target||!r.game||!Number.isFinite(r.delta))throw Error("invalid row");
    if(seen.has(r.target))throw Error("duplicate canonical target");
    seen.add(r.target);
    if(gameDates.has(r.game)&&gameDates.get(r.game)!==d)throw Error("cross-date game");
    gameDates.set(r.game,d);
    const a=dates.get(d)||[];a.push(r.delta);dates.set(d,a);
  }
  const blocks=new Map();let sum=0;
  for(const [d,a] of dates){const m=a.reduce((s,x)=>s+x,0)/a.length;sum+=m;const k=Math.floor((d-day(origin))/width);const b=blocks.get(k)||{n:0,sum:0};b.n++;b.sum+=m;blocks.set(k,b)}
  const n=dates.size,mean=sum/n,b=[...blocks.values()],B=b.length;
  return {n,B,mean,equalBatch:b.reduce((s,x)=>s+x.sum/x.n,0)/B,clusterSE:B>=2?Math.sqrt(B/(B-1)*b.reduce((s,x)=>s+(x.sum-x.n*mean)**2,0)/n**2):null,blocks:[...blocks.entries()].sort((a,b)=>a[0]-b[0])};
}

function splitGate(pilot,holdout,freeze,minimumGapDays) {
  if(!pilot.length||!holdout.length||!Number.isFinite(freeze)||!Number.isInteger(minimumGapDays)||minimumGapDays<0)throw Error("missing split policy");
  const last=Math.max(...pilot.map(x=>day(x.date))),first=Math.min(...holdout.map(x=>day(x.date)));
  if(first-last-1<minimumGapDays)throw Error("insufficient chronological gap");
  const p=new Set(pilot.map(x=>x.game));
  for(const x of holdout){
    if(p.has(x.game))throw Error("shared physical game");
    if(!Number.isFinite(x.scored)||!Number.isFinite(x.start)||!(freeze<x.scored&&x.scored<x.start))throw Error("freeze or scoring chronology");
  }
  for(const x of pilot)if(!Number.isFinite(x.outcomeAvailable)||x.outcomeAvailable>freeze)throw Error("pilot outcome not available at policy freeze");
  return true;
}

function simulate(rho,R=10000,seed=2026122201) {
  let state=seed>>>0;function u(){state=(Math.imul(1664525,state)+1013904223)>>>0;return (state+.5)/4294967296}
  function norm(){return Math.sqrt(-2*Math.log(u()))*Math.cos(2*Math.PI*u())}
  let w=0,e=0,ws=0,es=0,naiveCov=0,clusterCov=0,naiveWidth=0,clusterWidth=0;
  for(let i=0;i<R;i++){
    let x=norm(),a=[],b=[];
    for(let k=0;k<20;k++){
      let sum=0,n=0;
      for(let j=0;j<10;j++){
        if(k||j)x=rho*x+Math.sqrt(1-rho*rho)*norm();
        if(j<(k%2?8:2)){let y=x+(k%2?.3:-.3);sum+=y;n++;a.push(y)}
      }b.push({n,sum});
    }
    let m=a.reduce((s,z)=>s+z,0)/100,em=b.reduce((s,z)=>s+z.sum/z.n,0)/20;
    const hn=1.9842169515*Math.sqrt(a.reduce((s,z)=>s+(z-m)**2,0)/99/100);
    const hc=2.0930240544*Math.sqrt(20/19*b.reduce((s,z)=>s+(z.sum-z.n*m)**2,0)/10000);
    w+=m;e+=em;ws+=(m-.18)**2;es+=(em-.18)**2;
    naiveCov+=Math.abs(m-.18)<=hn;clusterCov+=Math.abs(m-.18)<=hc;naiveWidth+=2*hn;clusterWidth+=2*hc;
  }
  return {rho,R,dateMean:w/R,equalBatchMean:e/R,dateRMSE:Math.sqrt(ws/R),equalBatchRMSE:Math.sqrt(es/R),naiveCoverage:naiveCov/R,clusterCoverage:clusterCov/R,naiveWidth:naiveWidth/R,clusterWidth:clusterWidth/R};
}

function run(){
  let passed=[];function check(label,fn){if(!fn())throw Error(label);passed.push(label)}
  function rejects(fn){try{fn();return false}catch{return true}}
  const row=(date,target,game,delta)=>({date,target,game,delta});
  const r=[row("2026-01-01","a","g1",-1),row("2026-01-01","b","g1",1),row("2026-01-11","c","g2",2),row("2026-01-12","d","g3",2),row("2026-01-13","e","g4",2)];
  const a=aggregate(r,"2026-01-01",10);
  check("equal date estimand",()=>a.mean===1.5&&a.n===4&&a.B===2);
  check("unequal batch counterexample",()=>a.equalBatch===1);
  check("calendar gaps retained",()=>aggregate([r[0],row("2026-01-21","z","g5",1)],"2026-01-01",10).blocks[1][0]===2);
  check("duplicate target rejected",()=>rejects(()=>aggregate([...r,r[0]],"2026-01-01",10)));
  check("cross-date shared game rejected",()=>rejects(()=>aggregate([...r,row("2026-01-14","z","g1",1)],"2026-01-01",10)));
  check("invalid date rejected",()=>rejects(()=>day("2026-02-30")));
  check("one batch inference abstains",()=>aggregate([r[0]],"2026-01-01",10).clusterSE===null);
  const p=[{date:"2026-01-01",game:"p",outcomeAvailable:10}],h=[{date:"2026-01-05",game:"h",scored:21,start:22}];
  check("valid split",()=>splitGate(p,h,20,3));
  check("insufficient gap rejected",()=>rejects(()=>splitGate(p,h,20,4)));
  check("shared game rejected",()=>rejects(()=>splitGate(p,[{...h[0],game:"p"}],20,3)));
  check("late policy rejected",()=>rejects(()=>splitGate(p,h,21,3)));
  check("post-start scoring rejected",()=>rejects(()=>splitGate(p,[{...h[0],scored:22}],20,3)));
  check("unavailable pilot outcomes rejected",()=>rejects(()=>splitGate([{...p[0],outcomeAvailable:21}],h,20,3)));
  const results=[simulate(0),simulate(.6)];
  check("simulation target and weighting",()=>results.every(z=>Math.abs(z.dateMean-.18)<.02&&Math.abs(z.equalBatchMean)<.02));
  return {passed,example:a,results};
}

console.log(JSON.stringify(run(),null,2));
```

## Checkpoint
E1 partial, E2 blocked, E3 advanced draft, E4 partial, E5 pending. Formal 7/16 complete (V1,V2,V3,V4.1,V4.2a,V4.2c,V4.2d), partial V4.2b,V4.3,V4.5–8, blocked V4.4,V4.9, pending V4.10. Existing unified regression 158/158 +9/9 not rerun; new checks standalone. Next E3 define uncertainty and coverage acceptance criteria from eligible pilot, no fit absent evidence; E1/E2 when original evidence recovered; E4 review matched incident vs gross exposure methodology if independent. No champion/production/wager changes. Research-only report. Latest CI pending verification.
