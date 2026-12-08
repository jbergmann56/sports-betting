import fs from 'node:fs/promises';
import path from 'node:path';
import crypto from 'node:crypto';
import { createRequire } from 'node:module';
const require = createRequire(import.meta.url);
const { Workbook, SpreadsheetFile } = require('@oai/artifact-tool');
const base = path.resolve('execution_20261206');
const integrated = path.join(base, 'fresh_run_integrated');
const out = path.resolve('outputs/NCAAFB_20261205_research_replay_20261206');
await fs.mkdir(out, { recursive: false });
const sha = async p => crypto.createHash('sha256').update(await fs.readFile(p)).digest('hex');
const readJSON = async p => JSON.parse(await fs.readFile(p, 'utf8'));
const sourceCSV = async (p, name) => {
  const text = (await fs.readFile(p, 'utf8')).replace(/^\uFEFF/, '');
  const imported = await Workbook.fromCSV(text, { sheetName: name });
  return imported.worksheets.getItem(name).getUsedRange().values;
};
const toNumber = v => {
  if (v === null || v === undefined || v === '') return null;
  if (typeof v === 'number') return Number.isFinite(v) ? v : null;
  const n = Number(v);
  return Number.isFinite(n) ? n : v;
};
const colName = n => { let s=''; while(n>0){const r=(n-1)%26;s=String.fromCharCode(65+r)+s;n=Math.floor((n-1)/26);}return s; };
const copyTo = async (src, name) => { const dst=path.join(out,name); await fs.copyFile(src,dst); return dst; };
const sourceCSVFiles = {
  raw: path.join(integrated,'all.csv'),
  board: path.join(base,'board.csv'),
  results: path.join(base,'week13_results_secondary_transcription.csv'),
  schedule: path.join(base,'week14_schedule_extension.csv'),
  fullSchedule: path.join(base,'schedule_week13_secondary_week14_official.csv'),
  features: path.join(integrated,'features.csv'),
  cash: 'C:/Users/jberg/Documents/ChatGPT/Gambling/outputs/NCAAFB_Week90_20261201_Integrated_20261203/ncaafb_cash_pnl_2026-11-24_to_2026-12-01.csv',
  spplus: path.resolve('data/benchmarks/ncaafb/spplus_20261205_week90_source_capture.csv'),
};
const exportData = await readJSON(path.join(integrated,'complete_export.json'));
const rows = exportData.rows;
if(rows.length!==50 || exportData.columns.length!==70) throw new Error('Expected full 50-row, 70-column delivery export');
const keys = exportData.columns;
const numericFields = new Set(['EV','Full Kelly','Adj. Kelly','Hist. P&L','$/Bet','Paper P&L','line','odds','p_win','p_push','conditional_probability','conditional_ev','ev','full_kelly','adjusted_kelly','baseline_ev','cash_bets','cash_pnl','cash_pnl_per_bet','baseline_probability','baseline_point_edge','published_spplus_ml_ev_research','Challenger EV','Challenger Conditional EV','Champion EV','Champion Conditional EV','Shadow V3 EV','Shadow V3 Conditional EV','Shared ML EV','Shared ML Conditional EV','Shared PFPA EV','Shared PFPA Conditional EV','paper_reference_bets']);
const scoreMatrix=[keys, ...rows.map(r=>keys.map(k=>numericFields.has(k)?toNumber(r[k]):(r[k]===undefined?'':r[k])))];
const workbook=Workbook.create();
const summary=workbook.worksheets.add('Summary');
const score=workbook.worksheets.add('Scorecard');
const raw=workbook.worksheets.add('R13 Raw Output');
const board=workbook.worksheets.add('Manual Board');
const week13=workbook.worksheets.add('Week 13 Results');
const week14=workbook.worksheets.add('Week 14 Schedule');
const features=workbook.worksheets.add('Model Features');
const cash=workbook.worksheets.add('Cash Cohort');
const sources=workbook.worksheets.add('Sources & Run');
for(const sh of [summary,score,raw,board,week13,week14,features,cash,sources]) sh.showGridLines=false;
score.getRangeByIndexes(0,0,scoreMatrix.length,keys.length).values=scoreMatrix;
score.tables.add(`A1:${colName(keys.length)}${scoreMatrix.length}`,true,'NCAAFBScorecard');
score.freezePanes.freezeRows(1);
score.getRangeByIndexes(0,0,1,keys.length).format={fill:'#16324F',font:{name:'Arial',size:10,bold:true,color:'#FFFFFF'},wrapText:true,verticalAlignment:'center'};
score.getRangeByIndexes(0,0,1,keys.length).format.rowHeight=40;
score.getUsedRange().format.font={name:'Arial',size:10};
score.getRangeByIndexes(0,0,1,keys.length).format={fill:'#16324F',font:{name:'Arial',size:10,bold:true,color:'#FFFFFF'},wrapText:true,verticalAlignment:'center'};
for(const [field,width] of Object.entries({'Model':24,'model_version':55,'matchup':27,'Bet':24,'Tier':18,'status':48,'segment':18,'ev_null_reason':42,'full_kelly_null_reason':42,'adjusted_kelly_null_reason':38,'quote_source':48,'baseline_status':34,'baseline_source_url':55,'feature_source':28})) { const i=keys.indexOf(field); if(i>=0) score.getRangeByIndexes(0,i,scoreMatrix.length,1).format.columnWidth=width; }
for(const field of ['EV','Full Kelly','Adj. Kelly','Hist. P&L','$/Bet','conditional_ev','ev','full_kelly','adjusted_kelly','baseline_ev','Baseline EV','published_spplus_ml_ev_research','Challenger EV','Challenger Conditional EV','Champion EV','Champion Conditional EV','Shadow V3 EV','Shadow V3 Conditional EV','Shared ML EV','Shared ML Conditional EV','Shared PFPA EV','Shared PFPA Conditional EV']) { const i=keys.indexOf(field); if(i>=0) score.getRangeByIndexes(1,i,scoreMatrix.length-1,1).format.numberFormat=(field.includes('P&L')||field==='$ /Bet')?'$#,##0.00;[Red]-$#,##0.00;–':'0.00%;[Red]-0.00%;–'; }
const rawM=await sourceCSV(sourceCSVFiles.raw,'R13 Raw Output');
const rawN=rawM.map((row,ri)=>row.map((v,ci)=>ri===0?v:(v===''||v===null?null:(['line','odds','p_win','p_push','conditional_probability','conditional_ev','ev','full_kelly','adjusted_kelly','baseline_ev','cash_bets','cash_pnl','cash_pnl_per_bet','baseline_probability','baseline_point_edge'].includes(rawM[0][ci])?toNumber(v):v))));
raw.getRangeByIndexes(0,0,rawN.length,rawN[0].length).values=rawN; raw.tables.add(`A1:${colName(rawN[0].length)}${rawN.length}`,true,'R13RawOutput');raw.freezePanes.freezeRows(1);raw.getUsedRange().format.autofitColumns();raw.getRangeByIndexes(0,0,1,rawN[0].length).format={fill:'#16324F',font:{bold:true,color:'#FFFFFF'},wrapText:true};
async function putCsvSheet(sh,p,tableName,numericSet=new Set(),boolSet=new Set(), textWidths={}) {
 const m=await sourceCSV(p,sh.name); if(!m.length) return [];
 const z=m.map((row,ri)=>row.map((v,ci)=>{ if(ri===0) return v; const h=m[0][ci]; if(v===''||v===null||v===undefined)return null; if(numericSet.has(h))return toNumber(v); if(boolSet.has(h))return String(v).toLowerCase()==='true'; return v; }));
 sh.getRangeByIndexes(0,0,z.length,z[0].length).values=z;
 sh.tables.add(`A1:${colName(z[0].length)}${z.length}`,true,tableName); sh.freezePanes.freezeRows(1); sh.getUsedRange().format.autofitColumns();
 sh.getRangeByIndexes(0,0,1,z[0].length).format={fill:'#16324F',font:{bold:true,color:'#FFFFFF'},wrapText:true,verticalAlignment:'center'}; sh.getRangeByIndexes(0,0,1,z[0].length).format.rowHeight=36;
 for(const [h,w] of Object.entries(textWidths)){const i=z[0].indexOf(h);if(i>=0)sh.getRangeByIndexes(0,i,z.length,1).format.columnWidth=w;}
 return z;
}
const boardM=await putCsvSheet(board,sourceCSVFiles.board,'ManualBoard',new Set(['spread_away','spread_home','ml_away','ml_home','total_over','total_under','spread_away_odds','spread_home_odds','ml_away_odds','ml_home_odds','total_over_odds','total_under_odds','away_spread','home_spread','total_line']),new Set(),{'away':22,'home':22,'source':42});
const w13M=await putCsvSheet(week13,sourceCSVFiles.results,'Week13SecondaryResults',new Set(['away_score','home_score']));
const w14M=await putCsvSheet(week14,sourceCSVFiles.schedule,'Week14OfficialSchedule',new Set(['season','week','season_type_id']),new Set(['completed','neutral_site','conference_game','fbs_game','fbs_participant']),{'away_team':26,'home_team':26,'venue':30});
const featM=await putCsvSheet(features,sourceCSVFiles.features,'R13FeatureOutput',new Set(['week','slope_diff','pfpa','z']),new Set(),{'matchup':30,'scope':35});
const cashM=await putCsvSheet(cash,sourceCSVFiles.cash,'HistoricalCashCohort',new Set(['event_id','price','risk_usd','pnl_usd']));
if(cashM.length!==3) throw new Error('Expected two sourced historical cash settlements');
cash.getRange('A5:B7').values=[['Separate cohort totals','Actual values; not linked to Dec. 5 rows'],['Settled bets',null],['Cash P&L per settled bet',null]];
cash.getRange('B6').formulas=[['=COUNTA(A2:A3)']];cash.getRange('B7').formulas=[['=SUM(I2:I3)/COUNTA(A2:A3)']];cash.getRange('B6').format.numberFormat='0';cash.getRange('B7').format.numberFormat='$#,##0.00;[Red]-$#,##0.00';
cash.getRange('A9:B9').merge();cash.getRange('A9').values=[['These settled wagers belong to Nov. 24–Dec. 1 and are not assigned to any Dec. 5 model score or market.']];cash.getRange('A9:B9').format={wrapText:true,font:{italic:true,color:'#7A2E0E'}};
const n=(key)=>rows.filter(r=>toNumber(r[key])!==null).length;
const statusCounts={};for(const r of rows)statusCounts[r.status]=(statusCounts[r.status]||0)+1;
const coverage=[
 ['Model probability (all markets)',n('p_win'),rows.length,'Only Shadow V3 spreads emit p_win; other releases fail their original eligibility or withhold probability.'],
 ['Internal EV',n('EV'),rows.length,'Computed by frozen R13 release; all scored rows remain research only.'],
 ['Full Kelly',n('Full Kelly'),rows.length,'Single-bet, unconditional; only on the 10 scored Shadow V3 spread records.'],
 ['Adjusted Kelly',n('Adj. Kelly'),rows.length,'NOT_SUPPLIED_BY_RELEASE; no calibration inferred.'],
 ['Certified SP+ EV',n('Baseline EV'),rows.length,'No timing-verified forecast/quote pair; published capture remains unverified.'],
 ['Historical cash P&L linked to score row',n('Hist. P&L'),rows.length,'No exact pre-bet model/segment/quote join.'],
 ['Historical cash P&L per score row',n('$/Bet'),rows.length,'No exact pre-bet model/segment/quote join.'],
 ['Structural segment',rows.filter(r=>String(r.segment||'').trim()).length,rows.length,'No segment assigned by the source rows; blank preserved.'],
];
summary.getRange('A1:F2').merge();summary.getRange('A1').values=[['NCAAFB · December 5, 2026 · Fresh R13 replay']];summary.getRange('A1:F2').format={fill:'#16324F',font:{name:'Arial',size:17,bold:true,color:'#FFFFFF'},verticalAlignment:'center',wrapText:true};
summary.getRange('A3:F3').merge();summary.getRange('A3').values=[['RESEARCH ONLY — no production authorization. Retrospective reconstruction; manual board and secondary-source Week 13 inputs are not authenticated pregame evidence.']];summary.getRange('A3:F3').format={fill:'#FCE4D6',font:{bold:true,color:'#7A2E0E'},wrapText:true};
summary.getRange('A5:B13').values=[['Run','Value'],['Status','COMPLETE_RESEARCH_ONLY'],['Production authorization','NO'],['Model rows',rows.length],['Positive EV records',rows.filter(r=>toNumber(r.EV)!==null&&toNumber(r.EV)>0).length+' — research only'],['Week 13 inputs','69/69 matchup identities; secondary-source transcription'],['Week 14 schedule','10 games; official CFP schedule article; retrospective run'],['Board source','User-pasted Dec. 5, 10:01 AM CT; raw Bovada payload/quote IDs unavailable'],['Historical cash cohort','2 settled wagers; $39.00 risk; −$39.00 P&L; −$19.50/bet; not joined to this scorecard']];
summary.getRange('A5:B5').format={fill:'#1F4E78',font:{bold:true,color:'#FFFFFF'}};summary.getRange('A5:B13').format.wrapText=true;
summary.getRange('D5:G5').values=[['Scorecard coverage','Populated','Total','Missing-data meaning']];summary.getRange('D5:G5').format={fill:'#1F4E78',font:{bold:true,color:'#FFFFFF'},wrapText:true};summary.getRangeByIndexes(5,3,coverage.length,4).values=coverage;
summary.tables.add(`D5:G${5+coverage.length}`,true,'ScorecardCoverage');
const modelNames=[...new Set(rows.map(r=>r.Model))].sort();const modelGrid=[['Model','Records','Probability','EV','Full Kelly','Adj. Kelly'],...modelNames.map(m=>{const a=rows.filter(r=>r.Model===m);return [m,a.length,a.filter(x=>toNumber(x.p_win)!==null).length,a.filter(x=>toNumber(x.EV)!==null).length,a.filter(x=>toNumber(x['Full Kelly'])!==null).length,a.filter(x=>toNumber(x['Adj. Kelly'])!==null).length];})];
summary.getRangeByIndexes(16,0,modelGrid.length,modelGrid[0].length).values=modelGrid;summary.tables.add(`A17:F${16+modelGrid.length}`,true,'ModelCoverage');
const stGrid=[['Row status','Records'],...Object.entries(statusCounts).sort((a,b)=>a[0].localeCompare(b[0]))];summary.getRangeByIndexes(16,7,stGrid.length,stGrid[0].length).values=stGrid;summary.tables.add(`H17:I${16+stGrid.length}`,true,'StatusCounts');
summary.getRange('A1:I1').format.rowHeight=30;summary.getRange('A1:I23').format.font={name:'Arial',size:10};summary.getRange('A1:F2').format={fill:'#16324F',font:{name:'Arial',size:17,bold:true,color:'#FFFFFF'},verticalAlignment:'center',wrapText:true};summary.getRange('A3:F3').format={fill:'#FCE4D6',font:{bold:true,color:'#7A2E0E'},wrapText:true};summary.getRange('A5:I23').format.wrapText=true;summary.getRange('A:A').format.columnWidth=34;summary.getRange('B:B').format.columnWidth=43;summary.getRange('C:C').format.columnWidth=5;summary.getRange('D:D').format.columnWidth=33;summary.getRange('E:F').format.columnWidth=14;summary.getRange('G:G').format.columnWidth=68;summary.getRange('H:H').format.columnWidth=45;summary.getRange('I:I').format.columnWidth=14;
const inputs=[
 ['Input / control','Evidence / value'],
 ['Model archive','Frozen R13 model-only ZIP; SHA-256 01d61849512f9422078c7c451f17718b9da5c34fdf58d428da5479ea097fe247. Archive remains unmodified.'],
 ['Scoring code','Checksum-verified R13 archive runner called through committed gambling.betsheets.ncaafb_daily integration.'],
 ['Run date / week','2026-12-05 / Week 14; retrospective only.'],
 ['Feature cutoff','2026-12-04T06:00:00Z.'],
 ['Source observed','2026-12-06T06:34:50Z; after cutoff, hence retrospective-only.'],
 ['Manual board','Five games pasted in NCAAFB Betsheet chat; no raw Bovada response, event quote IDs, or authenticated capture.'],
 ['Week 13 finals','69/69 schedule match identities; manually transcribed from On3 and cross-checked against CFB Apex (full week) and 21Sports (Nov. 28 subset). Secondary sources only; no raw official NCAA/ESPN receipt.'],
 ['Week 14 schedule','Official College Football Playoff article: https://collegefootballplayoff.com/news/2026/12/3/wk-14-storylines ; event IDs crosswalked from archived schedule.'],
 ['SP+ benchmark','Published Week 14 capture exists but observation time is unverified and the archived source workbook checksum/release contract is unavailable in the capture. Certified SP+ EV remains null.'],
 ['Adjusted Kelly','Not supplied by this frozen release or a verified model-specific calibration. No value inferred.'],
 ['Cash attribution','Separate 2-settlement Nov. 24–Dec. 1 cash cohort included on the Cash Cohort tab; not joined to Dec. 5 rows. Account database shows 26 NCAAFB score-to-wager links and zero exact-contract/price matches.'],
 ['Authorization','Production NO. No wagers placed. No model promotion or PR merge.'],
 ['Run receipt','See run_receipt.json and presentation_receipt.json; exact input/output hashes are included.'],
];
sources.getRangeByIndexes(0,0,inputs.length,2).values=inputs;sources.tables.add(`A1:B${inputs.length}`,true,'RunSources');sources.freezePanes.freezeRows(1);sources.getRange('A:A').format.columnWidth=32;sources.getRange('B:B').format.columnWidth=110;sources.getUsedRange().format.wrapText=true;sources.getRange('A1:B1').format={fill:'#16324F',font:{bold:true,color:'#FFFFFF'}};
await workbook.recalculate();
const xlsx=await SpreadsheetFile.exportXlsx(workbook);
const xlsxPath=path.join(out,'NCAAFB_20261205_Betsheet.xlsx');await xlsx.save(xlsxPath);
// Write a complete display CSV from the same 70-column JSON export.
const esc=v=>{if(v===null||v===undefined)return '';const s=String(v);return /[",\r\n]/.test(s)?'"'+s.replaceAll('"','""')+'"':s;};
const csv=[keys.join(','),...rows.map(r=>keys.map(k=>esc(r[k])).join(','))].join('\r\n')+'\r\n';
await fs.writeFile(path.join(out,'NCAAFB_20261205_Betsheet.csv'),csv,'utf8');
await fs.copyFile(path.join(integrated,'complete_export.json'),path.join(out,'NCAAFB_20261205_Betsheet.json'));
await fs.copyFile(path.join(integrated,'all_records_display.html'),path.join(out,'NCAAFB_20261205_Betsheet.html'));
await fs.copyFile(path.join(integrated,'chat_display.html'),path.join(out,'NCAAFB_20261205_Positive_EV_View.html'));
for(const [src,name] of [[path.join(integrated,'all.csv'),'r13_raw_all.csv'],[path.join(integrated,'features.csv'),'model_features.csv'],[path.join(integrated,'run_receipt.json'),'run_receipt.json'],[path.join(integrated,'presentation_receipt.json'),'presentation_receipt.json'],[path.join(base,'week13_secondary_source_receipt.json'),'week13_secondary_source_receipt.json'],[sourceCSVFiles.board,'board_manual_chat.csv'],[sourceCSVFiles.results,'week13_results_secondary_transcription.csv'],[sourceCSVFiles.schedule,'week14_schedule_extension.csv'],[sourceCSVFiles.fullSchedule,'schedule_research_reconstructed.csv'],[sourceCSVFiles.cash,'historical_cash_cohort_unmatched.csv'],[sourceCSVFiles.spplus,'spplus_capture_unverified.csv']]) await copyTo(src,name);
const files={};for(const name of await fs.readdir(out)){const p=path.join(out,name);if((await fs.stat(p)).isFile())files[name]={bytes:(await fs.stat(p)).size,sha256:await sha(p)};}
const manifest={date:'2026-12-05',created_utc:'2026-12-06T06:34:50Z',status:'COMPLETE_RESEARCH_ONLY',production:'NO',model_archive_sha256:'01d61849512f9422078c7c451f17718b9da5c34fdf58d428da5479ea097fe247',scored_rows:rows.length,positive_ev_rows:rows.filter(r=>toNumber(r.EV)!==null&&toNumber(r.EV)>0).length,coverage:{probability:n('p_win'),internal_ev:n('EV'),full_kelly:n('Full Kelly'),adjusted_kelly:n('Adj. Kelly'),certified_spplus_ev:n('Baseline EV'),cash_pnl_by_score:n('Hist. P&L'),cash_pnl_per_score:n('$/Bet'),segment:rows.filter(r=>String(r.segment||'').trim()).length},week13_scores:{games:w13M.length-1,quality:'SECONDARY_SOURCE_CROSSCHECKED_RESEARCH_ONLY'},week14_games:w14M.length-1,rows_by_status:statusCounts,files};
await fs.writeFile(path.join(out,'delivery_manifest.json'),JSON.stringify(manifest,null,2));
const prev=await workbook.render({sheetName:'Summary',range:'A1:I23',scale:1,format:'png'});await fs.writeFile(path.join(out,'summary_preview.png'),new Uint8Array(await prev.arrayBuffer()));
const inspection=await workbook.inspect({kind:'workbook,sheet,table',maxChars:2500,tableMaxRows:4,tableMaxCols:8});
console.log(JSON.stringify({xlsx:xlsxPath,outputDir:out,rows:rows.length,columns:keys.length,manifest,inspection:inspection.ndjson},null,2));
