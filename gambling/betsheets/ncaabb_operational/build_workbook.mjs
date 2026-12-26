// Build the NCAABB research workbook from an audited exporter payload.
import fs from 'node:fs/promises';
import os from 'node:os';
import path from 'node:path';
import {pathToFileURL} from 'node:url';

const [source,target]=process.argv.slice(2);
if(!source||!target)throw Error('Usage: node build_workbook.mjs payload.json output.xlsx');
const nodeModules=process.env.CODEX_PRIMARY_RUNTIME_NODE_MODULES ||
  path.join(os.homedir(),'.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules');
const modulePath=path.join(nodeModules,'@oai/artifact-tool/dist/artifact_tool.mjs');
const {Workbook,SpreadsheetFile}=await import(pathToFileURL(modulePath).href);
const payload=JSON.parse(await fs.readFile(source,'utf8'));
const {headers,positiveSignals,allContracts,baseline,matchBoard,provenance}=payload;
if(!Array.isArray(headers)||![26,30].includes(headers.length)||!Array.isArray(matchBoard)||
   allContracts.length!==matchBoard.length*12||
   positiveSignals.some(r=>r.length!==headers.length||!(r[11]>0))||
   allContracts.some(r=>r.length!==headers.length))throw Error('Research payload inventory invalid');
const workbook=Workbook.create();
const augmented=payload.comparisons;
if(augmented && (augmented.length!==allContracts.length || augmented.some(r=>r.length!==8)))throw Error('Research row count mismatch');
const displayHeaders=augmented ? [...headers,...payload.comparisonHeaders] : headers;
const displayRows=augmented ? allContracts.map((r,i)=>[...r,...augmented[i]]) : allContracts;
const layouts=[
  ['Positive EV',displayHeaders,augmented ? displayRows.filter(r=>r[11]>0) : positiveSignals],
  ['All Scored',displayHeaders,displayRows.filter(r=>Number.isFinite(r[11]))],
  ['All contracts',displayHeaders,displayRows],
  ['T-Rank ML',['Tip CT','Team','Odds','Probability','EV','Forecast captured UTC','Forecast'],baseline],
  ['Match board',['Tip CT','Away','Home','Away spread','Away spread odds','Home spread','Home spread odds','Away ML','Home ML','Total','Over odds','Under odds'],matchBoard],
  ['Receipts',['Game ID','Tip timestamp','Tip source','Forecast timestamp','Benchmark status'],payload.receipts],
  ...(payload.cashCoverage ? [['Cash coverage',['Scope','4W bets','4W P&L ($)',headers[28],headers[29]],payload.cashCoverage.rows]] : []),
  ...(payload.sources ? [['Sources',['File','Captured timestamp','URL','SHA-256'],payload.sources.map(s=>[s.file,s.captured,s.url,s.sha256])]] : []),
  ...(augmented ? [['Retro decisions',['Comparison group',...headers.slice(26)],payload.retroSummary]] : []),
  ['Provenance',['Item','Definition'],provenance],
];
if (!allContracts.some(r=>Number.isFinite(r[11]))) layouts.unshift(layouts.splice(4,1)[0]);
// Keep exact ISO timestamps, including offsets and sub-millisecond precision.
const exact=value=>typeof value==='string' && /^\d{4}-\d{2}-\d{2}T/.test(value) ? 'ISO '+value : value;
for(const [name,columns,records] of layouts){
  if (records.some(r=>r.length!==columns.length)) throw Error('Column count mismatch '+name);
  const sheet=workbook.worksheets.add(name);
  sheet.showGridLines=false;
  sheet.getRangeByIndexes(0,0,records.length+1,columns.length).values=[columns,...records.map(r=>r.map(exact))];
  const header=sheet.getRangeByIndexes(0,0,1,columns.length);
  header.format.fill='#164E63';header.format.font.color='#FFFFFF';header.format.font.bold=true;
  header.format.wrapText=true;header.format.rowHeight=augmented?58:36;
  sheet.freezePanes.freezeRows(1);
  for(let i=0;i<columns.length;i++){
    const label=columns[i];
    if(augmented && columns===displayHeaders && i>=26){
      sheet.getRangeByIndexes(0,i,1,1).format.fill=i<30?'#1B4A69':i<34?'#605184':'#116751';
    }
    const cells=sheet.getRangeByIndexes(0,i,records.length+1,1);
    cells.format.columnWidth=label==='Comparison group'?32:label.startsWith('Retro ')||label.startsWith('Similar ')?25:['Definition','URL','SHA-256'].includes(label)?104: /timestamp|Forecast|Game ID|Benchmark status/.test(label)?44:
      ['Matchup','Structural segment','Status','Cash attribution level','Bet'].includes(label)?38:18;
    if(records.length&&['Conditional P(win)','Push P','EV','Full Kelly','Adjusted Kelly','T-Rank EV','Historical ROI','Probability'].includes(label))
      sheet.getRangeByIndexes(1,i,records.length,1).setNumberFormat('0.00%');
    if(records.length&&/odds$|^Odds$| ML$| spread$/.test(label))
      sheet.getRangeByIndexes(1,i,records.length,1).setNumberFormat('+0.##;-0.##;0');
    if(records.length&&label.includes('($)'))
      sheet.getRangeByIndexes(1,i,records.length,1).setNumberFormat('$#,##0.00;[Red]-$#,##0.00');
  }
  if(name==='Provenance'&&records.length){
    sheet.getRangeByIndexes(1,1,records.length,1).format.wrapText=true;
    sheet.getRangeByIndexes(1,0,records.length,2).format.rowHeight=40;
  }
}
workbook.recalculate();
const errors=await workbook.inspect({kind:'match',
  searchTerm:'#REF!|#DIV/0!|#VALUE!|#NAME\\?|#N/A|#NUM!|#NULL!|#SPILL!|#CALC!',
  options:{useRegex:true,maxResults:10},maxChars:500});
if(!errors.ndjson.includes('matched 0'))throw Error('Workbook error scan: '+errors.ndjson);
await fs.mkdir(path.dirname(target),{recursive:true});
await (await SpreadsheetFile.exportXlsx(workbook)).save(target);
console.log(JSON.stringify({workbook:target,contracts:allContracts.length,
  positiveSignals:positiveSignals.length,bytes:(await fs.stat(target)).size}));
