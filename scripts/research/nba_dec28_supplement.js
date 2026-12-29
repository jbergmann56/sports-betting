function sha256(bytes){
 const rotr=(x,n)=>(x>>>n)|(x<<(32-n));const primes=[];for(let n=2;primes.length<64;n++){let p=true;for(let d=2;d*d<=n;d++)if(n%d===0){p=false;break;}if(p)primes.push(n);}
 const k=primes.map(p=>(Math.pow(p,1/3)%1*4294967296)|0),h=primes.slice(0,8).map(p=>(Math.sqrt(p)%1*4294967296)|0);
 const m=bytes.slice();const bits=bytes.length*8;m.push(128);while(m.length%64!==56)m.push(0);for(let s=56;s>=0;s-=8)m.push(s>=32?Math.floor(bits/4294967296)>>> (s-32)&255:bits>>>s&255);
 for(let pos=0;pos<m.length;pos+=64){const w=new Array(64);for(let i=0;i<16;i++)w[i]=(m[pos+i*4]<<24)|(m[pos+i*4+1]<<16)|(m[pos+i*4+2]<<8)|m[pos+i*4+3];for(let i=16;i<64;i++){const a=w[i-15],b=w[i-2];w[i]=(w[i-16]+(rotr(a,7)^rotr(a,18)^(a>>>3))+w[i-7]+(rotr(b,17)^rotr(b,19)^(b>>>10)))|0;}
 let[a,b,c,d,e,f,g,z]=h;for(let i=0;i<64;i++){const t1=(z+(rotr(e,6)^rotr(e,11)^rotr(e,25))+((e&f)^(~e&g))+k[i]+w[i])|0;const t2=((rotr(a,2)^rotr(a,13)^rotr(a,22))+((a&b)^(a&c)^(b&c)))|0;z=g;g=f;f=e;e=(d+t1)|0;d=c;c=b;b=a;a=(t1+t2)|0;}[a,b,c,d,e,f,g,z].forEach((v,i)=>h[i]=(h[i]+v)|0);
 }
 return h.map(x=>(x>>>0).toString(16).padStart(8,"0")).join("");
}

