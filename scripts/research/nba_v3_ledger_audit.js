function parseCSV(text) {
 let rows=[], row=[], field="", quoted=false;
 for(let i=0;i<text.length;i++){
  const ch=text[i];
  if(quoted){if(ch==='"'){if(text[i+1]==='"'){field+='"';i++;}else quoted=false;}else field+=ch;}
  else if(ch==='"'){if(field!=="")throw new Error("quote inside field");quoted=true;}
  else if(ch===','){row.push(field);field="";}
  else if(ch==='\n'){row.push(field.replace(/\r$/,""));rows.push(row);row=[];field="";}
  else field+=ch;
 }
 if(quoted)throw new Error("unterminated quote");
 if(field!==""||row.length){row.push(field.replace(/\r$/,""));rows.push(row);}
 if(!rows.length)throw new Error("empty csv");
 const header=rows.shift();if(new Set(header).size!==header.length)throw new Error("duplicate columns");
 return rows.filter(r=>r.some(v=>v!=="")).map(r=>{if(r.length!==header.length)throw new Error("ragged csv");return Object.fromEntries(header.map((k,i)=>[k,r[i]]));});
}

function ledgerMetrics(records) {
  const decisive = records.filter(r=>r.Outcome!=="P");
  if (!decisive.length) throw new Error("empty decisive population");
  let brier=0,logloss=0,mean=0,wins=0;
  const bins=Array.from({length:10},(_,i)=>({lower:i/10,n:0,p:0,wins:0}));
  const values=[];
  for(const r of decisive){
    const p=Number(r.Broad_Conditional_P),y=r.Outcome==="W"?1:r.Outcome==="L"?0:NaN;
    if(!(p>0&&p<1&&Number.isFinite(y)))throw new Error("invalid outcome/probability");
    brier+=(p-y)**2;logloss-=Math.log(y?p:1-p);mean+=p;wins+=y;values.push(p);
    const bin=bins[Math.min(9,Math.floor(p*10))];bin.n++;bin.p+=p;bin.wins+=y;
  }
  const n=decisive.length,average=mean/n;
  const populated=bins.filter(b=>b.n).map(b=>({lower:b.lower,n:b.n,p:b.p/b.n,observed:b.wins/b.n}));
  return {n,pushes:records.length-n,brier:brier/n,logloss:logloss/n,
    mean_p:average,observed:wins/n,bias:average-wins/n,
    probability_sd:Math.sqrt(values.reduce((s,p)=>s+(p-average)**2,0)/n),
    p_min:Math.min(...values),p_max:Math.max(...values),
    ece:populated.reduce((s,b)=>s+b.n*Math.abs(b.p-b.observed),0)/n,bins:populated};
}

