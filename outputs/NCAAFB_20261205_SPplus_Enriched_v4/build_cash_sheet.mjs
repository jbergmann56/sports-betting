const fs = await import("node:fs/promises");
const path = await import("node:path");
const crypto = await import("node:crypto");
const { FileBlob, SpreadsheetFile } = await import(
  "file:///C:/Program%20Files/WindowsApps/OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt/dependencies/node/node_modules/@oai/artifact-tool/dist/artifact_tool.mjs"
);

const sourceDir = "C:/Github/Sports-Betting/.local_archive/ncaafb-plan-a-current/outputs/NCAAFB_20261205_SPplus_Enriched_v4";
const outputDir = "C:/Github/Sports-Betting/.local_archive/ncaafb-plan-a-current/outputs/NCAAFB_20261205_SPplus_Enriched_v5";
const cashDir = "C:/Users/jberg/Documents/ChatGPT/Gambling/outputs/NCAAFB_Week90_20261201_Integrated_20261203";
const sourceWorkbook = path.join(sourceDir, "NCAAFB_20261205_SPplus_Enriched_v4.xlsx");
const outputWorkbook = path.join(outputDir, "NCAAFB_20261205_SPplus_Enriched_v5.xlsx");
const cashJsonPath = path.join(cashDir, "ncaafb_cash_pnl_2026-11-24_to_2026-12-01.json");
const cashCsvPath = path.join(cashDir, "ncaafb_cash_pnl_2026-11-24_to_2026-12-01.csv");
const rawCashPath = path.join(cashDir, "bovada_transactions_2026-11-24_to_2026-12-01.reconciled-source.json");
const r13Root = "C:/Github/Sports-Betting/.local_archive/ncaafb-plan-a-current/execution_20261206/r13_import";
const snapshotPath = path.join(r13Root, "data/snapshots/20261126/ALL_SPORTS_BETSHEET_20261126_TIMESTAMPED.csv");
const cash = JSON.parse(await fs.readFile(cashJsonPath, "utf8"));
const rawCashBytes = await fs.readFile(rawCashPath);
const rawCash = JSON.parse(rawCashBytes.toString("utf8"));
const snapshotBytes = await fs.readFile(snapshotPath);
const snapshotHash = crypto.createHash("sha256").update(snapshotBytes).digest("hex").toUpperCase();