const SELECTION_SHA256="335e1bac90865debf3d624cfa22ba65cbb6ad9a6252669408d872d564701c5a8";
const FINALS_SHA256="a9641602f4b1032da7efa57240a6a1819320ba4abb867bd46e6416aa90317537";
function analyze(selectionText,finalEvidenceText){
 const digest=text=>{if([...text].some(c=>c.charCodeAt(0)>127))throw Error("Unsupported serialization");return sha256([...text].map(c=>c.charCodeAt(0)));};
 if(digest(selectionText)!==SELECTION_SHA256||digest(finalEvidenceText)!==FINALS_SHA256)throw Error("Immutable input pin");
 const selection=JSON.parse(selectionText),feed=JSON.parse(finalEvidenceText);
 if(selection.scope!=="FOUR_PENDING_DEC28_RETROSPECTIVE_SUPPLEMENT_ONLY"||feed.source_class!=="NBA_RESULTS_TOOL_FEED_SUPPLEMENT")throw Error("Evidence class");
 const key=r=>[r.slate_date,r.away,r.home].join("|");
 if(selection.records.length!==4||feed.records.length!==4||new Set(selection.records.map(key)).size!==4||new Set(feed.records.map(key)).size!==4)throw Error("Four unique pairs required");
 const rows=selection.records.map(source=>{
  if(source.slate_date!=="2026-12-28")throw Error("No target-window outcomes");
  const finals=feed.records.filter(x=>key(x)===key(source));if(finals.length!==1)throw Error("Unique final");
  const f=finals[0];if(f.status!=="FINAL"||new Date(f.scheduled_tip).getTime()!==new Date(source.scheduled_tip).getTime())throw Error("Final physical schedule");
  if(!Number.isInteger(f.home_score)||!Number.isInteger(f.away_score)||Math.min(f.home_score,f.away_score)<0||f.home_score===f.away_score)throw Error("Final scores");
  for(const label of ["R3","R4"]){const p=source.predictions[label];if(!p||Object.values(p).some(x=>!Number.isFinite(x))||p.p_home<0||p.p_home>1)throw Error("Prediction");}
  return{pred:source.predictions,margin:f.home_score-f.away_score,total:f.home_score+f.away_score,y:Number(f.home_score>f.away_score)};
 });
 const mean=a=>a.reduce((s,x)=>s+x,0)/a.length,result={};
 for(const label of ["R3","R4"]){
  const ps=rows.map(r=>r.pred[label]),margin=rows.map((r,i)=>Math.abs(ps[i].margin-r.margin)),total=rows.map((r,i)=>ps[i].total-r.total),brier=rows.map((r,i)=>(ps[i].p_home-r.y)**2),logs=rows.map((r,i)=>{const p=r.y?ps[i].p_home:1-ps[i].p_home;return p===0?null:-Math.log(p);});
  const bins=Array.from({length:10},(_,i)=>{const ix=ps.map((p,j)=>Math.min(9,Math.floor(p.p_home*10))===i?j:-1).filter(j=>j>=0);return{lower:i/10,upper:(i+1)/10,n:ix.length,mean_p:ix.length?mean(ix.map(j=>ps[j].p_home)):null,observed_home_win:ix.length?mean(ix.map(j=>rows[j].y)):null};});
  result[label]={n:rows.length,margin_mae:mean(margin),total_mae:mean(total.map(Math.abs)),total_rmse:Math.sqrt(mean(total.map(x=>x*x))),brier:mean(brier),log_loss:logs.some(x=>x===null)?null:mean(logs),unbounded_log_loss_games:logs.filter(x=>x===null).length,mean_p_home:mean(ps.map(p=>p.p_home)),observed_home_win:mean(rows.map(r=>r.y)),fixed_band_ece:bins.reduce((s,b)=>s+(b.n?b.n/rows.length*Math.abs(b.mean_p-b.observed_home_win):0),0),calibration:bins};
 }
 result.delta_R3_minus_R4=Object.fromEntries(["margin_mae","total_mae","total_rmse","brier","log_loss","fixed_band_ece"].map(k=>[k,result.R3[k]===null||result.R4[k]===null?null:result.R3[k]-result.R4[k]]));
 const pairedMargin=mean(rows.map(r=>Math.abs(r.pred.R3.margin-r.margin)-Math.abs(r.pred.R4.margin-r.margin)));
 if(Math.abs(pairedMargin-result.delta_R3_minus_R4.margin_mae)>1e-12)throw Error("Independent paired-difference identity");
 return{classification:"FOUR_GAME_RESULTS_FEED_RETROSPECTIVE_SUPPLEMENT",n:4,slate_date:"2026-12-28",selection_sha256:SELECTION_SHA256,final_evidence_sha256:FINALS_SHA256,metrics:result,uncertainty:{calendar_dates:1,calendar_weeks:1,cluster_intervals:null,reason:"One cluster;no reliable interval orprimaryprospectiveconclusion"},decision:"DESCRIPTIVE_ONLY_NO_PROMOTION",source_provider_body_available:feed.primary_espn_raw_body_available,original_snapshot_regraded:false,previous_65_or_89_games_recomputed:false,prospective_admissions:0,certified_untouched_pairs:0,new_model_fits:0,new_scoring:0,actual_cash_PnL:null};
}
function parseCSV(t){const rows=[];let row=[],field="",quoted=false;for(let i=0;i<t.length;i++){const c=t[i];if(c==='"'){if(quoted&&t[i+1]==='"'){field+='"';i++;}else quoted=!quoted;}else if(!quoted&&(c===","||c==="\n"||c==="\r")){row.push(field);field="";if(c!==","){if(c==="\r"&&t[i+1]==="\n")i++;if(row.some(x=>x!==""))rows.push(row);row=[];}}else field+=c;}if(quoted)throw Error("CSV quotes");if(field||row.length){row.push(field);rows.push(row);}const h=rows.shift();if(new Set(h).size!==h.length)throw Error("duplicate CSV header");return rows.map(r=>{if(r.length!==h.length)throw Error("CSV width");return Object.fromEntries(h.map((k,i)=>[k,r[i]]));});}

