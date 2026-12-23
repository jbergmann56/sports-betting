// Read-only research comparator; no runner, database, network, or wagering operations.
// Schema pinned from main 37a0b0e2711afef62c0558334eb418408b00a370. Pass local model-only CSV strings; returns aggregate diagnostics, never row IDs or account values.
// This is a parity check, not source-time, seal, account or production certification.
const CORE_FIELDS=[
  "sport",
  "event_id",
  "start_time_utc",
  "start_time_ct",
  "away",
  "home",
  "market",
  "side",
  "selection",
  "line",
  "american_odds",
  "break_even",
  "quote_id",
  "bookmaker",
  "quote_as_of_utc",
  "quote_status",
  "model_release_id",
  "release_role",
  "release_scoring_authority",
  "release_wager_authorized",
  "recorded_role",
  "score_as_of_utc",
  "model_status",
  "status_reason",
  "original_tier",
  "model_signal",
  "model_action",
  "action_class",
  "probability_basis",
  "push_probability_status",
  "p_win",
  "p_loss",
  "p_push",
  "p_win_given_decisive",
  "derived_probability_source",
  "derived_probability_basis",
  "derived_p_win",
  "derived_p_loss",
  "derived_p_push",
  "derived_p_win_given_decisive",
  "ev",
  "ev_basis",
  "ev_null_reason",
  "full_kelly",
  "full_kelly_basis",
  "full_kelly_null_reason",
  "adjusted_kelly",
  "adjusted_kelly_method",
  "adjusted_kelly_certification",
  "adjusted_kelly_null_reason",
  "legacy_ev",
  "legacy_full_kelly",
  "status",
  "new_vs_previous"
];
const V1_FIELDS=[
  "sport",
  "event_id",
  "start_time_utc",
  "start_time_ct",
  "away",
  "home",
  "market",
  "side",
  "selection",
  "line",
  "american_odds",
  "break_even",
  "quote_id",
  "bookmaker",
  "quote_as_of_utc",
  "quote_status",
  "model_release_id",
  "release_role",
  "release_scoring_authority",
  "release_wager_authorized",
  "recorded_role",
  "score_as_of_utc",
  "model_status",
  "status_reason",
  "original_tier",
  "model_signal",
  "model_action",
  "action_class",
  "probability_basis",
  "push_probability_status",
  "p_win",
  "p_loss",
  "p_push",
  "p_win_given_decisive",
  "derived_probability_source",
  "derived_probability_basis",
  "derived_p_win",
  "derived_p_loss",
  "derived_p_push",
  "derived_p_win_given_decisive",
  "ev",
  "ev_basis",
  "ev_null_reason",
  "full_kelly",
  "full_kelly_basis",
  "full_kelly_null_reason",
  "adjusted_kelly",
  "adjusted_kelly_method",
  "adjusted_kelly_certification",
  "adjusted_kelly_null_reason",
  "legacy_ev",
  "legacy_full_kelly",
  "status",
  "new_vs_previous",
  "start_time_status",
  "snapshot_label",
  "evidence_category",
  "verification_status",
  "contract_id",
  "research_probability_source",
  "research_release_id",
  "research_tier",
  "research_p_win",
  "research_p_push",
  "research_p_loss",
  "research_p_win_given_decisive",
  "research_ev",
  "research_full_kelly",
  "research_authorization",
  "source_history_sha256_16",
  "source_quotes_sha256_16",
  "run_id",
  "source_kind",
  "quote_freshness",
  "start_time_source",
  "board_sha256",
  "nfl_week",
  "nfl_feature_cutoff",
  "nfl_slate_boundary",
  "nfl_comparison_release_id",
  "nfl_comparison_tier",
  "nfl_comparison_status",
  "nfl_comparison_p_win",
  "nfl_comparison_ev",
  "nfl_comparison_full_kelly",
  "nfl_quote_freshness_game",
  "nfl_start_time_conflict",
  "nfl_baseline_source",
  "nfl_baseline_status",
  "nfl_baseline_p_win",
  "nfl_baseline_authorization",
  "nfl_qualification",
  "nfl_signal_status"
];
const NUMERIC_FIELDS=["line","american_odds","break_even","p_win","p_loss","p_push","p_win_given_decisive","derived_p_win","derived_p_loss","derived_p_push","derived_p_win_given_decisive","ev","full_kelly","adjusted_kelly","legacy_ev","legacy_full_kelly","research_p_win","research_p_push","research_p_loss","research_p_win_given_decisive","research_ev","research_full_kelly","nfl_week","nfl_comparison_p_win","nfl_comparison_ev","nfl_comparison_full_kelly","nfl_baseline_p_win"];
function parseCsv(csv) {
  if (typeof csv !== "string") throw new Error("CSV text required");
  csv=csv.replace(/^\uFEFF/,"");
  const records=[]; let row=[],v="",state=0;
  for(let i=0;i<csv.length;i++){
    const c=csv[i];
    if(state===1){if(c==='"'){if(csv[i+1]==='"'){v+='"';i++;}else state=2;}else v+=c;continue;}
    if(c===","){row.push(v);v="";state=0;continue;}
    if(c==="\n"||c==="\r"){if(c==="\r"&&csv[i+1]==="\n")i++;row.push(v);records.push(row);row=[];v="";state=0;continue;}
    if(state===2)throw new Error("Unexpected text after quoted field");
    if(c==='"'){if(v!=="")throw new Error("Unexpected quote");state=1;}else v+=c;
  }
  if(state===1)throw new Error("Unclosed quote");
  if(row.length||v!==""||state===2){row.push(v);records.push(row);}
  const headers=records.shift()||[];
  if(!headers.length||headers.some(x=>!x)||new Set(headers).size!==headers.length)throw new Error("Missing or duplicate header");
  if(records.some(r=>r.length!==headers.length))throw new Error("Inconsistent CSV width");
  return {headers,rows:records.map(r=>Object.fromEntries(headers.map((k,i)=>[k,r[i]])))};
}

