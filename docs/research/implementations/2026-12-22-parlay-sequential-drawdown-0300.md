# Parlay research — 2026-12-22 03:00 CT
Night beginning December 21. E1–E5 plan unchanged: e5cfd4bbc81416621e61a530e71615870d6c6786. Incoming HEAD a55aa3ec4ac2a69344b2864b0a754122c9ada2e0, PR #95 open draft, 55 commits/57 paths. Original PR #31 closed unmerged. Incoming CI both successful: https://github.com/jbergmann56/sports-betting/actions/runs/51006938002 and https://github.com/jbergmann56/sports-betting/actions/runs/51006938012.

## E4 / V4.8 — sequential drawdown versus single-date loss
Hypothesis: identical single-date distributions need not imply identical multi-date drawdown distributions. Prior report docs/research/implementations/2026-12-22-parlay-incident-match-0200.md used three synthetic distinct games (27 W/P/L states, probabilities .5/.1/.4, illustrative decimal factor 1.8), singles and mixed equal-gross and equal-full-incident portfolios. Here retain the within-date independent state probabilities, with the prior three portfolio structures in order singles, equal-gross mixed, equal-incident mixed. For a purely illustrative normalized capital process use a common 0.1 multiplier on the prior fixture payoffs, no optimization or live allocation recommendation. Four synthetic dates, 27^4=531441 exact paths per temporal scenario. A stationary Markov refresh mixture P(i,j)=(1-rho)*pi(j)+rho*1(i=j), with rho in {0,.3,.6}, preserves all single-date marginals while changing temporal persistence. The rho parameter is a hypothetical state-repetition parameter, not estimated from sports data. Wealth is compounded and the initial wealth of 1 is included as the first peak; maximum drawdown (MDD) is max_t(1-W_t/max_{s<=t}W_s). This excludes intradate marks, withdrawals, actual capital constraints, payouts beyond fixture settlement, and model/price variation. Worst 20% one-date ES uses fractional mass at the boundary. No Monte Carlo error, only floating-point rounding and scenario/model uncertainty. The 1,594,323 enumerated paths are not observations; real eligible dates, predictions and combined prices accessed: 0. No feature cutoff or quote time applies. No actual cash P&L. Settlement reference freshly checked December 22: https://www.bovada.lv/help/sports-faq/parlay-betting (push/no action reduces active standard parlay legs; all removed refunds). Product factors here are explicitly synthetic, not observed or verified repricing. SGPs and bonuses excluded.

