# Parlay research — 2026-12-22 02:00 CT
Night beginning December 21. E1–E5 plan unchanged: e5cfd4bbc81416621e61a530e71615870d6c6786. Incoming HEAD 7cb0550e3b8f98e556fb089a0918a992f1001746, PR #95 open draft (54 commits/56 paths), original #31 closed unmerged. Both incoming workflows completed successfully.

## E4 / V4.7–8: exact incident exposure counterfactual
Prior fixture scripts/research/parlay/exposure_risk_fixture_20261219.mjs and report docs/research/implementations/2026-12-19-parlay-exposure-risk-0200.md established equal gross and fractional allocation but unequal full incident exposure. New objective: quantify the consequence of matching the full incident vector instead, using same reference capital, zero-return unallocated remainder. No optimization or live recommendation. For nonnegative ticket weights w and distinct physical games per ticket, sum_g I_g = sum_t |legs_t| w_t = G + sum_t (|legs_t|-1) w_t. Thus identical gross and full incident vector to a singles-only comparator is impossible with positive multi-leg exposure. This is a structural identity, not empirical evidence. Compare two distinct estimands; report gross, full incident, reference capital and deployed-capital denominators. Use the same prior synthetic three-game W/P/L fixture, 27 exact states per q, marginals .5/.1/.4, illustrative decimal 1.8, independence and common-rank mixtures q=0,.2,1 (not estimated correlations). No dates, model predictions, feature cutoffs, observed quote timing or actual combined prices; no actual P&L. The incident-matched counterfactual simply rescales the existing mixed fixture by 2/3; it is not a new strategy selection. Fixed common reference capital 1. ES averages exact worst alpha probability mass, fractional boundary atom; see https://arxiv.org/abs/cond-mat/0104295. Current Bovada standard parlay rules rechecked Dec 22: https://www.bovada.lv/help/sports-faq/parlay-betting ; pushes/no action reduce active legs and all removed refunds stake; actual repricing terms not verified. Synthetic product pricing only. SGPs, bonuses and real account data excluded.