function indexRows(rows) {
  const map=new Map(); let duplicates=0,invalidKeys=0;
  for(const r of rows){if(r.sport!=="NFL"||!r.quote_id||!r.model_release_id){invalidKeys++;continue;}
    const key=JSON.stringify([r.quote_id,r.model_release_id]);if(map.has(key)){duplicates++;continue;}map.set(key,r);}
  return {map,duplicates,invalidKeys};
}

function finiteNumber(s) {
  if(typeof s!=="string"||!/^[-+]?(?:\d+(?:\.\d*)?|\.\d+)(?:e[-+]?\d+)?$/i.test(s))return null;
  const n=Number(s);return Number.isFinite(n)?n:null;
}

function sameField(field,a,b,tolerance) {
  if(NUMERIC_FIELDS.includes(field)){
    if(a===""||b==="")return a===b;
    const x=finiteNumber(a),y=finiteNumber(b);
    return x!==null&&y!==null&&Math.abs(x-y)<=tolerance;
  }
  return a===b;
}

function chronology(rows) {
  const c={verifiedPregame:0,missingQuote:0,missingScore:0,missingKickoff:0,invalidTimestamp:0,invalidOrder:0};
  function stamp(s){return /^\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d(?:\.\d+)?(?:Z|[+-]\d\d:\d\d)$/.test(s)?Date.parse(s):NaN;}
  for(const r of rows){
    const times=[r.quote_as_of_utc,r.score_as_of_utc,r.start_time_utc];
    if(!times[0])c.missingQuote++;if(!times[1])c.missingScore++;if(!times[2])c.missingKickoff++;
    const t=times.map(stamp);
    if(times.some((s,i)=>s&&!Number.isFinite(t[i]))){c.invalidTimestamp++;continue;}
    if(times.some(s=>!s))continue;
    if(t[0]<=t[1]&&t[1]<t[2])c.verifiedPregame++;else c.invalidOrder++;
  }return c;
}

function auditModelRows(referenceCsv,candidateCsv,profile="NFL_V1_MODEL_ONLY",tolerance=1e-9) {
  if(!["CORE_54","NFL_V1_MODEL_ONLY"].includes(profile))throw new Error("Explicit supported profile required");
  if(!Number.isFinite(tolerance)||tolerance<0||tolerance>1e-9)throw new Error("Tolerance must be between zero and 1e-9");
  const fields=profile==="CORE_54"?CORE_FIELDS:V1_FIELDS;
  const a=parseCsv(referenceCsv),b=parseCsv(candidateCsv);
  const missingReference=fields.filter(k=>!a.headers.includes(k)),missingCandidate=fields.filter(k=>!b.headers.includes(k));
  const x=indexRows(a.rows),y=indexRows(b.rows),mismatches={};let missingRows=0,extraRows=0,matchedRows=0;
  for(const [key,r] of x.map){const s=y.map.get(key);if(!s){missingRows++;continue;}matchedRows++;
    for(const f of fields){if(!a.headers.includes(f)||!b.headers.includes(f))continue;
      if(!sameField(f,r[f],s[f],tolerance))mismatches[f]=(mismatches[f]||0)+1;}}
  for(const k of y.map.keys())if(!x.map.has(k))extraRows++;
  const nonempty=a.rows.length>0&&b.rows.length>0;
  const equivalent=nonempty&&!missingReference.length&&!missingCandidate.length&&!x.duplicates&&!y.duplicates&&!x.invalidKeys&&!y.invalidKeys&&!missingRows&&!extraRows&&!Object.keys(mismatches).length;
  return {profile,tolerance,comparedFields:fields.length,referenceRows:a.rows.length,candidateRows:b.rows.length,matchedRows,missingRows,extraRows,referenceDuplicates:x.duplicates,candidateDuplicates:y.duplicates,referenceInvalidKeys:x.invalidKeys,candidateInvalidKeys:y.invalidKeys,missingReference,missingCandidate,mismatches,modelRowParity:equivalent,referenceChronology:chronology(a.rows),candidateChronology:chronology(b.rows),certification:"ROW_PARITY_ONLY: no seal, source availability, original score completion, ticket timing or account certification"};
}
export {auditModelRows};
