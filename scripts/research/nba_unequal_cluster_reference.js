/* Exhaustive finite reference for the predeclared synthetic unequal-week test. */
"use strict";
const BLOCKS=[{delta:-2,n:1},{delta:2,n:2},{delta:0,n:3},{delta:-2,n:4}];
function requireValue(ok,message){if(!ok)throw new Error(message);}
function quantile(values,q){
  const sorted=[...values].sort((a,b)=>a-b),position=(sorted.length-1)*q,lo=Math.floor(position),hi=Math.min(lo+1,sorted.length-1);
  return sorted[lo]+(sorted[hi]-sorted[lo])*(position-lo);
}
function reference(blocks=BLOCKS){
  requireValue(Array.isArray(blocks)&&blocks.length===4,"four blocks");
  for(const b of blocks)requireValue(Number.isFinite(b.delta)&&Number.isInteger(b.n)&&b.n>0,"finite delta and positive integer game count");
  const weighted=[],equalWeek=[];
  for(let a=0;a<4;a++)for(let b=0;b<4;b++)for(let c=0;c<4;c++)for(let d=0;d<4;d++){
    const selected=[blocks[a],blocks[b],blocks[c],blocks[d]];
    weighted.push(selected.reduce((s,x)=>s+x.delta*x.n,0)/selected.reduce((s,x)=>s+x.n,0));
    equalWeek.push(selected.reduce((s,x)=>s+x.delta,0)/4);
  }
  return {classification:"SYNTHETIC_EXHAUSTIVE_REFERENCE",blocks,
    original_game_count:blocks.reduce((s,x)=>s+x.n,0),
    original_game_weighted_delta:blocks.reduce((s,x)=>s+x.delta*x.n,0)/blocks.reduce((s,x)=>s+x.n,0),
    original_equal_week_mean:blocks.reduce((s,x)=>s+x.delta,0)/4,
    equally_likely_ordered_resamples:weighted.length,
    weighted_interval:[quantile(weighted,.025),quantile(weighted,.975)],
    incorrect_equal_week_interval:[quantile(equalWeek,.025),quantile(equalWeek,.975)],
    seeded_python_evaluator_result:"UNVERIFIED",
    real_games:0,target_outcomes_read:0,
    limitation:"Exhaustive fixture reference only. Actual protocol remains 3000 seeded paired cluster draws; this does not execute or certify the Python evaluator."};
}
function runTests(){
  let n=0;const before=JSON.stringify(BLOCKS),r=reference();
  requireValue(r.equally_likely_ordered_resamples===256,"enumeration count");n++;
  requireValue(r.original_game_count===10&&Math.abs(r.original_game_weighted_delta+.6)<1e-12,"game-weighted point");n++;
  requireValue(r.original_equal_week_mean===-.5,"equal-week point");n++;
  requireValue(r.weighted_interval[0]===-2&&Math.abs(r.weighted_interval[1]-4/3)<1e-12,"weighted interval oracle");n++;
  requireValue(r.incorrect_equal_week_interval[0]===-2&&r.incorrect_equal_week_interval[1]===1,"incorrect weighting detection");n++;
  const reversed=reference([...BLOCKS].reverse());
  requireValue(JSON.stringify(reversed.weighted_interval)===JSON.stringify(r.weighted_interval),"block order invariance");n++;
  const same=reference(BLOCKS.map(x=>({...x,delta:-2})));
  requireValue(same.weighted_interval.every(x=>x===-2),"constant paired difference");n++;
  for(const bad of ([{delta:NaN,n:1},...BLOCKS.slice(1)],[{delta:1,n:0},...BLOCKS.slice(1)],BLOCKS.slice(1))){
    let rejected=false;try{reference(bad);}catch(_){rejected=true;}
    requireValue(rejected,"invalid block accepted");n++;
  }
  requireValue(before===JSON.stringify(BLOCKS),"input mutation");n++;
  return {check_groups_passed:n,real_games:0,target_outcomes_read:0,python_evaluator_credit:0};
}
if(typeof module!=="undefined")module.exports={reference,runTests};