function reconcileV3Ledger(csv,cfg){
  const rows=parseCSV(csv),seen=new Set(),games=new Set(),counts={},dates=[];
  if(rows.length!==8439)throw new Error("ledger population changed");
  let spreadParity=0,totalParity=0,mlResidual=0,edgeParity=0;
  for(const r of rows){
    const key=r.Game_Key+"|"+r.Market;if(seen.has(key))throw new Error("duplicate game/market");
    seen.add(key);games.add(r.Game_Key);dates.push(r.Date);
    if(!["Spread","Total_Under","Moneyline_Home"].includes(r.Market)||!["W","L","P"].includes(r.Outcome)||
       !["True","False"].includes(r.Holdout))throw new Error("unknown schema");
    if((r.Season==="2024/2025")!==(r.Holdout==="True"))throw new Error("holdout inconsistency");
    const p=+r.Broad_Conditional_P,push=+r.Push_P,edge=+r.Edge,forecast=+r.Structural_Forecast;
    if(!(p>0&&p<1&&push>=0&&push<=1&&Number.isFinite(edge)&&Number.isFinite(forecast)))throw new Error("invalid numeric");
    if(r.Market==="Moneyline_Home"){
      if(r.Market_Line!==""||push!==0||r.Outcome==="P")throw new Error("unexpected ML schema");
      mlResidual=Math.max(mlResidual,Math.abs(forecast-edge-p));
    }else{
      if(r.Market_Line.trim()===""||!Number.isFinite(+r.Market_Line))throw new Error("missing line");
      const difference=r.Market==="Spread"?forecast-Number(r.Market_Line):Number(r.Market_Line)-forecast;
      edgeParity=Math.max(edgeParity,Math.abs(edge-difference));
      const z=edge/10, linear=r.Market==="Spread"?cfg.broad_scoring.spread.beta*z:
        cfg.broad_scoring.total.beta1*z+cfg.broad_scoring.total.beta3*z**3;
      const predicted=1/(1+Math.exp(-linear));
      if(r.Market==="Spread")spreadParity=Math.max(spreadParity,Math.abs(predicted-p));
      else totalParity=Math.max(totalParity,Math.abs(predicted-p));
    }
    counts[r.Market]=(counts[r.Market]||0)+1;
  }
  const groups={};
  let metricComparisons=0,maxMetricGap=0;
  for(const [market,configKey] of [["Spread","spread"],["Total_Under","total"],["Moneyline_Home","moneyline"]]){
    for(const holdout of [false,true]){
      const group=rows.filter(r=>r.Market===market&&r.Holdout===(holdout?"True":"False"));
      const actual=ledgerMetrics(group),conf=cfg.broad_scoring[configKey];
      const expected=holdout?conf[configKey==="moneyline"?"holdout_market_metrics":"holdout_metrics"]:
        conf[configKey==="moneyline"?"development_market_metrics":"development_fit_metrics"];
      if(actual.n!==expected.n)throw new Error("declared n differs");
      for(const key of ["brier","logloss"]){
        const gap=Math.abs(actual[key]-expected[key]);
        if(gap>1e-12)throw new Error("metric mismatch");
        maxMetricGap=Math.max(maxMetricGap,gap);metricComparisons++;
      }
      groups[market+"|"+(holdout?"reserved_validation":"development_fit")]=actual;
    }
  }
  if(Math.max(spreadParity,totalParity,mlResidual,edgeParity)>1e-12)throw new Error("formula inconsistency");
  dates.sort();
  return {rows:rows.length,unique_games:games.size,duplicates:rows.length-seen.size,
    first_date:dates[0],last_date:dates.at(-1),counts,groups,metric_comparisons:metricComparisons,
    max_metric_gap:maxMetricGap,parity:{spread:spreadParity,total:totalParity,ml_residual:mlResidual,edge:edgeParity},
    nested_predictions_available:false,new_prospective_validation:0};
}

function ledgerControls(){
  let n=0;const check=x=>{if(!x)throw new Error("ledger control failed");n++;};
  const fixture=[{Outcome:"L",Broad_Conditional_P:".2"},{Outcome:"W",Broad_Conditional_P:".8"},
                 {Outcome:"P",Broad_Conditional_P:".5"}];
  const result=ledgerMetrics(fixture);
  check(result.n===2&&result.pushes===1);
  check(Math.abs(result.brier-.04)<1e-12);
  check(Math.abs(result.logloss+Math.log(.8))<1e-12);
  check(Math.abs(result.ece-.2)<1e-12);
  check(result.mean_p===.5&&result.observed===.5);
  const parsed=parseCSV('a,b\n"two,parts","a""b"\n');
  check(parsed[0].a==="two,parts"&&parsed[0].b==='a"b');
  for(const data of ['a,b\n"missing,quote\n','a,a\n1,2\n','a,b\n1\n']){
    try{parseCSV(data);}catch{n++;continue;}throw new Error("bad CSV accepted");
  }
  for(const p of ["NaN","0","1"]){
    try{ledgerMetrics([{Outcome:"W",Broad_Conditional_P:p}]);}catch{n++;continue;}
    throw new Error("invalid p accepted");
  }
  return n;
}
export {reconcileV3Ledger,ledgerMetrics,ledgerControls};
