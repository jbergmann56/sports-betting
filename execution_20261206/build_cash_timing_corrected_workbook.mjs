import { createRequire } from 'node:module';
import fs from 'node:fs/promises';
import crypto from 'node:crypto';

const require = createRequire('C:/Program Files/WindowsApps/OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt/dependencies/node/node_modules/anchor.cjs');
const { FileBlob, SpreadsheetFile } = require('@oai/artifact-tool');

const sourceDir = 'outputs/NCAAFB_20261205_R13_replay_v10_cash_timing_corrected';
const outputDir = 'outputs/NCAAFB_20261205_R13_replay_v11_portable_exports';
const sourcePath = `${sourceDir}/NCAAFB_20261205_integrated_research_complete.xlsx`;
const correctedPath = `${outputDir}/NCAAFB_20261205_integrated_research_complete.xlsx`;
const correctedRows = JSON.parse(await fs.readFile(`${sourceDir}/archived_cash_timing_corrected.json`, 'utf8')).records;
const wb = await SpreadsheetFile.importXlsx(await FileBlob.load(sourcePath));

const immutableSheetNames = ['Read me', 'Historical cash P&L', 'Wager-to-score audit'];
const beforeValues = new Map();
for (const name of immutableSheetNames) {
  beforeValues.set(name, JSON.stringify(wb.worksheets.getItem(name).getUsedRange().values));
}
const exportSheetNames = ['Positive EV', 'All records'];
const exportSheetValues = new Map();
const aliases = { tier: 'model_tier', ev: 'model_ev', segment: 'model_segment', market: 'model_market' };
const aliasHeader = value => aliases[value] || value;
for (const name of exportSheetNames) {
  const sheet = wb.worksheets.getItem(name);
  const values = sheet.getUsedRange().values;
  exportSheetValues.set(name, values.map(row => [...row]));
  sheet.getRangeByIndexes(0, 0, 1, values[0].length).values = [values[0].map(aliasHeader)];
}

const dateMatches = correctedRows.filter(row => row.archive_minus_placement_seconds < 0);
const postBet = correctedRows.filter(row => row.archive_minus_placement_seconds >= 0);
const sum = rows => ({
  count: rows.length,
  risk: Math.round(rows.reduce((n, r) => n + Number(r.stake_usd), 0) * 100) / 100,
  pnl: Math.round(rows.reduce((n, r) => n + Number(r.net_pnl_usd), 0) * 100) / 100,
});
const temporal = sum(dateMatches);
const later = sum(postBet);
const all = sum(correctedRows);
if (correctedRows.length !== 36 || temporal.count !== 2 || later.count !== 34) throw new Error('Unexpected corrected cohort sizes');

const cashSheet = wb.worksheets.getItem('Archived model cash');
const shortStatus = classification => classification === 'PREBET_ARCHIVE_TEMPORAL_MATCH_ACCOUNT_UNVERIFIED'
  ? 'PREBET TIME MATCH / ACCOUNT UNVERIFIED'
  : 'POSTBET / NO MODEL ATTRIBUTION';
const modelCashRows = [
  ['Historical cash links — timing corrected', null, null, null, null, null, null, null, null, null],
  ['36 exact cash-contract matches within the account database. Only two archives predate placement; account status remains NOT_INDEPENDENTLY_VERIFIED. The other 34 archives postdate placement and are excluded from model attribution.', null, null, null, null, null, null, null, null, null],
  [null, null, null, null, null, null, null, null, null, null],
  [null, null, null, null, null, null, null, null, null, null],
  ['Source archive', 'Workbook created UTC', 'Archived model version', 'Market', 'Archived tier', 'Wagers', 'Risk USD', 'Actual cash P&L USD', 'P&L per bet USD', 'Cash link classification'],
  ...dateMatches.map(row => [row.source_workbook, row.file_created_utc, row.original_model_version, row.market, row.tier, 1, row.stake_usd, row.net_pnl_usd, row.net_pnl_usd, shortStatus(row.cash_attribution_classification)]),
  ['All 34 later-created archives', null, 'Excluded from model attribution', null, null, later.count, later.risk, later.pnl, Math.round((later.pnl / later.count) * 100) / 100, 'POSTBET / NO MODEL ATTRIBUTION'],
  ['All exact cash links', null, 'Cash only; not a model-attribution cohort', null, null, all.count, all.risk, all.pnl, Math.round((all.pnl / all.count) * 100) / 100, 'CASH TOTAL / ACCOUNT UNVERIFIED'],
];
cashSheet.getRange('A1:J21').clear({ applyTo: 'contents' });
cashSheet.getRange(`A1:J${modelCashRows.length}`).values = modelCashRows;
for (const [column, width] of [['A', 47], ['B', 23], ['C', 43], ['D', 14], ['E', 17], ['F', 10], ['G', 15], ['H', 23], ['I', 19], ['J', 38]]) {
  cashSheet.getRange(`${column}:${column}`).format.columnWidth = width;
}
cashSheet.getRange('J6:J9').format.wrapText = true;
cashSheet.getRange('J6:J9').format.autofitRows();