## Executed results
Portfolio arrays in order singles, equal-gross mixed, equal-incident mixed. All figures normalized to common current reference wealth; 16 standalone assertions passed, not added to the prior unified 158+9 suite; repeated execution to record report counts once.
```json
{
  "tests": [
    "same terminal wealth can conceal different drawdown",
    "single date fair means",
    "single-date expected shortfall matches prior fixture after scaling",
    "transition stochastic 0",
    "stationary marginal 0",
    "path mass 0",
    "drawdown bounds 0",
    "independent compounded expectation",
    "transition stochastic 0.3",
    "stationary marginal 0.3",
    "path mass 0.3",
    "drawdown bounds 0.3",
    "transition stochastic 0.6",
    "stationary marginal 0.6",
    "path mass 0.6",
    "drawdown bounds 0.6"
  ],
  "dailyES": [
    0.0656,
    0.0828,
    0.055200000000000006
  ],
  "rows": [
    {
      "rho": 0,
      "mass": 1.0000000000025846,
      "n": 531441,
      "metrics": [
        {
          "meanTerminal": -7.0011008505865314e-15,
          "meanMDD": 0.07298041912902072,
          "pMDD10": 0.3280632924160235,
          "pMDD15": 0.08365902848000648,
          "pTerminalLoss": 0.5273452816635915,
          "pDrawdownNotTerminalLoss": 0.029952800000000283
        },
        {
          "meanTerminal": 1.0654954498453932e-14,
          "meanMDD": 0.10803177912684957,
          "pMDD10": 0.5176448127992026,
          "pMDD15": 0.2517387607040868,
          "pTerminalLoss": 0.5436379696634837,
          "pDrawdownNotTerminalLoss": 0.08669648000000417
        },
        {
          "meanTerminal": 9.668457576434211e-15,
          "meanMDD": 0.07298257028529566,
          "pMDD10": 0.25245097318408055,
          "pMDD15": 0.05893214207999671,
          "pTerminalLoss": 0.5311315264634668,
          "pDrawdownNotTerminalLoss": 0.005390399999999994
        }
      ]
    },
    {
      "rho": 0.3,
      "mass": 1.000000000000273,
      "n": 531441,
      "metrics": [
        {
          "meanTerminal": 0.002653790399956261,
          "meanMDD": 0.07504227393965408,
          "pMDD10": 0.33509291166658484,
          "pMDD15": 0.13909250584065658,
          "pTerminalLoss": 0.5113960531147044,
          "pDrawdownNotTerminalLoss": 0.024573424399999415
        },
        {
          "meanTerminal": 0.006535271810547175,
          "meanMDD": 0.11097495886789187,
          "pMDD10": 0.5144296576384251,
          "pMDD15": 0.2984636666654578,
          "pTerminalLoss": 0.5534168662986886,
          "pDrawdownNotTerminalLoss": 0.07533404983998646
        },
        {
          "meanTerminal": 0.0028923827204778416,
          "meanMDD": 0.0753435997443602,
          "pMDD10": 0.298961971546077,
          "pMDD15": 0.1089840814694478,
          "pTerminalLoss": 0.5471944422810949,
          "pDrawdownNotTerminalLoss": 0.008280938399999941
        }
      ]
    },
    {
      "rho": 0.6,
      "mass": 0.9999999999966002,
      "n": 531441,
      "metrics": [
        {
          "meanTerminal": 0.006551769600003132,
          "meanMDD": 0.0758582815551172,
          "pMDD10": 0.3488129861386283,
          "pMDD15": 0.20936529231872497,
          "pTerminalLoss": 0.498230203498565,
          "pDrawdownNotTerminalLoss": 0.015122931199999865
        },
        {
          "meanTerminal": 0.016348024164112112,
          "meanMDD": 0.1119989993813649,
          "pMDD10": 0.47597377208316566,
          "pMDD15": 0.33623483447699054,
          "pTerminalLoss": 0.5445503371305103,
          "pDrawdownNotTerminalLoss": 0.05091122431998456
        },
        {
          "meanTerminal": 0.007205435437067422,
          "meanMDD": 0.07652911325817459,
          "pMDD10": 0.33644630407570925,
          "pMDD15": 0.1879318639411059,
          "pTerminalLoss": 0.5417471727657052,
          "pDrawdownNotTerminalLoss": 0.008166067199999894
        }
      ]
    }
  ],
  "orderCounterexample": [
    {
      "w": 0.9801000000000002,
      "dd": 0.10899999999999987
    },
    {
      "w": 0.9801000000000002,
      "dd": 0.18999999999999995
    }
  ]
}
```
Interpretation: one-date expected shortfall is unchanged with temporal persistence; probability of >=15% maximum drawdown rises in all three scenarios as rho increases. At rho=0 mean max drawdown is almost identical for singles and incident-matched mixed in this fixture, yet the full distributions differ. Even with identical terminal wealth, alternate paths can have different drawdown. Positive persistence changes expected compounded wealth through cross-products despite zero unconditional one-date means; do not interpret this as estimated economic return. No portfolio recommendation or empirical conclusion follows. Future empirical drawdown requires chronological non-overlapping settlement/valuation rules, synchronized observations, initial reference capital, external flows, exposure conventions and a precommitted horizon; do not reorder by favorable result or conflate drawdown with expected shortfall.

