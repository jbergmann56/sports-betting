# NCAABB Plan B cash export checkpoint

**Source-recovery correction:** the Dec. 3 paste/reference archive and Dec. 5 102-game board with all embedded feature values have now been recovered. Frozen Dec. 5 V4/V5 replay passes 5,100 comparisons. A new Dec. 7 paste is not required for the archival cash-refresh/export work. See `2026-12-06-ncaabb-plan-b-input-recovery.md`.

**Date:** 2026-12-06 CT update. **Checkout:** `main` at `734d44c7dd7b53d16e43cccc682628e4361a6f34`; changes remain in the local worktree. **Scope:** execute the schema-aware, read-only actual-cash export and link only verified prebet V4 scores. No model, scoring, tier, or authorization change.

## Completed

- Ran the local NCAABB exporter against the reconciled schema-4 accounts database in read-only mode. Source hash, verified backup, latest passed DQ run, completed Dec. 1 export, baseline controls, integer-cent totals, and market subtotals passed.
- The export accounts for baseline settlements, later settlements (including previously open baseline tickets that subsequently settled), and separately counts open and void exclusions. Three baseline rows still lack Bovada reference fields; a separate identity audit uniquely matched their source-transaction lineages. The export keeps this reference-coverage limitation explicit.
- The schema-aware exporter now reads the account ledger and model score database read-only, pins both source hashes, checks their integrity, verifies offered pregame quote records, and matches original selections from the immutable score rows where the display field is absent. Its `cash_manifest.json` uses the schema expected by the operational NCAABB cash loader and includes relative source paths and hashes.
- Private ledger, exact wager matches, segment totals, and manifest are in the ignored account-reports directory. The Dec. 7 run covered 278 settled singles through Dec. 1 Chicago time: [amount held privately] risk and [amount held privately] cash P&L. It separately reported 4 open and 3 void tickets and retained partial Bovada-reference coverage for 3 baseline rows.
- Only 4 exact singles pass the original-score and timestamp gates. They cover 3 V4 model/market/segment groups, with [amount held privately] risk and [amount held privately] cash P&L. Their raw ticket placement times follow the recorded run-completion times and exact offered pregame quotes.
- Twenty-one baseline links were not counted as prebet: 11 saved run-completion timestamps fall after the recorded wager placements; 10 use output-file modification times, which do not establish when scoring completed. One additional baseline-open link resolved to a two-leg ticket and remains outside the single-market attribution cohort.
- Added regressions for SQLite text flags and selection reconciliation against original selected-side fields when `selection_display` is null. The synthetic schema-4 cash exporter tests cover valid reconciliation, exclusions, unsupported schema, overlapping identities, duplicate references, stale cutoff, bad source hash, non-integer cents, mismatched market controls, and source-selection parsing.

## December 5 archival refresh and delivery

- Joined the recovered original 102-game pasted board and its embedded 55-field frozen feature reference to the unchanged V4/V5 replay. The original paste/reference comparison had zero differences across 1,122 team, line, and price fields; frozen replay parity remains 5,100 checks with no differences above `1e-12`.
- Refreshed the archived research output with the Dec. 1 settled-cash snapshot: 1,224 model-side contracts, 90 positive-EV signals, and 192 priced T-Rank sides. The workbook has five worksheets. Re-imported the exported workbook and compared every cell in the `Positive EV` (90 × 26) and `All contracts` (1,224 × 26) sheets with the source JSON; all values matched. The positive CSV also matches all 90 JSON rows and all fields.
- The visible cash snapshot is 278 settled singles, [amount held privately] risk, and [amount held privately] actual cash P&L through Dec. 1 Chicago time. Only 4 wagers pass exact prebet-score timing, across 3 V4 groups ([amount held privately] risk, [amount held privately] cash P&L). Market and segment cohorts are explicitly labeled and nonadditive; 3 baseline transactions lack Bovada reference fields.
- The in-chat display includes all 90 positive signals with model, market, tier, search, sort, pagination, and per-row evidence details. Its filter, detail, and empty-state interactions passed a runtime check.
- Outputs are `NCAABB_BETSHEET_20261205_CASH_REFRESH_RESEARCH.xlsx`, `NCAABB_BETSHEET_20261205_CASH_REFRESH_RESEARCH.positive.csv`, `NCAABB_BETSHEET_20261205_CASH_REFRESH_RESEARCH.json`, and the inline `ncaabb-betsheet.html` fragment in the recovery delivery directory. All remain research-only; no frozen model or wager authorization changed.

## Verification

