# NFL Phase 13 settlement dashboard

The dashboard is a private companion to the [NFL betsheet](nfl-inline-layout.md). It reads original ticket records and verified releases through the [Phase 8 reconciliation](../research/nfl/2026-12-18-phase8.md). It performs no scoring, model selection or account updates. The inline betsheet, deployment and schedules stay unchanged.

## Run and verify

Use the latest balanced Bovada weekly package, the matching private data directory and a new output directory outside Git and the source directories. No account login or network access is needed. Keep the generated report and its JSON private.

~~~text
python -m scripts.nfl_performance DATA_ROOT WEEKLY_PACKAGE NEW_PRIVATE_DIRECTORY
node tests/nfl_phase13_browser.cjs NEW_PRIVATE_DIRECTORY/NFL-Performance.html
~~~

The second command needs Node, Playwright and Chromium. Set CHROME_PATH to use a local Chrome installation. NFL_SCREENSHOT_DIR optionally saves screenshots in an existing private directory. The browser test opens the report offline.

## Interpretation

- Choose 7, 30, 60, 90, 180 or 365 Central calendar days, season to date or lifetime. The initial view is 30 days. Each period includes the cutoff day only through the verified export time. Settlement time governs inclusion, including daylight-saving changes. The latest SQLite-pinned NFL schedule supplies the first regular season game date. Season is a settlement-date view, independent of placement date.
- Show only the intersection with verified coverage. Flag periods extending before the first export as partial. Lifetime always means available history. Do not extrapolate missing days. A missing or mismatched schedule pin, coverage gap, failed import gate, altered package, duplicate primary ticket, disagreement on money or classification, or failed link replay blocks the report.
- Primary assignments count each settled ticket once. Separate original signals, against-model results and unmatched tickets. Show unmatched reasons, actual account markets, counts and net P&L. Exclude voids, uncovered placements and unsettled records from returns. Keep their export-wide counts visible in the notes. Blank monetary values are unavailable. A verified zero remains zero.
- The chart accumulates settled net cents by day. Hover for individual days. ROI uses total settled risk. P&L per bet uses all settled tickets in that group. Paired expected P&L uses risk times available unconditional EV at the accepted price. Compare realized P&L only for those identical tickets. Price changes remain visible. Missing tie or push estimates never become an estimated return.
- Model views use the original pre-bet evidence and the sealed tier. They carry release, role, market, tier, segment, signal basis, row status and release permission. The same ticket can appear under more than one release. Never add across model views. Breakdown filters apply to the table only. The dashboard distinguishes research, against-model results and missing attribution. Fewer than ten tickets gets a descriptive small-sample flag. This display convention has no modeling or authorization effect.
- Only aggregated metrics leave the reconciliation step. The private JSON retains source hashes, account and link versions, the schedule pin, gate counts and cutoff information. No ticket IDs appear in either report. Use fresh output directories on each rerun.

PR #110 review follow-up on December 20. Broad research signals and against-model links use their own sealed research status and never inherit production permission. The new regression failed before the fix. The same two test commands passed 71 and 47 checks after the correction. All eight private reporting windows reproduced unchanged.

## December 19, 2026 verification

Reviewed Phase 12 merge e2567699cf46a831556c36bbd4dc692d1796e0f3. Integration base 0e1032a83cbeee3cdd3a4186cc8581c84aa15277. The report reads the original registered records including deployed NFL v4. No new release or schema change.

The standing December 15 package passed the existing Phase 8 checks. The pinned Week 15 schedule SHA-256 was 652666166741e527fd4b112a504c8c25ab5f523a35f78e248e4fecd83fbe6bd9. Export coverage starts September 20, after the season opened September 9. The 7-, 30- and 60-day windows are covered through the cutoff. The other five views are partial. Independent tickets.csv comparisons passed for all eight counts, risk totals and net totals. The dashboard matched a second evaluation excluding generation time. All Phase 8 weekly and cumulative results matched the saved private report. The count of intact scoring archives advanced from 18 to 22. Scanning both output files against all source NFL ticket identifiers found none. Account details, hashes and numerical results remain in the private report.

- The two commands above passed for the standing package. Chrome verified the eight periods, chart endpoints, six model filters, market and unmatched views, reset and account totals at 390 and 1366 CSS pixels.
- `python -m unittest tests.test_nfl_phase13 tests.test_nfl_phase8 tests.test_sheet_links tests.test_weekly_report tests.test_wager_attribution tests.test_nfl_cash_reference` passed 70 checks.
- `python -m unittest discover -s tests -p "test_accounts*.py"` passed 47 checks.
- Historical P&L, recorded predictions, permissions, production data and active phase automations remain unchanged. Descriptive reporting cannot establish predictive performance.

## December 22, 2026 fix: NCAABB fingerprint on link runs

Since the NCAABB merges of 12/22, a link run that includes NCAABB records its linker as `gambling.accounts.sheet_links/5/<history fingerprint>` (or `/NCAABB-BLOCKED`). The Phase 8 reconciliation, which this dashboard and the [positions report](nfl-positions.md) both use, required the bare linker name, so every such link run was refused as `stale links`. It now uses `sheet_links.current_linker`, the same rule the linker itself applies. Any other linker version is still refused. Regression in `tests/test_nfl_phase8.py::test_future_package` (failed before the fix). Rerun on the 12/22 package: 101 settled NFL tickets verified; positions reconciled 107 NFL records. No scoring, schedule or runtime change.
