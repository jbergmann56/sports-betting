// Research-only structural join; no source authentication, event identity proof, or betting authorization.
export function auditHistoricalQuote(q, records, maxLagSeconds=120) {
  const canonical = a => JSON.stringify([...a].sort());
  const validList = a => Array.isArray(a) && a.length >= 2 && a.every(s=>typeof s==="string" && s.length>0) && new Set(a).size===a.length;
  const timestamp = s => typeof s==="string" && /Z$/.test(s) ? Date.parse(s) : NaN;
  if (!validList(q.selections) || !Array.isArray(q.source_leg_american_prices) || q.source_leg_american_prices.length!==q.selections.length || !q.source_leg_american_prices.every(s=>typeof s==="string" && /^[+-]\d+$/.test(s)) || !Number.isFinite(maxLagSeconds)||maxLagSeconds<0) throw Error("invalid quote or threshold");
  const matches=records.filter(r=>validList(r.selection_names)&&canonical(r.selection_names)===canonical(q.selections));
  const exact=matches.filter(r=>Array.isArray(r.market_leg_american_prices)&&r.market_leg_american_prices.length===r.selection_names.length&&q.selections.every((s,i)=>q.source_leg_american_prices[i]===r.market_leg_american_prices[r.selection_names.indexOf(s)]));
  const lag= (timestamp(q.observed_at_utc)-timestamp(q.related_frozen_model_snapshot_utc))/1000;
  const snapshotMatches=exact.length===1&&exact[0].source_snapshot_utc===q.related_frozen_model_snapshot_utc;
  return {selectionMatches:matches.length,exactPriceMatches:exact.length,lagSeconds:Number.isFinite(lag)?lag:null,recordedSnapshotMatches:snapshotMatches,withinDiagnosticWindow:Number.isFinite(lag)&&lag>=0&&lag<=maxLagSeconds&&snapshotMatches,classification:"historical_record_only",empiricallyAuthenticated:false};
}

export function selfTest() {
 const q={selections:["A","B"],source_leg_american_prices:["+110","-110"],observed_at_utc:"2020-01-01T00:01:00Z",related_frozen_model_snapshot_utc:"2020-01-01T00:00:00Z"};
 const r={selection_names:["B","A"],market_leg_american_prices:["-110","+110"],source_snapshot_utc:q.related_frozen_model_snapshot_utc};
 const checks=[
 ["order-independent match",()=>auditHistoricalQuote(q,[r]).withinDiagnosticWindow],
 ["price mismatch",()=>auditHistoricalQuote(q,[{...r,market_leg_american_prices:["-120","+110"]}]).exactPriceMatches===0],
 ["duplicate matching records",()=>!auditHistoricalQuote(q,[r,r]).withinDiagnosticWindow],
 ["late quote",()=>!auditHistoricalQuote({...q,observed_at_utc:"2020-01-01T04:00:00Z"},[r]).withinDiagnosticWindow],
 ["negative lag",()=>!auditHistoricalQuote({...q,observed_at_utc:"2019-12-31T23:59:59Z"},[r]).withinDiagnosticWindow],
 ["missing timestamp",()=>auditHistoricalQuote({...q,observed_at_utc:null},[r]).lagSeconds===null],
 ["snapshot mismatch",()=>!auditHistoricalQuote(q,[{...r,source_snapshot_utc:"2020-01-01T00:00:10Z"}]).withinDiagnosticWindow],
 ["never authenticates",()=>auditHistoricalQuote(q,[r]).empiricallyAuthenticated===false],
 ["duplicate selection rejected",()=>{try{auditHistoricalQuote({...q,selections:["A","A"]},[r]);return false}catch{return true}}]
 ];
 return checks.map(([name,fn])=>({name,pass:fn()}));
}

const results=selfTest();
console.log(JSON.stringify(results));
if(results.some(x=>!x.pass)) process.exitCode=1;
