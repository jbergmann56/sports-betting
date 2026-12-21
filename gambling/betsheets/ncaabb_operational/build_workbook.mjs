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
const layouts=[
  ['Positive EV',headers,positiveSignals],
  ['All contracts',headers,allContracts],
  ['T-Rank ML',['Tip CT','Team','Odds','Probability','EV','Forecast captured UTC','Forecast'],baseline],
  ['Match board',['Tip CT','Away','Home','Away spread','Away spread odds','Home spread odds','Away ML','Home ML','Total','Over odds','Under odds'],matchBoard],
  ['Provenance',['Item','Definition'],provenance],
];
for(const [name,columns,records] of layouts){
  const sheet=workbook.worksheets.add(name);
  sheet.showGridLines=false;
  sheet.getRangeByIndexes(0,0,records.length+1,columns.length).values=[columns,...records];
  const header=sheet.getRangeByIndexes(0,0,1,columns.length);
  header.format.fill='#164E63';header.format.font.color='#FFFFFF';header.format.font.bold=true;
  header.format.wrapText=true;header.format.rowHeight=36;
  sheet.freezePanes.freezeRows(1);
  for(let i=0;i<columns.length;i++){
    const label=columns[i];
    const cells=sheet.getRangeByIndexes(0,i,records.length+1,1);
    cells.format.columnWidth=label==='Definition'?104:
      ['Matchup','Structural segment','Status','Cash attribution level','Bet'].includes(label)?38:18;
    if(records.length&&['Conditional P(win)','Push P','EV','Full Kelly','Adjusted Kelly','T-Rank EV','Historical ROI','Probability'].includes(label))
      sheet.getRangeByIndexes(1,i,records.length,1).setNumberFormat('0.00%');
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