## Reproduction
Copy the dependency-free code to a JS file and run Node.js.
```js
function experiment(){
 const p=[.5,.1,.4], price=1.8, scale=.1, horizon=4, eps=1e-10, games=[0,1,2];
 const states=games.flatMap(a=>games.flatMap(b=>games.map(c=>[a,b,c])));
 const prob=states.map(s=>s.reduce((x,k)=>x*p[k],1));
 const single=games.map(g=>({legs:[g],w:1/3}));
 const mixed=[...games.map(g=>({legs:[g],w:1/6})),...[[0,1],[0,2],[1,2]].map(legs=>({legs,w:1/6}))];
 const portfolios=[single,mixed,mixed.map(t=>({...t,w:t.w*2/3}))];
 const returns=portfolios.map(ts=>states.map(s=>ts.reduce((a,t)=>a+t.w*(t.legs.some(g=>s[g]===2)?-1:price**t.legs.filter(g=>s[g]===0).length-1),0)));
 const tests=[]; function test(n,v){if(!v)throw Error(n);tests.push(n)}; const close=(a,b)=>Math.abs(a-b)<eps;
 const es=(r,alpha)=>{let rem=alpha,v=0;for(const [x,w] of [...r].sort((a,b)=>a[0]-b[0])){const k=Math.min(rem,w);v+=k*x;rem-=k;if(rem<eps)break}return -v/alpha};
 const path=(rs)=>{let w=1,peak=1,dd=0;for(const r of rs){w*=1+r;peak=Math.max(peak,w);dd=Math.max(dd,1-w/peak)}return {w,dd}};
 test("same terminal wealth can conceal different drawdown",close(path([.1,-.1,.1,-.1]).w,path([.1,.1,-.1,-.1]).w)&&path([.1,-.1,.1,-.1]).dd<path([.1,.1,-.1,-.1]).dd);
 test("single date fair means",returns.every(r=>close(r.reduce((a,x,i)=>a+prob[i]*x,0),0)));
 const dailyES=returns.map(r=>es(r.map((x,i)=>[x*scale,prob[i]]),.2));
 test("single-date expected shortfall matches prior fixture after scaling",dailyES.every((x,i)=>close(x,[.0656,.0828,.0552][i])));
 const rows=[];
 for(const rho of [0,.3,.6]){
  const trans=prob.map((_,i)=>prob.map((v,j)=>(1-rho)*v+(i===j?rho:0)));
  test(`transition stochastic ${rho}`,trans.every(r=>close(r.reduce((a,b)=>a+b,0),1)));
  test(`stationary marginal ${rho}`,prob.every((v,j)=>close(v,prob.reduce((a,w,i)=>a+w*trans[i][j],0))));
  const acc=portfolios.map(()=>({meanTerminal:0,meanMDD:0,pMDD10:0,pMDD15:0,pTerminalLoss:0,pDrawdownNotTerminalLoss:0}));
  let mass=0,n=0;
  function walk(indices,w){
   if(indices.length===horizon){mass+=w;n++;returns.forEach((r,k)=>{const z=path(indices.map(i=>scale*r[i])),a=acc[k];a.meanTerminal+=w*(z.w-1);a.meanMDD+=w*z.dd;if(z.dd>=.1-eps)a.pMDD10+=w;if(z.dd>=.15-eps)a.pMDD15+=w;if(z.w<1-eps)a.pTerminalLoss+=w;if(z.dd>=.1-eps&&z.w>=1-eps)a.pDrawdownNotTerminalLoss+=w;});return;}
   for(let j=0;j<states.length;j++)walk([...indices,j],w*(indices.length?trans[indices.at(-1)][j]:prob[j]));
  }
  walk([],1);
  test(`path mass ${rho}`,Math.abs(mass-1)<1e-8&&n===27**horizon);
  test(`drawdown bounds ${rho}`,acc.every(a=>a.meanMDD>=0&&a.meanMDD<=1&&a.pMDD15<=a.pMDD10+eps));
  if(rho===0)test("independent compounded expectation",acc.every(a=>Math.abs(a.meanTerminal)<1e-8));
  rows.push({rho,mass,n,metrics:acc});
 }
 return {tests,dailyES,rows,orderCounterexample:[path([.1,-.1,.1,-.1]),path([.1,.1,-.1,-.1])]};
}
console.log(JSON.stringify(experiment(),null,2));
```

## E1/E2 source check and plan
Targeted Library semantic search this slot for independent timestamp manifests and contemporaneous combined offer receipts returned previously identified November 9 audit, November 10 addendum and retrospective overlay, November 8 prospective report and individual market/model records; no new qualifying source in returned results (not exhaustive). No private data copied to this report. Prior candidate inventory 941 predictions / 939 exact joins / 498 storage corroborated / 0 independently authenticated predictions / 0 authenticated combined offers remains unchanged, not re-audited. NCAABB V4/V5 November 25–26, NBA R3/R4 November 22–23 retain prior feature and quote provenance limitations. No empirical score or dependence fitting. E1 partial, E2 blocked, E3 advanced draft awaiting pilot, E4 partial advanced, E5 pending. V1,V2,V3,V4.1,V4.2a,V4.2c,V4.2d complete; V4.2b,V4.3,V4.5–8 partial; V4.4,V4.9 blocked; V4.10 pending. 7/16 complete. Tonight 54 standalone design assertions (prior 38 plus 16); earlier unified 158+9 unchanged, not rerun. Next E1/E2 focus on actual evidence custody, particularly eligible frozen manifests with independent pregame anchors and original combined receipts; otherwise E5 reconcile evidence gates and avoid redundant synthetic analysis. No production paths touched, champion/model promotion, wagering, or private account records. New CI pending.
