// Research-only deterministic synthetic fixture; no observed prices, real wagers, or model fitting.
function research(){
  const close=(a,b)=>Math.abs(a-b)<1e-10;
  const check=(ok,msg)=>{if(!ok)throw Error(msg)};
  const p=[.5,.1,.4], odds=1.8, games=["A","B","C"];
  const singles=games.map(g=>({legs:[g],weight:1/3}));
  const mixed=[...games.map(g=>({legs:[g],weight:1/6})),...["AB","AC","BC"].map(s=>({legs:s.split(""),weight:1/6}))];
  function exposure(tickets){
    const fractional=Object.fromEntries(games.map(g=>[g,0])), incident={...fractional};let gross=0;const seen=new Set();
    for(const {legs,weight} of tickets){
      check(Number.isFinite(weight)&&weight>0,"invalid weight");
      check(legs.length>=1&&legs.every(g=>games.includes(g))&&new Set(legs).size===legs.length,"invalid legs");
      const key=[...legs].sort().join("");check(!seen.has(key),"duplicate combination");seen.add(key);
      gross+=weight;for(const g of legs){fractional[g]+=weight/legs.length;incident[g]+=weight;}
    }
    return {gross,fractional,incident};
  }
  function settle(legs,state){
    const outcomes=legs.map(g=>state[games.indexOf(g)]);
    check(outcomes.every(x=>[0,1,2].includes(x)),"invalid outcome");
    if(outcomes.includes(2))return -1;
    return odds**outcomes.filter(x=>x===0).length-1;
  }
  const net=(tickets,state)=>tickets.reduce((sum,t)=>sum+t.weight*settle(t.legs,state),0);
  function scenarios(q){
    check(Number.isFinite(q)&&q>=0&&q<=1,"invalid mixture");
    const rows=[];for(let a=0;a<3;a++)for(let b=0;b<3;b++)for(let c=0;c<3;c++){
      rows.push({state:[a,b,c],prob:(1-q)*p[a]*p[b]*p[c]+(a===b&&b===c?q*p[a]:0)});
    }return rows;
  }
  function summarize(tickets,rows,alpha=.2){
    check(alpha>0&&alpha<=1,"invalid tail");
    check(rows.every(r=>Number.isFinite(r.prob)&&r.prob>=0)&&close(rows.reduce((s,r)=>s+r.prob,0),1),"invalid probability");
    const v=rows.map(r=>({prob:r.prob,ret:net(tickets,r.state)}));
    const mean=v.reduce((s,r)=>s+r.prob*r.ret,0);
    const variance=v.reduce((s,r)=>s+r.prob*(r.ret-mean)**2,0);
    let remain=alpha,tail=0;for(const r of [...v].sort((a,b)=>a.ret-b.ret)){
      const take=Math.min(remain,r.prob);tail+=take*r.ret;remain-=take;if(remain<=1e-12)break;
    }
    return {mean,variance,sd:Math.sqrt(variance),pLoss:v.filter(r=>r.ret < -1e-12).reduce((s,r)=>s+r.prob,0),pTotalLoss:v.filter(r=>close(r.ret,-1)).reduce((s,r)=>s+r.prob,0),esLoss:-tail/alpha};
  }
  function drawdown(tickets,states){
    let value=0,peak=0,max=0;for(const state of states){value+=net(tickets,state);peak=Math.max(peak,value);max=Math.max(max,peak-value);}return {ending:value,maxDrawdown:max};
  }
  const cases=[];function test(name,fn){fn();cases.push(name)}
  function reject(fn){let threw=false;try{fn()}catch(e){threw=true}check(threw,"expected rejection")}
  test("equal gross exposure",()=>check(close(exposure(singles).gross,1)&&close(exposure(mixed).gross,1),"gross"));
  test("equal fractional game exposure",()=>check(games.every(g=>close(exposure(singles).fractional[g],1/3)&&close(exposure(mixed).fractional[g],1/3)),"fractional"));
  test("incident exposure not equal",()=>check(games.every(g=>close(exposure(mixed).incident[g],.5)&&close(exposure(singles).incident[g],1/3)),"incident"));
  test("duplicate combination rejected",()=>reject(()=>exposure([{legs:["A","B"],weight:.5},{legs:["B","A"],weight:.5}])));
  test("same game duplicate rejected",()=>reject(()=>exposure([{legs:["A","A"],weight:1}])));
  test("negative exposure rejected",()=>reject(()=>exposure([{legs:["A"],weight:-1}])));
  test("all push refund",()=>check(close(settle(["A","B"],[1,1,2]),0),"push"));
  test("push reduces to single",()=>check(close(settle(["A","B"],[0,1,2]),.8),"partial"));
  test("loss dominates push",()=>check(close(settle(["A","B"],[1,2,0]),-1),"loss"));
  test("all win synthetic product",()=>check(close(settle(["A","B"],[0,0,2]),2.24),"win"));
  test("mixture probability normalization and marginals",()=>{for(const q of [0,.2,1]){const rows=scenarios(q);check(close(rows.reduce((s,r)=>s+r.prob,0),1),"norm");for(let g=0;g<3;g++)for(let k=0;k<3;k++)check(close(rows.filter(r=>r.state[g]===k).reduce((s,r)=>s+r.prob,0),p[k]),"marginal")}});
  test("independent fair-price mean",()=>check(close(summarize(singles,scenarios(0)).mean,0)&&close(summarize(mixed,scenarios(0)).mean,0),"mean"));
  test("common-rank mixture changes joint payoff only",()=>check(close(summarize(singles,scenarios(.2)).mean,0)&&close(summarize(mixed,scenarios(.2)).mean,.072),"mixture"));
  test("complete loss probability",()=>check(close(summarize(singles,scenarios(.2)).pTotalLoss,.8*.4**3+.2*.4),"loss prob"));
  test("expected shortfall fractional mass",()=>{const r=summarize([{legs:["A"],weight:1}], [{state:[2,0,0],prob:.1},{state:[1,0,0],prob:.3},{state:[0,0,0],prob:.6}],.2);check(close(r.esLoss,.5),"ES")});
  test("invalid scenario mass rejected",()=>reject(()=>summarize(singles,[{state:[0,0,0],prob:.2}])));
  test("invalid dependence rejected",()=>reject(()=>scenarios(1.1)));
  test("ordered drawdown includes initial peak",()=>check(close(drawdown(singles,[[2,2,2],[2,2,2],[0,0,0]]).maxDrawdown,2),"drawdown"));
  const result={fixture:{games,p,syntheticDecimalPrice:odds,policies:{singles,mixed},tailMass:.2,drawdownPath:[[2,2,2],[0,0,0],[2,2,2],[1,1,1]]},exposure:{singles:exposure(singles),mixed:exposure(mixed)},results:[0,.2,1].map(q=>({q,singles:summarize(singles,scenarios(q)),mixed:summarize(mixed,scenarios(q))})),drawdown:{singles:drawdown(singles,[[2,2,2],[0,0,0],[2,2,2],[1,1,1]]),mixed:drawdown(mixed,[[2,2,2],[0,0,0],[2,2,2],[1,1,1]])},tests:cases};
  return result;
}
console.log(JSON.stringify(research(), null, 2));