- Focused cash-export suite: **10 passed**. Full repository suite: **73 passed**.
- Account DB hash remained `8aa2c2a0f5e2e99b80bbf68f51360bceda6c3932c1fee100379b6d451cfba404`; the backup manifest and backup checksum passed. Model DB hash: `ea4a9392ff5b45ec9859bf9674c2f9a18ad9c29373f5bfda3ed4857b98cd3243`; it was pinned and unchanged during export. The output manifest hashes each private CSV.
- The operational branch's `cash_cohorts.load` accepted the manifest and selected each of the 3 verified segment groups with correct totals (4 wagers, [amount held privately] risk, [amount held privately] P&L).
- The saved Dec. 6 Excel workbook has five worksheets, 336 all-contract records, and 28 matchups. All 336 JSON contracts match the Excel `All contracts` sheet exactly; the 22 positive rows match across JSON, CSV, and Excel exactly. This verifies the saved Dec. 6 artifacts only; it does not certify a refreshed Dec. 7 board.
- No raw ledger, wager identifiers, account database, or private export was added to Git.
- The saved Dec. 6 Excel workbook has five worksheets (`Positive EV`, `All contracts`, `T-Rank ML`, `Match board`, `Provenance`), 336 all-contract records, and 28 matchups. All 336 JSON contracts match the Excel `All contracts` sheet exactly; the 22 positive rows match across JSON, CSV, and Excel exactly. This verifies the saved artifacts, not a freshly refreshed board.

## Still open in Plan B

- Complete the remaining historical wager matching, structural-segment extraction, and exact segment cash coverage beyond the 4/278 singles with verified prebet score evidence. The 21 baseline exact links still fail the verified timing requirement.
- Certify fresh daily pregame features and quote timing, and complete the generalized fresh-date scoring adapter. The Dec. 3 and Dec. 5 archival pairs support same-date replay but do not establish fresh input acquisition. The saved Dec. 6 board has separate feature-recovery limitations and incomplete Marist-Iona prices.
- Other settled wagers need separate original score evidence before their cash can be assigned to a model segment; the baseline timestamp discrepancies cannot be repaired by inferring a score time.
- This checkpoint does not certify a generalized fresh-date scoring adapter, quote timing, outside-model freshness, or wagering authorization.

## Plan B gate status

| Gate | Status | Evidence |
|---|---|---|
| B5 Historical wager matching | Partial | 4 of 278 settled singles match an original V4 score, exact pregame quote, and raw placement time. The 21 baseline exact links fail the verified timing requirement. |
| B6 Structural segment extraction | Partial | Original segments are verified for the 4 attributable wagers, forming 3 segment groups. Other cash remains unattributed. |
| B7 Exact segment cash coverage | Partial | [amount held privately] risk and [amount held privately] cash P&L are attached to 3 exact groups; coverage is 4/278 settled singles. |
| B14 Fresh daily pregame inputs | Partial; freshness not certified | Dec. 3 and Dec. 5 archival board/reference pairs are recovered; Dec. 5 frozen replay passes. Their history and quote-timing limitations remain. Exact Dec. 6 standalone feature reference was not found. |
| B15 Pasted-line scoring adapter | Partial | The operational branch supports same-date replay against a supplied frozen feature reference. Fresh-date input preparation and certification remain incomplete. |
| B18 Dynamic in-chat display | Complete for recovered Dec. 5 archive | Interactive display contains all 90 positive signals with filters, paging, and detail evidence; runtime behavior checked. |
| B19 Excel generation | Complete for recovered Dec. 5 archive | Five worksheets; 1,224 contracts and 90 positive signals; workbook round-trip and JSON/CSV parity passed. |

The archived Dec. 5 board and its frozen feature reference are now available. Fresh results/T-Rank captures and V5 Adjusted Kelly remain separate data/model limitations; they must not be filled by inference or by the V5.1 research shadow.

## Corrected attribution audit

- The earlier audit treated `wager_links` timing as prebet without checking the raw timestamp basis. That conclusion was too strong and is superseded here.
- The archived link table contains 21 settled baseline exact-contract/price links and 5 links that were open at the baseline cutoff. The 21 baseline settlements are excluded: 11 score completion timestamps are after recorded placement; the other 10 have only output-file modification timestamps, not a verified scoring time.
- Four baseline-open tickets later settled as exact single-market NCAABB wagers. Raw transaction placement times confirm that each follows its saved V4 run-completion timestamp and exact offered pregame quote. They provide 4 verified bets across 3 original model/market/segment groups: [amount held privately] risk, [amount held privately] actual cash P&L. The fifth later-settled ticket has two legs and is excluded from single-market attribution.
- The earlier claim of 25 verified wagers, 15 segment groups, and the associated aggregate cash is withdrawn. The November 29 recovered segment report is a separate retrospective V4/V5 research cohort and is not substituted for actual cash attribution.
- The frozen V5 sizing policy and scorer record that Adjusted Kelly was unimplemented in that release. The separate V5.1 shadow portfolio artifacts are research evidence. Saved model replay evidence is available for November 10, November 26-28 and December 3. December 6 workbook/CSV/JSON parity is verified for the saved artifacts; Dec. 5 cash-refresh workbook/CSV/JSON parity is also verified. Interactive Dec. 5 display behavior was runtime-checked.