function parseCsv(text) {
  const rows = [];
  let row = [], field = "", quoted = false;
  for (let i = 0; i < text.length; i++) {
    const ch = text[i];
    if (quoted && ch === '"' && text[i + 1] === '"') { field += '"'; i++; }
    else if (ch === '"') quoted = !quoted;
    else if (ch === "," && !quoted) { row.push(field); field = ""; }
    else if ((ch === "\n" || ch === "\r") && !quoted) {
      if (ch === "\r" && text[i + 1] === "\n") i++;
      row.push(field); field = "";
      if (row.some((value) => value !== "")) rows.push(row);
      row = [];
    } else field += ch;
  }
  if (field !== "" || row.length) { row.push(field); rows.push(row); }
  const headers = rows.shift();
  return rows.map((values) => Object.fromEntries(headers.map((key, i) => [key, values[i] ?? ""])));
}
const rawHash = crypto.createHash("sha256").update(rawCashBytes).digest("hex").toUpperCase();
if (rawHash !== cash.source_attachment_sha256.toUpperCase() ||
    snapshotHash !== "348A5082720042459586576FB7A59E61C3A17968E25E532A42D8C168BE7A9162") {
  throw new Error("Reconciled account or R13 snapshot input did not match its verified source hash.");
}
const snapshotRows = parseCsv(snapshotBytes.toString("utf8"));
const cleanSelection = (value) => String(value ?? "").replace(/\/\*.*?\*\//g, "").trim().replace(/\s+/g, " ").replace(/([+-]\d+)\.0\b/g, "$1").toLowerCase();
const cleanEvent = (value) => String(value ?? "").trim().replace(/\s+/g, " ").toLowerCase();
const placedFor = (settlement) => rawCash.transactions.filter((tx) => {
  const sports = tx.aggregate?.sports;
  return sports?.selections?.some((pick) =>
    String(pick.event?.id) === String(settlement.event_id) &&
    cleanSelection(pick.description) === cleanSelection(settlement.selection));
});
const cashJoinAudit = cash.settlements.map((settlement) => {
  const transactions = placedFor(settlement);
  const placed = transactions.find((tx) => tx.aggregate?.sports?.txType === "Placed");
  const settled = transactions.find((tx) => tx.aggregate?.sports?.txType === "Settled" && tx.aggregate?.sports?.outcome);
  if (!placed || !settled) throw new Error(`Could not pair placement and settlement for ${settlement.event} / ${settlement.selection}.`);
  const actualLineText = String(settlement.selection).match(/[+-]\d+(?:\.\d+)?$/)?.[0];
  const actualLine = actualLineText === undefined ? null : Number(actualLineText);
  const exact = snapshotRows.find((row) => row.sport === "NCAAFB" &&
    cleanEvent(row.matchup) === cleanEvent(settlement.event) &&
    cleanSelection(row.selection) === cleanSelection(settlement.selection) &&
    Number(row.line) === actualLine && Number(row.odds) === Number(settlement.price));
  const team = String(settlement.selection).replace(/\s*[+-]\d+(?:\.\d+)?$/, "").trim();
  const nearest = exact ?? snapshotRows.find((row) => row.sport === "NCAAFB" &&
    cleanEvent(row.matchup) === cleanEvent(settlement.event) &&
    cleanSelection(row.selection).startsWith(cleanSelection(team) + " "));
  const placedAt = new Date(placed.timestamp);
  const observedAt = nearest?.quote_observed_at_proxy ? new Date(nearest.quote_observed_at_proxy) : null;
  const scoredAt = nearest?.scoring_run_timestamp_proxy ? new Date(nearest.scoring_run_timestamp_proxy) : null;
  const exactAfterPlacement = Boolean(exact && ((observedAt && observedAt > placedAt) || (scoredAt && scoredAt > placedAt)));
  let decision, rationale;
  if (exactAfterPlacement) {
    decision = "NO_VERIFIED_PREBET_MODEL_JOIN";
    rationale = "Selection, line, and price match, but the archived quote-observation and scoring-run timestamps are proxies that postdate placement; native bookmaker time is absent. The model row is shadow research / production NO.";
  } else if (!exact) {
    decision = "NO_EXACT_SELECTION_LINE_PRICE_MATCH";
    rationale = nearest
      ? `The closest archived same-team row is ${nearest.selection} at ${nearest.odds}; it does not match the wager's selection, line, and price. No P&L is assigned.`
      : "No same-event and same-team archived row was located. No P&L is assigned.";
  } else {
    decision = "PREBET_TIMING_NOT_VERIFIED";
    rationale = "The side/line/price candidate appears earlier than placement by proxy time only; no native bookmaker timestamp or original wager authorization link is available. No P&L is assigned.";
  }
  return {
    event: settlement.event,
    selection: settlement.selection,
    actual_price: settlement.price,
    risk_usd: settlement.risk_usd,
    outcome: settlement.outcome,
    pnl_usd: settlement.pnl_usd,
    placed_utc: placed.timestamp,
    settled_utc: settled.timestamp,
    candidate_record: nearest ? `${nearest.model} | ${nearest.selection} | ${nearest.odds} | ${nearest.tier}` : null,
    candidate_quote_observed_at_proxy: nearest?.quote_observed_at_proxy ?? null,
    candidate_scoring_run_timestamp_proxy: nearest?.scoring_run_timestamp_proxy ?? null,
    candidate_native_timestamp_verified: nearest?.native_timestamp_verified ?? null,
    exact_selection_line_price_match: Boolean(exact),
    candidate_status: nearest?.status ?? null,
    candidate_production: nearest?.production ?? null,
    join_decision: decision,
    join_rationale: rationale,
  };
});

if (cash.status !== "RECONCILED_HISTORICAL_SETTLEMENTS" ||
    cash.source_attachment_sha256 !== "F77DAE0D962630AD4E35AEE9EF87D86D6193A47C2AFD57C5C8ADD767DE9460AB" ||
    cash.settled_bets !== 2 || cash.risk_usd !== 39 || cash.pnl_usd !== -39 ||
    cash.pnl_per_bet_usd !== -19.5 || cash.settlements.length !== 2) {
  throw new Error("Reconciled NCAAFB cash source did not match its expected controls.");
}
const detailRisk = cash.settlements.reduce((sum, x) => sum + x.risk_usd, 0);
const detailPnl = cash.settlements.reduce((sum, x) => sum + x.pnl_usd, 0);
if (detailRisk !== cash.risk_usd || detailPnl !== cash.pnl_usd) {
  throw new Error("Settlement details do not reconcile to the cash cohort summary.");
}

await fs.mkdir(outputDir, { recursive: true });
for (const name of await fs.readdir(sourceDir)) {
  if (name.endsWith(".xlsx") || name.endsWith(".png") || name.endsWith(".mjs") || name.endsWith(".inspect.ndjson")) continue;
  await fs.copyFile(path.join(sourceDir, name), path.join(outputDir, name));
}
await fs.copyFile(cashJsonPath, path.join(outputDir, "ncaafb_cash_pnl_2026-11-24_to_2026-12-01.json"));
await fs.copyFile(cashCsvPath, path.join(outputDir, "ncaafb_cash_pnl_2026-11-24_to_2026-12-01.csv"));

const workbook = await SpreadsheetFile.importXlsx(await FileBlob.load(sourceWorkbook));
const sheet = workbook.worksheets.getItem("Historical cash P&L");
if (!sheet) throw new Error("Expected historical cash worksheet is missing from the source workbook.");
sheet.showGridLines = false;
sheet.getRange("A1").values = [["NCAAFB historical cash P&L"]];
sheet.getRange("A1").format.font = { name: "Arial", size: 14, bold: true, color: "#17324D" };

sheet.getRange("A3:B3").values = [["Measure", "Value"]];
sheet.getRange("A4:A12").values = [
  ["Settlement period"],
  ["Settled bets"],
  ["Wins"],
  ["Losses"],
  ["Voids"],
  ["Risk (USD)"],
  ["Actual cash P&L (USD)"],
  ["P&L per settled bet (USD)"],
  ["ROI"],
];
sheet.getRange("B4").values = [[cash.settlement_window]];
sheet.getRange("B5:B12").formulas = [
  ["=COUNTA(A16:A17)"],
  ["=COUNTIFS(H16:H17,\"Win\")"],
  ["=COUNTIFS(H16:H17,\"Loss\")"],
  ["=COUNTIFS(H16:H17,\"Void\")"],
  ["=SUM(G16:G17)"],
  ["=SUM(I16:I17)"],
  ["=IF(B5=0,\"n.a.\",B10/B5)"],
  ["=IF(B9=0,\"n.a.\",B10/B9)"],
];
sheet.getRange("A15:I15").values = [[
  "Settlement ID", "Event ID", "Event", "Kickoff UTC", "Selection",
  "Price (American)", "Risk (USD)", "Outcome", "P&L (USD)",
]];
sheet.getRange("A16:I17").values = cash.settlements.map((x) => [
  x.settlement_id, x.event_id, x.event, x.kickoff_utc, x.selection,
  x.price, x.risk_usd, x.outcome, x.pnl_usd,
]);

sheet.getRange("K2").values = [["Source and interpretation"]];
sheet.getRange("K2").format.font = { name: "Arial", size: 11, bold: true, color: "#17324D" };
sheet.getRange("K3:K6").values = [
  ["Source: reconciled Gambling P&L export, Nov. 24–Dec. 1, 2026."],
  ["Source attachment SHA-256: F77DAE0D962630AD4E35AEE9EF87D86D6193A47C2AFD57C5C8ADD767DE9460AB"],
  ["Actual settled wagers, not simulated quote outcomes."],
  ["This cohort has no verified join to the Dec. 5 score rows; do not assign its totals to those rows."],
];

const navy = "#17324D";
for (const address of ["A3:B3", "A15:I15"]) {
  const range = sheet.getRange(address);
  range.format.fill = navy;
  range.format.font = { name: "Arial", size: 10, bold: true, color: "#FFFFFF" };
  range.format.horizontalAlignment = "center";
  range.format.verticalAlignment = "center";
  range.format.wrapText = true;
}
sheet.getRange("A3:B12").format.verticalAlignment = "center";
sheet.getRange("A16:I17").format.verticalAlignment = "center";
sheet.getRange("A4:A12").format.font = { name: "Arial", size: 10, color: "#222222" };
sheet.getRange("B4:B12").format.font = { name: "Arial", size: 10, color: "#222222" };
sheet.getRange("B9:B11").format.numberFormat = "$#,##0.00;[Red]($#,##0.00);-";
sheet.getRange("B12").format.numberFormat = "0.0%;[Red](0.0%);-";
sheet.getRange("B16:B17").format.horizontalAlignment = "center";
sheet.getRange("D16:D17").format.numberFormat = "yyyy-mm-dd hh:mm";
sheet.getRange("F16:F17").format.numberFormat = "+0;-0;0";
sheet.getRange("G16:G17").format.numberFormat = "$#,##0.00;[Red]($#,##0.00);-";
sheet.getRange("I16:I17").format.numberFormat = "$#,##0.00;[Red]($#,##0.00);-";
sheet.getRange("K3:K6").format.wrapText = true;
sheet.getRange("K3:K6").format.verticalAlignment = "top";
sheet.getRange("A:A").format.columnWidth = 30;
sheet.getRange("B:B").format.columnWidth = 24;
sheet.getRange("C:C").format.columnWidth = 24;
sheet.getRange("D:D").format.columnWidth = 24;
sheet.getRange("E:E").format.columnWidth = 24;
sheet.getRange("F:F").format.columnWidth = 18;
sheet.getRange("G:G").format.columnWidth = 16;
sheet.getRange("H:H").format.columnWidth = 14;
sheet.getRange("I:I").format.columnWidth = 16;
sheet.getRange("J:J").format.columnWidth = 3;
sheet.getRange("K:K").format.columnWidth = 70;
sheet.getRange("A3:B3").format.rowHeight = 24;
sheet.getRange("A15:I15").format.rowHeight = 34;
sheet.freezePanes.freezeRows(15);

const auditSheet = workbook.worksheets.add("Wager-to-score audit");
auditSheet.showGridLines = false;
auditSheet.getRange("A1:I1").merge();
auditSheet.getRange("A1").values = [["Historical wager-to-score join audit"]];
auditSheet.getRange("A1").format.font = { name: "Arial", size: 14, bold: true, color: "#17324D" };
auditSheet.getRange("A3:B6").values = [
  ["Cash source SHA-256", rawHash],
  ["R13 snapshot SHA-256", snapshotHash],
  ["R13 timestamp basis", "Original betsheet submission proxy; native capture time not verified"],
  ["Attribution rule", "Exact pre-bet selection/line/price plus verified source timing and original authorization required"],
];
for (const row of [3, 4, 5, 6]) auditSheet.getRange(`B${row}:I${row}`).merge();
auditSheet.getRange("A8:I8").values = [[
  "Actual wager", "Placed UTC", "Actual cash P&L", "Candidate R13 row", "Quote observation time (source proxy)",
  "Scoring run time (source proxy)", "Exact selection/line/price", "Join decision", "Why P&L is not assigned",
]];
auditSheet.getRange("B9:B10").format.numberFormat = "@";
auditSheet.getRange("E9:F10").format.numberFormat = "@";
auditSheet.getRange("A9:I10").values = cashJoinAudit.map((x) => [
  `${x.event} — ${x.selection} @ ${x.actual_price}`,
  x.placed_utc,
  x.pnl_usd,
  x.candidate_record ?? "No matching row found",
  x.candidate_quote_observed_at_proxy,
  x.candidate_scoring_run_timestamp_proxy,
  x.exact_selection_line_price_match ? "Yes" : "No",
  x.join_decision,
  x.join_rationale,
]);
auditSheet.getRange("A12:I14").merge();
auditSheet.getRange("A12").values = [[
  "Actual settlement amounts remain in the separate Historical cash P&L sheet. This audit does not attach cash to the 50 Dec. 5 score rows. One exact Arkansas match is a post-placement shadow-research record; the Tulsa record has no exact side/line/price match.",
]];
auditSheet.getRange("A8:I8").format.fill = navy;
auditSheet.getRange("A8:I8").format.font = { name: "Arial", size: 10, bold: true, color: "#FFFFFF" };
auditSheet.getRange("A8:I8").format.wrapText = true;
auditSheet.getRange("A8:I8").format.rowHeight = 42;
auditSheet.getRange("A3:A6").format.font = { name: "Arial", size: 10, bold: true, color: "#222222" };
auditSheet.getRange("A3:I6").format.wrapText = true;
auditSheet.getRange("A9:I10").format.wrapText = true;
auditSheet.getRange("A9:I10").format.verticalAlignment = "top";
auditSheet.getRange("C9:C10").format.numberFormat = "$#,##0.00;[Red]($#,##0.00);-";
auditSheet.getRange("A12").format.wrapText = true;
auditSheet.getRange("A12").format.verticalAlignment = "top";
auditSheet.getRange("A:A").format.columnWidth = 34;
auditSheet.getRange("B:B").format.columnWidth = 30;
auditSheet.getRange("C:C").format.columnWidth = 18;
auditSheet.getRange("D:D").format.columnWidth = 50;
auditSheet.getRange("E:F").format.columnWidth = 34;
auditSheet.getRange("G:G").format.columnWidth = 22;
auditSheet.getRange("H:H").format.columnWidth = 40;
auditSheet.getRange("I:I").format.columnWidth = 90;
auditSheet.getRange("A9:I10").format.rowHeight = 86;
auditSheet.freezePanes.freezeRows(8);

const auditJsonPath = path.join(outputDir, "ncaafb_cash_join_audit.json");
const auditCsvPath = path.join(outputDir, "ncaafb_cash_join_audit.csv");
await fs.writeFile(auditJsonPath, JSON.stringify({
  status: "RECONCILED_CASH_WITHOUT_VERIFIED_PREBET_MODEL_ATTRIBUTION",
  cash_source_sha256: rawHash,
  r13_snapshot_path: "execution_20261206/r13_import/data/snapshots/20261126/ALL_SPORTS_BETSHEET_20261126_TIMESTAMPED.csv",
  r13_snapshot_sha256: snapshotHash,
  timestamp_basis: "R13 original betsheet submission proxy; native bookmaker time not verified",
  score_rows_unchanged: true,
  records: cashJoinAudit,
}, null, 2) + "\n", "utf8");
const auditHeaders = Object.keys(cashJoinAudit[0]);
const csvEscape = (value) => {
  const text = value === null || value === undefined ? "" : String(value);
  return /[\",\r\n]/.test(text) ? `"${text.replace(/"/g, '""')}"` : text;
};
await fs.writeFile(auditCsvPath,
  [auditHeaders.map(csvEscape).join(","), ...cashJoinAudit.map((record) => auditHeaders.map((key) => csvEscape(record[key])).join(","))].join("\n") + "\n",
  "utf8");

await workbook.recalculate();
const summary = (await workbook.inspect({
  kind: "workbook,sheet,table,formula",
  sheetId: "Historical cash P&L",
  range: "A1:K17",
  maxChars: 6000,
  tableMaxRows: 18,
  tableMaxCols: 11,
  options: { maxResults: 30 },
})).ndjson;
console.log(summary);

const preview = await workbook.render({
  sheetName: "Wager-to-score audit",
  range: "A1:I14",
  format: "png",
  scale: 1,
});
await fs.writeFile(path.join(outputDir, "historical_cash_pnl_preview.png"),
  new Uint8Array(await preview.arrayBuffer()));

const exported = await SpreadsheetFile.exportXlsx(workbook);
await exported.save(outputWorkbook);

const completePath = path.join(outputDir, "complete_export.json");
const complete = JSON.parse(await fs.readFile(completePath, "utf8"));
complete.historical_cash_cohort = {
  source: "RECONCILED_GAMBLING_PNL_EXPORT",
  source_attachment: "bovada_transactions_2026-11-24_to_2026-12-01.json",
  source_attachment_sha256: cash.source_attachment_sha256,
  settlement_window: cash.settlement_window,
  settled_bets: cash.settled_bets,
  wins: cash.wins,
  losses: cash.losses,
  voids: cash.voids,
  risk_usd: cash.risk_usd,
  pnl_usd: cash.pnl_usd,
  pnl_per_bet_usd: cash.pnl_per_bet_usd,
  roi: cash.roi,
  matching_status: "HISTORICAL_ONLY_NO_VERIFIED_JOIN_TO_DEC_5_SCORE_ROWS",
  settlements: cash.settlements,
};
complete.historical_cash_join_audit = JSON.parse(await fs.readFile(auditJsonPath, "utf8"));
await fs.writeFile(completePath, JSON.stringify(complete, null, 2) + "\n", "utf8");

const receiptPath = path.join(outputDir, "presentation_receipt.json");
const receipt = JSON.parse(await fs.readFile(receiptPath, "utf8"));
receipt.historical_cash_cohort = {
  settled_bets: cash.settled_bets,
  risk_usd: cash.risk_usd,
  pnl_usd: cash.pnl_usd,
  pnl_per_bet_usd: cash.pnl_per_bet_usd,
  roi: cash.roi,
  matching_status: "HISTORICAL_ONLY_NO_VERIFIED_JOIN_TO_DEC_5_SCORE_ROWS",
  workbook_sheet: "Historical cash P&L",
  detailed_csv: "ncaafb_cash_pnl_2026-11-24_to_2026-12-01.csv",
  detailed_json: "ncaafb_cash_pnl_2026-11-24_to_2026-12-01.json",
};
receipt.historical_cash_join_audit = {
  records: cashJoinAudit.length,
  exact_candidate_rows: cashJoinAudit.filter((x) => x.exact_selection_line_price_match).length,
  verified_prebet_joins: cashJoinAudit.filter((x) => x.join_decision === "VERIFIED_PREBET_JOIN").length,
  decision_counts: Object.fromEntries([...new Set(cashJoinAudit.map((x) => x.join_decision))].map((k) => [k, cashJoinAudit.filter((x) => x.join_decision === k).length])),
  csv: "ncaafb_cash_join_audit.csv",
  json: "ncaafb_cash_join_audit.json",
  workbook_sheet: "Wager-to-score audit",
};
const readback = await SpreadsheetFile.importXlsx(await FileBlob.load(outputWorkbook));
const sheetInfo = (await readback.inspect({ kind: "sheet", include: "id,name" })).ndjson
  .trim().split("\n").map((line) => JSON.parse(line));
const sheetNames = sheetInfo.filter((x) => x.kind === "sheet").map((x) => x.name);
const actualsSheet = readback.worksheets.getItem("Historical cash P&L");
const actualsValues = actualsSheet.getRange("B5:B12").values.flat();
const expectedActuals = [2, 0, 2, 0, 39, -39, -19.5, -1];
if (JSON.stringify(sheetNames) !== JSON.stringify(["Positive EV", "All records", "Read me", "Historical cash P&L", "Wager-to-score audit"]) ||
    JSON.stringify(actualsValues) !== JSON.stringify(expectedActuals)) {
  throw new Error("Exported workbook readback failed its sheet or historical cash checks.");
}
const joinReadback = readback.worksheets.getItem("Wager-to-score audit").getRange("A9:I10").values;
if (joinReadback.length !== 2 || joinReadback.some((row) => row[6] === "Yes" && row[7] === "VERIFIED_PREBET_JOIN") ||
    joinReadback.some((row) => row[7] === "" || row[7] === null) ||
    joinReadback[0][1] !== cashJoinAudit[0].placed_utc ||
    joinReadback[0][4] !== cashJoinAudit[0].candidate_quote_observed_at_proxy ||
    joinReadback[1][1] !== cashJoinAudit[1].placed_utc ||
    joinReadback[1][4] !== cashJoinAudit[1].candidate_quote_observed_at_proxy) {
  throw new Error("Wager-to-score audit readback failed or unexpectedly authorized a cash join.");
}
const recordValues = readback.worksheets.getItem("All records").getUsedRange().values;
const rowCashValues = readback.worksheets.getItem("All records").getRange("H2:I51").values;
if (recordValues.length !== 51 || rowCashValues.some((row) => row.some((value) => value !== null && value !== ""))) {
  throw new Error("The 50 score rows were changed or historical cash was incorrectly assigned.");
}
receipt.workbook_readback = {
  sheets: sheetNames,
  score_rows: recordValues.length - 1,
  historical_cash_values: actualsValues,
  historical_cash_join_audit_rows: joinReadback.length,
  verified_prebet_joins: 0,
  score_row_cash_values_remain_unassigned: true,
};
await fs.writeFile(receiptPath, JSON.stringify(receipt, null, 2) + "\n", "utf8");

const outputHashes = {};
for (const name of await fs.readdir(outputDir)) {
  if (name === "build_cash_sheet.mjs" || name.endsWith("_receipt.json") ||
      name.endsWith("_preview.png") || name.endsWith(".inspect.ndjson")) continue;
  const filePath = path.join(outputDir, name);
  const stat = await fs.stat(filePath);
  if (!stat.isFile() || ![".xlsx", ".csv", ".json", ".html"].includes(path.extname(name))) continue;
  outputHashes[name] = crypto.createHash("sha256").update(await fs.readFile(filePath)).digest("hex");
}
receipt.verified_output_sha256 = outputHashes;
await fs.writeFile(receiptPath, JSON.stringify(receipt, null, 2) + "\n", "utf8");
const populationPath = path.join(outputDir, "population_receipt.json");
const population = JSON.parse(await fs.readFile(populationPath, "utf8"));
population.xlsx_readback.sheets = sheetNames;
population.xlsx_readback.all_records = recordValues.length - 1;
population.xlsx_readback.historical_cash_cohort = {
  settled_bets: actualsValues[0],
  wins: actualsValues[1],
  losses: actualsValues[2],
  voids: actualsValues[3],
  risk_usd: actualsValues[4],
  pnl_usd: actualsValues[5],
  pnl_per_bet_usd: actualsValues[6],
  roi: actualsValues[7],
  score_row_cash_values_remain_unassigned: true,
};
population.outputs = outputHashes;
await fs.writeFile(populationPath, JSON.stringify(population, null, 2) + "\n", "utf8");
console.log(JSON.stringify({
  outputWorkbook,
  workbookReadback: { sheets: sheetNames, scoreRows: recordValues.length - 1, actualsValues },
  outputHashes,
}));