function buildSelection(publicSelectionText,r3Text,r4Text,quotesText){
 const s=JSON.parse(publicSelectionText),digest=t=>sha256([...t].map(c=>{const n=c.charCodeAt(0);if(n>255)throw Error("Raw bytes required");return n;}));
 if(digest(r3Text)!==s.source_pins["forecasts_r3.csv"]||digest(r4Text)!==s.source_pins["forecasts.csv"]||digest(quotesText)!==s.quotes_sha256)throw Error("Original source CSV pins");
 const forecasts={R3:parseCSV(r3Text),R4:parseCSV(r4Text)},quotes=parseCSV(quotesText);
 if(forecasts.R3.length!==12||forecasts.R4.length!==12||quotes.length!==24||s.records.length!==4)throw Error("Fixed four-game source scope");
 const records=s.records.map(r=>{
  const qs=quotes.filter(q=>q.sport==="NBA"&&q.description===r.away+" @ "+r.home&&q.live==="0"&&q.physical_game==="1");
  if(qs.length!==6||new Set(qs.map(q=>q.event_id+"|"+q.start_utc)).size!==1||new Date(qs[0].start_utc).getTime()!==new Date(r.scheduled_tip).getTime())throw Error("Original physical source");
  const predictions={};
  for(const[label,release]of [["R3","NBA_AUTHORITATIVE_R3_20261029"],["R4","NBA_PREVIOUS_PRODUCTION_R4_20261030"]]){
   const rr=forecasts[label].filter(x=>x.Date===r.slate_date&&x.Away===r.away&&x.Home===r.home);
   if(rr.length!==3||rr.some(x=>x.Release!==release))throw Error("Paired source release");
   const vals=[...new Set(rr.map(x=>JSON.stringify([Number(x.Structural_Home_Win_P),Number(x.Model_Home_Margin),Number(x.Predicted_Total)])))].map(JSON.parse);
   if(vals.length!==1||vals[0].some(x=>!Number.isFinite(x)))throw Error("Structural source values");
   if(JSON.stringify([...new Set(rr.map(x=>x.Frozen_UTC))])!==JSON.stringify(r.forecast_freezes[label]))throw Error("Original forecast freeze");
   predictions[label]={p_home:vals[0][0],margin:vals[0][1],total:vals[0][2]};
  }
  return{slate_date:r.slate_date,away:r.away,home:r.home,official_event_id:r.official_event_id,official_competition_id:r.official_competition_id,scheduled_tip:r.scheduled_tip,book_physical_id:qs[0].event_id,predictions,forecast_freezes:r.forecast_freezes};
 });
 const privateSelection={scope:s.scope,recorded_before_new_final_query:s.recorded_before_new_final_query,source_run:s.source_run,snapshot_sha256:s.snapshot_sha256,source_pins:s.source_pins,quotes_sha256:s.quotes_sha256,pregame_scoreboard_sha256:s.pregame_scoreboard_sha256,records,actual_target_window_finals_read:s.actual_target_window_finals_read};
 const privateText=JSON.stringify(privateSelection);
 if(digest(privateText)!==SELECTION_SHA256||s.private_normalized_forecast_manifest_sha256!==SELECTION_SHA256)throw Error("Locked normalized reconstruction");
 return privateText;
}
if(typeof module!=="undefined")module.exports={analyze,buildSelection};
