# Parlay research — 2026-12-26 01:00 CT checkpoint
Night starting December 25; opening plan 4058524aa7c1a1132a3e253439cb92b76218bab3 unchanged. Entry HEAD 27cdcad5b6d19310d00f45f0f0a946bdbdb8cc79, #95 open draft/unmerged, 63 commits/65 paths. #31 closed unmerged. Entry Research path guard and Verify repository contracts both completed success. Midnight checkpoint read by exact SHA. Prior 31 standalone checks carried forward, not rerun.

## E3 / V4.5–6, E4 relevance: coherence across overlapping forecast distributions
Prior proper_score_diagnostics_20261219.mjs validates per-ticket joint normalization, matching original marginals, consistent repeated legs and paired scoring; V3 common-rank mixture is globally coherent by construction. Prior Dec20 duplicate diagnostics and Dec22 calendar, exposure and drawdown work do not supply a general compatibility certificate for separately supplied overlapping ticket probabilities. This is a new isolated counterexample, not evidence that V3 is defective. Hypothesis: each pair can be locally valid while no common slate distribution exists, even if the pairwise correlation matrix is positive definite. Baseline local pair Frechet bounds; proposed diagnostic exact feasibility interval for three distinct binary legs (zero push special case). Let p_i=P(W_i), q_ij=P(W_i W_j), t=P(W_1 W_2 W_3). Nonnegativity of eight atoms implies lower=max(0,q12+q13-p1,q12+q23-p2,q13+q23-p3), upper=min(q12,q13,q23,1-sum(p)+sum(q)). Feasible iff local checks pass and lower <= upper. No empirical fit, no actual scores, model feature cutoffs, quote timestamps, offers or cash. Exact integer arithmetic in hundredths.

All three marginals .50, q=.14 for each pair: each pair has nonnegative distribution (.14,.36,.36,.14); correlation -.44 and eigenvalues .12,1.44,1.44. But triple lower 0 > upper -.08, impossible. Independence q=.25 each allows t in [0,.25]; independent t=.125 is one witness, not uniquely identified by pairs (not on hundredths grid but allowed analytically). Symmetric perfectly aligned q=.50 forces t=.50. Anticorrelated pair q12=0, q13=q23=.25 forces t=0.
Grid all 11^3 combinations of q in {0,.05,...,.50}, all locally valid. 451/1331 globally feasible, 880/1331 impossible (66.12% of constructed grid, not real-world frequency). Cross-check every point by exhaustive integer triple-mass search from 0 to 50 and confirm exact witness marginals/pairs. Because bounds are integer-valued in this grid, integer witness search suffices. 13/13 assertions passed in JS execution of equivalent code below. No full repository rerun. Need full W/P/L joint-state feasibility for pushes and larger overlapping portfolios before relying on arbitrary separately estimated pair distributions; do not silently repair, clip or promote any probabilities. A common generative distribution or an explicit feasibility witness is necessary for portfolio risk; local scoring alone is insufficient. Not a new certification threshold.