## Actual executed results
{
  "tests": [
    "gross and reserve reconcile",
    "incident identity",
    "equal gross cannot equal incident here",
    "matched per-game incident",
    "gross differs at exact incident match",
    "mixture probabilities normalized",
    "same marginal probabilities across mixtures",
    "independent expectation zero",
    "prior equal gross variance and ES reproduce",
    "risk homogeneity",
    "per gross risk invariant to scaling",
    "deployed loss distinct from full reference loss",
    "loss frequency invariant under positive scaling"
  ],
  "exp": {
    "singles": {
      "gross": 1,
      "reserve": 0,
      "incident": [
        0.3333333333333333,
        0.3333333333333333,
        0.3333333333333333
      ],
      "excess": 0
    },
    "mix": {
      "gross": 0.9999999999999999,
      "reserve": 1.1102230246251565e-16,
      "incident": [
        0.5,
        0.5,
        0.5
      ],
      "excess": 0.5
    },
    "matched": {
      "gross": 0.6666666666666667,
      "reserve": 0.33333333333333326,
      "incident": [
        0.3333333333333333,
        0.3333333333333333,
        0.3333333333333333
      ],
      "excess": 0.3333333333333333
    }
  },
  "results": [
    {
      "q": 0,
      "singles": {
        "mean": 1.3877787807814457e-17,
        "sd": 0.48989794855663565,
        "es20": 0.6560000000000001,
        "es05": 1,
        "pLoss": 0.48400000000000015,
        "pDeployedLoss": 0.06400000000000002,
        "pReferenceLoss": 0.06400000000000002,
        "maxLoss": 1,
        "sdPerGross": 0.48989794855663565,
        "es20PerGross": 0.6560000000000001
      },
      "mix": {
        "mean": -4.163336342344337e-17,
        "sd": 0.7636753236814713,
        "es20": 0.8280000000000001,
        "es05": 0.9999999999999999,
        "pLoss": 0.48400000000000015,
        "pDeployedLoss": 0.06400000000000002,
        "pReferenceLoss": 0.06400000000000002,
        "maxLoss": 0.9999999999999999,
        "sdPerGross": 0.7636753236814714,
        "es20PerGross": 0.8280000000000002
      },
      "matched": {
        "mean": -8.326672684688674e-17,
        "sd": 0.5091168824543142,
        "es20": 0.552,
        "es05": 0.6666666666666667,
        "pLoss": 0.48400000000000015,
        "pDeployedLoss": 0.06400000000000002,
        "pReferenceLoss": 0,
        "maxLoss": 0.6666666666666667,
        "sdPerGross": 0.7636753236814712,
        "es20PerGross": 0.828
      }
    },
    {
      "q": 0.2,
      "singles": {
        "mean": 0,
        "sd": 0.5796550698475775,
        "es20": 0.8448000000000001,
        "es05": 1,
        "pLoss": 0.4672000000000001,
        "pDeployedLoss": 0.13120000000000004,
        "pReferenceLoss": 0.13120000000000004,
        "maxLoss": 1,
        "sdPerGross": 0.5796550698475775,
        "es20PerGross": 0.8448000000000001
      },
      "mix": {
        "mean": 0.07200000000000015,
        "sd": 0.8788720043328268,
        "es20": 0.9223999999999997,
        "es05": 0.9999999999999999,
        "pLoss": 0.4672000000000001,
        "pDeployedLoss": 0.13120000000000004,
        "pReferenceLoss": 0.13120000000000004,
        "maxLoss": 0.9999999999999999,
        "sdPerGross": 0.8788720043328269,
        "es20PerGross": 0.9223999999999998
      },
      "matched": {
        "mean": 0.04799999999999989,
        "sd": 0.5859146695552179,
        "es20": 0.6149333333333333,
        "es05": 0.6666666666666667,
        "pLoss": 0.4672000000000001,
        "pDeployedLoss": 0.13120000000000004,
        "pReferenceLoss": 0,
        "maxLoss": 0.6666666666666667,
        "sdPerGross": 0.8788720043328268,
        "es20PerGross": 0.9223999999999999
      }
    },
    {
      "q": 1,
      "singles": {
        "mean": 0,
        "sd": 0.8485281374238571,
        "es20": 1,
        "es05": 1,
        "pLoss": 0.4,
        "pDeployedLoss": 0.4,
        "pReferenceLoss": 0.4,
        "maxLoss": 1,
        "sdPerGross": 0.8485281374238571,
        "es20PerGross": 1
      },
      "mix": {
        "mean": 0.36000000000000004,
        "sd": 1.193984924527944,
        "es20": 0.9999999999999999,
        "es05": 0.9999999999999999,
        "pLoss": 0.4,
        "pDeployedLoss": 0.4,
        "pReferenceLoss": 0.4,
        "maxLoss": 0.9999999999999999,
        "sdPerGross": 1.1939849245279441,
        "es20PerGross": 1
      },
      "matched": {
        "mean": 0.24,
        "sd": 0.795989949685296,
        "es20": 0.6666666666666667,
        "es05": 0.6666666666666667,
        "pLoss": 0.4,
        "pDeployedLoss": 0.4,
        "pReferenceLoss": 0,
        "maxLoss": 0.6666666666666667,
        "sdPerGross": 1.193984924527944,
        "es20PerGross": 1
      }
    }
  ]
}

Interpretation: exact incident match leaves 1/3 of reference capital unallocated. Equal-gross comparison retains earlier risk difference; incident match changes reference-capital SD and ES but not per-deployed-capital measures or loss frequency. Complete deployed loss is not the same as loss of entire reference capital. No sampling error for stipulated distribution; real joint distribution, pricing, serial dependence and capital constraints unknown. Do not infer economic superiority. This adds 13 standalone structural assertions, not new empirical observations or additional unified regression cases. Existing 158+9 not rerun.

