import fs from 'node:fs/promises';
import path from 'node:path';
import crypto from 'node:crypto';
import { createRequire } from 'node:module';

const require = createRequire('C:/Program Files/WindowsApps/OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt/dependencies/node/node_modules/anchor.cjs');
const { FileBlob, SpreadsheetFile } = require('@oai/artifact-tool');
const sourceDir = path.resolve('outputs/NCAAFB_20261205_R13_replay_v11_portable_exports');
const outputDir = path.resolve('outputs/NCAAFB_20261205_R13_replay_v12_cash_control_separated');
const fileName = 'NCAAFB_20261205_integrated_research_complete.xlsx';
const sourcePath = path.join(sourceDir, fileName);
const outputPath = path.join(outputDir, fileName);

try {
  await fs.access(outputDir);
} catch {
  await fs.cp(sourceDir, outputDir, { recursive: true, errorOnExist: true });
}
const wb = await SpreadsheetFile.importXlsx(await FileBlob.load(sourcePath));
const allRecords = wb.worksheets.getItem('All records');
const cash = wb.worksheets.getItem('Historical cash P&L');
const scoreBefore = JSON.stringify(allRecords.getUsedRange().values);
const cashRows = cash.getRange('A17:H19').values;
if (cashRows.length !== 3 || cashRows[0][0] !== 'Event' || cashRows[1][0] !== 'LSU @ Arkansas' || cashRows[2][0] !== 'Tulsa @ UTSA') {
  throw new Error('Unexpected reconciled cash detail; refusing to relabel rows.');
}
if (Number(cashRows[1][4]) !== 38 || Number(cashRows[2][4]) !== 1 || Number(cashRows[1][6]) !== -38 || Number(cashRows[2][6]) !== -1) {
  throw new Error('Actual risk or P&L values do not match the reconciled source.');
}

cash.getRange('I17:I19').copyFrom(cash.getRange('H17:H19'), 'all');
cash.getRange('I17:I19').values = [
  ['Historical cash cohort role'],
  ['PRIMARY HISTORICAL COHORT'],
  ['SEPARATE $1 CONTROL'],
];
cash.getRange('I3').values = [['$1 Tulsa ticket = separate control']];
cash.getRange('I17:I17').format.columnWidth = 31;
cash.getRange('I18:I19').format.wrapText = true;
cash.getRange('I18:I19').format.columnWidth = 31;

await wb.recalculate();
const preview = await wb.render({ sheetName: 'Historical cash P&L', range: 'A1:I23', scale: 1, format: 'png' });
await fs.writeFile(path.join(outputDir, 'Historical_cash_P&L.png'), new Uint8Array(await preview.arrayBuffer()));
const output = await SpreadsheetFile.exportXlsx(wb);
await output.save(outputPath);

const verify = await SpreadsheetFile.importXlsx(await FileBlob.load(outputPath));
const verifiedAll = verify.worksheets.getItem('All records').getUsedRange().values;
const verifiedCash = verify.worksheets.getItem('Historical cash P&L').getRange('A17:I19').values;
const scoreHeaders = verifiedAll[0];
const dataRows = verifiedAll.slice(1);
const populatedEV = dataRows.filter(row => row[scoreHeaders.indexOf('EV')] !== null && row[scoreHeaders.indexOf('EV')] !== '').length;
const populatedCashPnL = dataRows.filter(row => row[scoreHeaders.indexOf('Hist. P&L')] !== null && row[scoreHeaders.indexOf('Hist. P&L')] !== '').length;
const errors = await verify.inspect({
  kind: 'match',
  searchTerm: '#REF!|#DIV/0!|#VALUE!|#NAME\\?|#N/A|#NUM!|#NULL!|#SPILL!|#CALC!',
  options: { useRegex: true, maxResults: 100 },
  summary: 'formula error scan',
  maxChars: 3000,
});
if (JSON.stringify(verifiedAll) !== scoreBefore) throw new Error('Scorecard values changed during cash labeling.');
if (dataRows.length !== 50 || populatedEV !== 10 || populatedCashPnL !== 0) throw new Error('Scorecard coverage changed unexpectedly.');
if (verifiedCash[0][8] !== 'Historical cash cohort role' || verifiedCash[1][8] !== 'PRIMARY HISTORICAL COHORT' || verifiedCash[2][8] !== 'SEPARATE $1 CONTROL') {
  throw new Error('Cash cohort role readback failed.');
}
if (Number(verifiedCash[1][4]) !== 38 || Number(verifiedCash[2][4]) !== 1 || Number(verifiedCash[1][6]) !== -38 || Number(verifiedCash[2][6]) !== -1) {
  throw new Error('Excel cash values changed unexpectedly.');
}
if (errors.ndjson && !errors.ndjson.includes('Cell search matched 0 entries.')) throw new Error(`Formula error scan requires review: ${errors.ndjson}`);

console.log(JSON.stringify({
  workbook: outputPath,
  sha256: crypto.createHash('sha256').update(await fs.readFile(outputPath)).digest('hex'),
  score_rows: dataRows.length,
  internal_ev_rows: populatedEV,
  cash_joined_score_rows: populatedCashPnL,
  cash_role_rows: verifiedCash.slice(1).map(row => ({ event: row[0], risk_usd: row[4], pnl_usd: row[6], role: row[8] })),
  formula_error_scan: errors.ndjson,
}, null, 2));