const exactSheet = wb.worksheets.getItem('Archived exact score rows');
exactSheet.getRange('A3').values = [[
  '36 exact contract and cash matches within the account database. Only 2 archives predate placement (source still NOT_INDEPENDENTLY_VERIFIED); 34 archive records postdate placement and cannot support model attribution. Separate from Dec. 5 board.'
]];
exactSheet.getRange('T5').values = [['cash_attribution_status']];
exactSheet.getRange(`T6:T${5 + correctedRows.length}`).values = correctedRows.map(row => [shortStatus(row.cash_attribution_classification)]);
exactSheet.getRange('T:T').format.columnWidth = 38;
exactSheet.getRange(`T6:T${5 + correctedRows.length}`).format.wrapText = true;
exactSheet.getRange(`T6:T${5 + correctedRows.length}`).format.autofitRows();

wb.recalculate();
await fs.mkdir(outputDir, { recursive: true });
const output = await SpreadsheetFile.exportXlsx(wb);
await output.save(correctedPath);

const verified = await SpreadsheetFile.importXlsx(await FileBlob.load(correctedPath));
const finalSheets = await verified.inspect({ kind: 'sheet', include: 'id,name', maxChars: 4000 });
for (const name of immutableSheetNames) {
  const actual = JSON.stringify(verified.worksheets.getItem(name).getUsedRange().values);
  if (actual !== beforeValues.get(name)) throw new Error(`Unexpected value change in ${name}`);
}
for (const name of exportSheetNames) {
  const expected = exportSheetValues.get(name).map((row, index) =>
    index === 0 ? row.map(aliasHeader) : row);
  const actual = verified.worksheets.getItem(name).getUsedRange().values;
  if (JSON.stringify(actual) !== JSON.stringify(expected)) throw new Error(`Unexpected change in ${name}`);
  const headers = actual[0].map(value => String(value).toLowerCase());
  if (headers.length !== new Set(headers).size) throw new Error(`Case-insensitive header collision in ${name}`);
}
const exactValues = verified.worksheets.getItem('Archived exact score rows').getRange('T6:T41').values;
if (exactValues.filter(row => row[0] === 'POSTBET / NO MODEL ATTRIBUTION').length !== 34) throw new Error('Expected 34 postbet rows in workbook');
if (exactValues.filter(row => row[0] === 'PREBET TIME MATCH / ACCOUNT UNVERIFIED').length !== 2) throw new Error('Expected two temporal matches in workbook');
const ledg = verified.worksheets.getItem('All records').getUsedRange().values;
if (ledg.length !== 51 || ledg[0].length !== 79) throw new Error('Dec. 5 scoring ledger dimensions changed');