## Reproduction
Save fenced code as .mjs and execute with Node; exact arithmetic and synthetic data only. Standalone Node execution of this committed text was not performed; equivalent code executed during research.
```js
// Research only. Integer probability masses in hundredths, three distinct binary legs, no pushes.
const S=100;
const local=(p,q)=>p.length===3&&q.length===3&&[...p,...q].every(x=>Number.isInteger(x)&&x>=0&&x<=S)&&[[0,1],[0,2],[1,2]].every(([i,j],k)=>q[k]>=Math.max(0,p[i]+p[j]-S)&&q[k]<=Math.min(p[i],p[j]));
function atoms(p,q,t){
 const [a,b,c]=p,[ab,ac,bc]=q;
 return [S-a-b-c+ab+ac+bc-t,c-ac-bc+t,b-ab-bc+t,bc-t,a-ab-ac+t,ac-t,ab-t,t];
}
function bounds(p,q){
 if(!local(p,q))return null;
 const [a,b,c]=p,[ab,ac,bc]=q;
 return [Math.max(0,ab+ac-a,ab+bc-b,ac+bc-c),Math.min(ab,ac,bc,S-a-b-c+ab+ac+bc)];
}
const feasible=(p,q)=>{const b=bounds(p,q);return b!==null&&b[0]<=b[1]};
function witnessOK(p,q,v){
 return v.every(x=>x>=0)&&v.reduce((a,b)=>a+b,0)===S&&
 [v[4]+v[5]+v[6]+v[7],v[2]+v[3]+v[6]+v[7],v[1]+v[3]+v[5]+v[7]].every((x,i)=>x===p[i])&&
 [v[6]+v[7],v[5]+v[7],v[3]+v[7]].every((x,i)=>x===q[i]);
}
const p=[50,50,50],bad=[14,14,14],ind=[25,25,25],edge=[0,25,25],aligned=[50,50,50];
let total=0,accepted=0,rejected=0,agree=true,witnesses=true;
for(let a=0;a<=50;a+=5)for(let b=0;b<=50;b+=5)for(let c=0;c<=50;c+=5){
 const q=[a,b,c];total++;
 const f=feasible(p,q);
 const brute=Array.from({length:51},(_,t)=>t).some(t=>witnessOK(p,q,atoms(p,q,t)));
 agree&&=f===brute;
 if(f){accepted++;witnesses&&=witnessOK(p,q,atoms(p,q,bounds(p,q)[0]))}else rejected++;
}
const checks=[
 ["counterexample locally valid",local(p,bad)],
 ["counterexample globally impossible",!feasible(p,bad)],
 ["counterexample correlation positive definite",1+2*(-.44)>0&&1-(-.44)>0],
 ["independence feasible",feasible(p,ind)],
 ["independence bounds correct",String(bounds(p,ind))==="0,25"],
 ["boundary anticorrelation feasible",feasible(p,edge)&&String(bounds(p,edge))==="0,0"],
 ["perfect positive dependence feasible",feasible(p,aligned)&&String(bounds(p,aligned))==="50,50"],
 ["invalid pair rejected",!feasible(p,[51,25,25])],
 ["invalid probability rejected",!feasible([101,50,50],ind)],
 ["noninteger input rejected",!feasible(p,[14.5,14,14])],
 ["grid agrees with exhaustive integer atom check",agree],
 ["every accepted grid point has exact witness",witnesses],
 ["grid accounting",total===1331&&accepted+rejected===total]
];
if(checks.some(x=>!x[1]))throw Error(JSON.stringify(checks));
console.log(JSON.stringify({total,accepted,rejected,checks,badBounds:bounds(p,bad),indBounds:bounds(p,ind),edgeBounds:bounds(p,edge),alignedBounds:bounds(p,aligned)},null,2));
```

## Source and checkpoint
Fresh public lookup Dec26: https://www.bovada.lv/sports/specials/parlay-booster and https://www.bovada.lv/sports/specials/2026-specials display promotional/special products; https://www.bovada.lv/sports?overlay=join shows individual lines only; https://www.bovada.lv/help/sports-faq/parlay-betting confirms regular parlay push reductions. No independently timestamped standard combined offer receipt recovered; no account accessed. No new private snapshot file IDs or independent timestamp receipts in this run; no duplicate private folder search. Prior inventory unchanged: 941 candidate predictions, 939 exact joins, 498 storage corroborated, separate 122 NCAAFB paired rows/61 games; zero independently authenticated predictions/standard offers/actual cash observations. E1 partial; E2 partial/blocked; E3 partial advanced on coherence; E4 partial, economic validation blocked; E5 final certification pending. Formal 7/16 unchanged: complete V1,V2,V3,V4.1,V4.2a,V4.2c,V4.2d; partial V4.2b,V4.3,V4.5,V4.6,V4.7,V4.8; blocked V4.4,V4.9; pending V4.10. Night total 44 standalone checks (8+10+13+13), not empirical trials. Next: E3/E4 extend compatibility checks to ternary push support or verify shared generating distribution in existing research code, only if not already covered. E1/E2 resume on new original private artifacts and independently trusted receipts. No production/scoring/champion/sizing/promotion/wagers, no personal data or private locators. Latest CI pending at writing.
