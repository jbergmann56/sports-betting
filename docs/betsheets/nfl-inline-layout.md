# NFL in-chat betsheet

Use the [shared eight-column betsheet](all-sports-inline.md) directly in chat with nfelo in the external EV column. This replaces the earlier NFL review template for all new boards and refreshes.

Verify the sealed v4 archive against the actual board. Keep user read time separate from the feed timestamp and report mismatches or exclusions. Read the verified review payload after `const data=` in betsheet_interactive.html. Match ledger entries by unique contract ID and release ID. Keep roles separate, including shadow. Preserve conditional probability, diagnostic Kelly, prior prices and verified settlement cutoffs. Retain the complete Excel, CSV and JSON exports.
## Phase 11 verification

The NFL v4 projection is an offline presentation step. Use the current reviewed checkout, a verified sealed run and SQLite history. Verify the board against the actual source first. The command accepts a private, previously reconciled Phase 8 report and its independently recorded digest. Omit both cash arguments if no matching report exists. Use a new output path outside the archive.

~~~text
python -m scripts.nfl_inline RUN_DIR DATA_DIR PRIVATE_HTML --phase8 PHASE8_JSON --sha256 REPORT_DIGEST
node tests/nfl_phase11_browser.cjs PRIVATE_HTML
~~~

Requires the NFL environment including openpyxl, and Node with Playwright and Chromium for browser checks. CHROME_PATH may point to a local Chrome installation. The browser fixture expects a mixed board with positive EV. Embed the generated section using the shared in-chat protocol. The board ID derives from the run ID. Saved filter and sort settings use host widget state. Reset restores positive EV, all roles and start time. Standalone files support filtering within the open page.

The renderer verifies the archive, pinned inputs, replay, run identity and row parity. The full CSV, JSON and workbook retain the original Adjusted Kelly value, including null. Display the existing review diagnostic with an asterisk when applicable. Show original release permission separately from the individual signal status. Show the original segment sample and P&L per bet in expanded details, with its own coverage. The 4W column requires the last complete four-week settlement window. Use the Phase 8 cumulative window for YTD only when it starts January 1 Central of the cutoff year. Otherwise leave YTD unavailable. Match original signal cohorts by release, role, market, tier and segment. Never sum across overlapping groups.

### December 19, 2026 evidence

- Base 0a92fa6ec2544fb402397627641ebf66e2a58741. Deployed v4 f9bbae63f316dcbd18da350eb43ac4fdc8c466e9, Week 15 run 20261220T031425Z. Archive index SHA-256 434c963b99a1d4061f5d2d085fbc66ddd9e556b0d7c9ba2e115e75114fab7e08. Phase 8 JSON SHA-256 635915721d82b3047458117d3e328e29aa7d9bcf18bdf61973e40bb2b16207da. No changes to scores, authority, original tiers, P&L or runtime.
- Both commands above passed on the private run. Strict replay and export comparisons covered 312 records, 78 contracts and two positive research rows. Four-week evidence ends December 13. Coverage starts September 20, so a full YTD window is unavailable. No ticket totals are inferred across rows.
- Chrome at 390 and 1366 CSS pixels passed eight headers, ten controls, frozen matchup, access to the final column, expanded history, role and status filtering, Kelly display checks in unit tests, chronological ordering, EV and cash sorting and reset. The private HTML SHA-256 is e0816c6b1e222ce651ae5d264d87a328cb19d6cf3a0652ed2ebf13716ce18ec5.
- With tests on PYTHONPATH and the bundled frozen ZIP in the isolated data directory, python -m unittest tests.test_db tests.test_bovada tests.test_nfl_inline_layout tests.test_nfl_phase4 tests.test_nfl_phase11 passed all 57 checks including independent widget state. The initial isolated directory lacked the ZIP. The first targeted rerun also needed the tests import path. No archive was edited.