## Reproduction
Run the following dependency-free JS with Node.js.
```js
function exposureResearch(){
  const games=[0,1,2],p=[.5,.1,.4],price=1.8,eps=1e-10;
  const singles=games.map(g=>({legs:[g],w:1/3}));
  const mix=[...games.map(g=>({legs:[g],w:1/6})),...[ [0,1],[0,2],[1,2] ].map(legs=>({legs,w:1/6}))];
  const matched=mix.map(t=>({...t,w:t.w*2/3}));
  function exposure(t){const gross=t.reduce((a,x)=>a+x.w,0);return {gross,reserve:1-gross,incident:games.map(g=>t.filter(x=>x.legs.includes(g)).reduce((a,x)=>a+x.w,0)),excess:t.reduce((a,x)=>a+(x.legs.length-1)*x.w,0)}}
  function payoff(t,s){return t.reduce((a,x)=>a+x.w*(x.legs.some(g=>s[g]===2)?-1:price**x.legs.filter(g=>s[g]===0).length-1),0)}
  function scenarios(q){return games.flatMap(a=>games.flatMap(b=>games.map(c=>({s:[a,b,c],p:(1-q)*p[a]*p[b]*p[c]+(a===b&&b===c?q*p[a]:0)}))))}
  function es(rows,alpha){let left=alpha,total=0;for(const x of [...rows].sort((a,b)=>a.r-b.r)){const z=Math.min(left,x.p);total+=z*x.r;left-=z;if(left<eps)break}return -total/alpha}
  function summary(t,q){const gross=exposure(t).gross,rows=scenarios(q).map(x=>({p:x.p,r:payoff(t,x.s)})),mean=rows.reduce((a,x)=>a+x.p*x.r,0),variance=rows.reduce((a,x)=>a+x.p*(x.r-mean)**2,0);return {mean,sd:Math.sqrt(variance),es20:es(rows,.2),es05:es(rows,.05),pLoss:rows.filter(x=>x.r< -eps).reduce((a,x)=>a+x.p,0),pDeployedLoss:rows.filter(x=>Math.abs(x.r+gross)<eps).reduce((a,x)=>a+x.p,0),pReferenceLoss:rows.filter(x=>Math.abs(x.r+1)<eps).reduce((a,x)=>a+x.p,0),maxLoss:-Math.min(...rows.filter(x=>x.p>0).map(x=>x.r)),sdPerGross:Math.sqrt(variance)/gross,es20PerGross:es(rows,.2)/gross}}
  const tests=[];function test(n,ok){if(!ok)throw Error(n);tests.push(n)}
  const close=(a,b)=>Math.abs(a-b)<eps;
  const policies={singles,mix,matched};
  const exp=Object.fromEntries(Object.entries(policies).map(([k,v])=>[k,exposure(v)]));
  test("gross and reserve reconcile",Object.values(exp).every(x=>close(x.gross+x.reserve,1)));
  test("incident identity",Object.values(exp).every(x=>close(x.incident.reduce((a,b)=>a+b,0)-x.gross,x.excess)));
  test("equal gross cannot equal incident here",close(exp.singles.gross,exp.mix.gross)&&exp.mix.incident.every((x,i)=>x>exp.singles.incident[i]));
  test("matched per-game incident",exp.matched.incident.every((x,i)=>close(x,exp.singles.incident[i])));
  test("gross differs at exact incident match",close(exp.matched.gross,2/3));
  test("mixture probabilities normalized", [0,.2,1].every(q=>close(scenarios(q).reduce((a,x)=>a+x.p,0),1)));
  test("same marginal probabilities across mixtures",[0,.2,1].every(q=>games.every(g=>games.every(k=>close(scenarios(q).filter(x=>x.s[g]===k).reduce((a,x)=>a+x.p,0),p[k])))));
  test("independent expectation zero",Object.values(policies).every(x=>close(summary(x,0).mean,0)));
  test("prior equal gross variance and ES reproduce",close(summary(singles,0).sd**2,.24)&&close(summary(mix,0).sd**2,.5832)&&close(summary(mix,0).es20,.828));
  test("risk homogeneity", [0,.2,1].every(q=>["mean","sd","es20","es05","maxLoss"].every(k=>close(summary(matched,q)[k],summary(mix,q)[k]*2/3))));
  test("per gross risk invariant to scaling", [0,.2,1].every(q=>["sdPerGross","es20PerGross"].every(k=>close(summary(matched,q)[k],summary(mix,q)[k]))));
  test("deployed loss distinct from full reference loss", [0,.2,1].every(q=>summary(matched,q).pDeployedLoss>0&&close(summary(matched,q).pReferenceLoss,0)));
  test("loss frequency invariant under positive scaling",[0,.2,1].every(q=>close(summary(matched,q).pLoss,summary(mix,q).pLoss)));
  const results=[0,.2,1].map(q=>({q,...Object.fromEntries(Object.entries(policies).map(([k,v])=>[k,summary(v,q)]))}));
  return {tests,exp,results};
}
console.log(JSON.stringify(exposureResearch(),null,2));
```

## E1/E2 evidence and plan
Targeted library searches for original independently timestamped manifests and original combined-offer receipts returned previously inspected November 10 quote addendum/retrospective overlay, November 8 prospective report, unverified November 29 NHL workbook and other unrelated records. No new qualifying evidence in returned search results, not exhaustive. No private records copied. Prior 941 candidate predictions, 939 joins, 498 storage corroborated, zero independently authenticated predictions or combined offers unchanged. Prior NCAABB V4/V5 and NBA R3/R4 classifications unchanged. E1 partial, E2 blocked, E3 advanced draft (eligible pilot absent), E4 partial advanced with structural comparison, E5 pending. V1,V2,V3,V4.1,V4.2a,V4.2c,V4.2d complete; V4.2b,V4.3,V4.5–8 partial; V4.4,V4.9 blocked; V4.10 pending. 7/16 complete. Next: E4/V4.8 separate sequential capital drawdown from single-slate risk, only if genuinely new; otherwise prioritize E1/E2 actual evidence custody and E5 evidence sufficiency. No production or champion changes, promotion, actual wagers, or private account records. New CI pending.