const sourceJSONPath = `${sourceDir}/NCAAFB_20261205_complete.json`;
const sourceJSON = JSON.parse(await fs.readFile(sourceJSONPath, 'utf8'));
const renameRow = row => Object.fromEntries(Object.entries(row).map(([key, value]) => [aliasHeader(key), value]));
const reconciledCashDir = 'C:/Users/jberg/Documents/ChatGPT/Gambling/outputs/NCAAFB_Week90_20261201_Integrated_20261203';
const reconciledCash = JSON.parse(await fs.readFile(`${reconciledCashDir}/ncaafb_cash_pnl_2026-11-24_to_2026-12-01.json`, 'utf8'));
const populated = key => sourceJSON.rows.filter(row => row[key] !== null && row[key] !== undefined && row[key] !== '').length;
const exportJSON = {
  ...sourceJSON,
  metadata: {
    board_date: '2026-12-05',
    board_source: 'User-pasted Bovada board, 10:01 AM CT; no raw response, quote IDs, or authenticated capture timestamp',
    model_authority: 'Frozen R13; late-season regular-season models shown as research challengers only',
    production: 'NO',
    feature_timing: 'Retrospective feature capture; not a pregame frozen input set',
    scoring_rows: sourceJSON.rows.length,
    positive_internal_ev_rows: sourceJSON.positive_ev_rows.length,
    coverage: {
      internal_ev: populated('ev'),
      full_kelly: populated('full_kelly'),
      retrospective_spplus_ml_ev: populated('published_spplus_ml_ev_research'),
      certified_spplus_ev: populated('baseline_ev'),
      adjusted_kelly: populated('adjusted_kelly'),
      score_row_historical_cash_pnl: populated('cash_pnl'),
      score_row_cash_pnl_per_bet: populated('cash_pnl_per_bet'),
    },
    historical_cash_cohort: {
      status: reconciledCash.status,
      settled_bets: reconciledCash.settled_bets,
      risk_usd: reconciledCash.risk_usd,
      actual_pnl_usd: reconciledCash.pnl_usd,
      actual_pnl_per_bet_usd: reconciledCash.pnl_per_bet_usd,
      score_rows_joined: 0,
      reason: 'Historical settlements predate the Dec. 5 board; no verified pre-bet forecast join',
      source_chat: reconciledCash.source_chat,
      source_attachment_sha256: reconciledCash.source_attachment_sha256,
    },
  },
  columns: sourceJSON.columns.map(aliasHeader),
  rows: sourceJSON.rows.map(renameRow),
  positive_ev_rows: sourceJSON.positive_ev_rows.map(renameRow),
};
const csvCell = value => {
  if (value === null || value === undefined) return '';
  const text = String(value);
  return /[",\r\n]/.test(text) ? `"${text.replaceAll('"', '""')}"` : text;
};
const makeCSV = rows => [
  exportJSON.columns.join(','),
  ...rows.map(row => exportJSON.columns.map(column => csvCell(row[column])).join(',')),
].join('\r\n') + '\r\n';
await fs.writeFile(`${outputDir}/NCAAFB_20261205_complete.json`, JSON.stringify(exportJSON, null, 2), 'utf8');
await fs.writeFile(`${outputDir}/NCAAFB_20261205_complete.csv`, makeCSV(exportJSON.rows), 'utf8');
await fs.writeFile(`${outputDir}/NCAAFB_20261205_positive_ev.csv`, makeCSV(exportJSON.positive_ev_rows), 'utf8');
await fs.copyFile(`${sourceDir}/NCAAFB_20261205_all_records_interactive.html`, `${outputDir}/NCAAFB_20261205_all_records_interactive.html`);
await fs.copyFile(`${sourceDir}/archived_cash_timing_corrected.csv`, `${outputDir}/archived_cash_timing_corrected.csv`);
await fs.copyFile(`${sourceDir}/archived_cash_timing_corrected.json`, `${outputDir}/archived_cash_timing_corrected.json`);
await fs.copyFile(`${reconciledCashDir}/ncaafb_cash_pnl_2026-11-24_to_2026-12-01.csv`, `${outputDir}/ncaafb_reconciled_historical_cash.csv`);
await fs.copyFile(`${reconciledCashDir}/ncaafb_cash_pnl_2026-11-24_to_2026-12-01.json`, `${outputDir}/ncaafb_reconciled_historical_cash.json`);
for (const file of ['NCAAFB_20261205_complete.csv', 'NCAAFB_20261205_positive_ev.csv']) {
  const text = await fs.readFile(`${outputDir}/${file}`, 'utf8');
  const header = text.split(/\r?\n/, 1)[0].split(',').map(value => value.toLowerCase());
  if (header.length !== new Set(header).size) throw new Error(`Case-insensitive CSV header collision in ${file}`);
}
for (const name of ['Positive EV', 'All records', 'Historical cash P&L', 'Archived model cash', 'Archived exact score rows']) {
  const image = await verified.render({ sheetName: name, autoCrop: 'all', scale: 1, format: 'png' });
  await fs.writeFile(`${outputDir}/${name.replaceAll(' ', '_')}.png`, new Uint8Array(await image.arrayBuffer()));
}
const digest = crypto.createHash('sha256').update(await fs.readFile(correctedPath)).digest('hex');
console.log(JSON.stringify({
  workbook: correctedPath,
  sha256: digest,
  sheets: finalSheets.ndjson,
  historical_cash: { temporal_matches: temporal, postbet_unattributed: later, all_cash: all },
  unchanged_score_ledger_rows: ledg.length - 1,
  corrected_link_status_counts: {
    prebet_archive_temporal_but_account_unverified: 2,
    postbet_archive_no_model_attribution: 34,
  },
}, null, 2));
