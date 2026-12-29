/* Read-only trace check for the pinned MOD-01 decision and saved aggregate evidence. */
"use strict";
const METRICS={"Home-win Brier":"brier","Home-win log loss":"log_loss","Margin MAE":"margin_mae","Total MAE":"total_mae"};
const SEASONS={"2024/25":"2024/2025","2025/26":"2025/2026"};
const TOLERANCE=0.0000005000001;
function ensure(condition,message){if(!condition)throw new Error(message);}
function audit(decision,aggregate,proofs){
  ensure(typeof decision==="string"&&aggregate&&Array.isArray(proofs),"input shape");
  const lines=decision.split("\n").filter(x=>x.startsWith("| 2024/25 ")||x.startsWith("| 2025/26 "));
  const seen=new Set(),rows=[];
  for(const line of lines){
    const cells=line.split("|").slice(1,-1).map(s=>s.trim());
    const season=SEASONS[cells[0]],metric=METRICS[cells[1]];
    ensure(cells.length===6&&season&&metric,"table schema");
    const label=season+"/"+metric;
    ensure(!seen.has(label),"duplicate metric");seen.add(label);
    const bounds=cells[5].match(/[+-]?\d+\.\d+/g);
    ensure(bounds&&bounds.length===2,"interval schema");
    const reported=cells.slice(2,5).map(Number).concat(bounds.map(Number));
    const expected=aggregate[season]?.estimates?.[metric];
    ensure(Array.isArray(expected)&&expected.length===5,"missing aggregate");
    const diff=reported.map((x,i)=>x-expected[i]);
    ensure(reported.every(Number.isFinite)&&expected.every(Number.isFinite)&&diff.every(x=>Math.abs(x)<=TOLERANCE),"numeric drift");
    rows.push({season,metric,reported,verified_aggregate:expected,max_rounding_difference:Math.max(...diff.map(Math.abs))});
  }
  ensure(rows.length===8&&Object.keys(SEASONS).every(s=>Object.keys(METRICS).every(m=>seen.has(SEASONS[s]+"/"+METRICS[m]))),"missing metric");
  const counts=[];
  for(const [label,season] of Object.entries(SEASONS)){
    const escaped=label;
    const regex=new RegExp(escaped+":\\s*([\\d,]+) source games;\\s*(\\d+) stale opening games excluded;\\s*([\\d,]+) paired games");
    const match=decision.match(regex);
    ensure(match,"population declaration");
    const [source,excluded,paired]=match.slice(1).map(x=>Number(x.replaceAll(",","")));
    ensure(source===aggregate[season].source_games&&paired===aggregate[season].n&&source-paired===excluded,"population drift");
    counts.push({season,source,excluded,paired});
  }
  const total=counts.reduce((n,x)=>n+x.paired,0);
  const declared=decision.match(/Total paired structural replays:\s*([\d,]+) games per release/);
  ensure(declared&&Number(declared[1].replaceAll(",",""))===total,"total population drift");
  ensure(proofs.length===3,"citation proof count");
  for(const p of proofs){
    ensure(p.original_fetch_status===404&&p.old_ref===p.blob_sha&&p.exact_current_match===true,"citation evidence");
    ensure(/^[0-9a-f]{40}$/.test(p.ref)&&p.ref!==p.blob_sha,"commit reference");
    const old="/blob/"+p.old_ref+"/"+p.path;
    ensure(decision.split(old).length===2,"original citation missing or duplicate");
  }
  return {metric_rows_checked:rows.length,numeric_cells_checked:rows.length*5,
    maximum_rounding_difference:Math.max(...rows.map(x=>x.max_rounding_difference)),
    historical_pairs_per_release:total,populations:counts,original_links_failed:3,
    replacement_targets_verified:3,rows,
    new_game_evaluations:0,target_outcomes_read:0,
    limitation:"Checks trace existing aggregate results. It does not rerun cohorts or authenticate training/pregame evidence."};
}
function runTests(decision,aggregate,proofs){
  let passed=0;
  const baseline=audit(decision,aggregate,proofs);passed++;
  const rejects=(d,a=aggregate,p=proofs)=>{try{audit(d,a,p);}catch(_){return true;}return false;};
  const rows=decision.split("\n").filter(x=>x.startsWith("| 2024/25 ")||x.startsWith("| 2025/26 "));
  ensure(rejects(decision.replace("0.210093","0.310093")),"altered point accepted");passed++;
  ensure(rejects(decision+"\n"+rows[0]),"duplicate row accepted");passed++;
  ensure(rejects(decision.replace(rows[0],"")),"missing row accepted");passed++;
  ensure(rejects(decision.replace("-0.006355","-0.106355")),"altered interval accepted");passed++;
  ensure(rejects(decision.replace("1,321 source games","1,322 source games")),"source denominator accepted");passed++;
  ensure(rejects(decision.replace("2,632 games per release","2,633 games per release")),"pair denominator accepted");passed++;
  ensure(rejects(decision.replace("Home-win Brier","Unknown metric")),"unknown metric accepted");passed++;
  const bad=JSON.parse(JSON.stringify(aggregate));delete bad["2024/2025"].estimates.brier;
  ensure(rejects(decision,bad),"missing aggregate accepted");passed++;
  const p=JSON.parse(JSON.stringify(proofs));p[0].exact_current_match=false;
  ensure(rejects(decision,aggregate,p),"unmatched target accepted");passed++;
  const q=JSON.parse(JSON.stringify(proofs));q[0].ref=q[0].blob_sha;
  ensure(rejects(decision,aggregate,q),"blob as commit accepted");passed++;
  ensure(rejects(decision,aggregate,proofs.slice(1)),"missing citation accepted");passed++;
  ensure(JSON.stringify(audit(decision,aggregate,proofs))===JSON.stringify(baseline),"repeat differs");passed++;
  return {check_groups_passed:passed,new_game_evaluations:0,target_outcomes_read:0};
}
if(typeof module!=="undefined")module.exports={audit,runTests};
