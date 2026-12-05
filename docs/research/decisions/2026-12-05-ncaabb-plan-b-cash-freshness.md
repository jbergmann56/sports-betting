# NCAABB Plan B: cash provenance and display freshness

**Date:** 2026-12-05 America/Chicago. **Scope:** operational betsheet research and cash source selection; no model, tier, wager-authorization or P&L recalculation. **Status:** implementation handoff, not certified daily scoring. Inspected local checkout: `main` at `734d44c`, with unrelated local changes already present.

## Observed evidence

- Saved `NCAABB_BETSHEET_20261204_05_RESEARCH.json` (`libfile_5cab6a41efcc8191a98d7f99c602f753`) explicitly says `research_only: true`, `results_archive_latest_utc_date: 2026-11-28`, `trank_capture_utc: 2026-11-26T13:48:22.507608+00:00`, and `cash_snapshot: 2026-11-24`. Its positive-view CSV (`libfile_6a0ededa0bd08191bda5292b6331bea2`) has 28 rows: 18 on Dec 4 and 10 on Dec 5. V4 rows say quote timing unverified; V5 rows are shadow research.
- A prior saved `NCAABB_BETSHEET_20261201_CASH_REFRESH_RESEARCH.json` (`libfile_a7c27ffa90c4819186c40166435fb0e8`) says `cashAsOf: 2026-12-01` and `cashAttribution: market only`. Therefore the later board appears to have used an older cash cohort; its segment-level historical cash fields cannot be described as current or as verified prebet model attribution.
- The local `data/accounts/accounts.sqlite` is a different, older source. Read-only inspection on Dec 5 found `wagers`, `pnl_baseline_sportsbook_wagers` and `pnl_baseline_pnl_by_sport`, but no `metadata`, `sportsbook_wagers` or `pnl_by_sport_market` tables expected by the untracked `gambling/betsheets/ncaabb_operational/refresh_cash.py`. The database SHA-256 at inspection was `8AA2C2A0F5E2E99B80BBF68F51360BCEDA6C3932C1FEE100379B6D451CFBA404`. Its NCAABB baseline holds 84 settled wagers through Nov 9 Chicago and account net -$825.60; the current `wagers` view also holds 84 NCAABB outcomes through Nov 10 UTC. These are account facts, not score-to-wager model links.
- The refresh exporter's three synthetic tests passed with Python 3.14.3. Its run against this actual local database stopped with `sqlite3.OperationalError: no such table: metadata` before writing an export. The Dec 1 refreshed private database used to create the saved cash sheet is not verified as installed at this local path.

## Next operational action

Identify and verify the newer Dec 1 reconciled accounts source (or its complete cash manifest) before refreshing the NCAABB display. Use a schema-aware read-only adapter and reconcile by wager ID and market against the source's own account controls; require explicit snapshot time and source hash. Keep model/segment cash attribution unavailable unless original prebet prediction IDs are matched. If a newer source cannot be materialized and reconciled, retain the Dec 4-5 board as research with its stated Nov 24 cash date and label cash comparisons stale. Continue to keep every market side and blocked row in all-row exports.

**Acceptance:** focused tests against the real schema plus synthetic wrong-schema and stale-cohort fixtures; cash totals match the authoritative reconciled source; generated board records its actual cash date; V4/V5 scoring and original tiers remain byte/row equivalent. Existing tests do not meet this acceptance. No code, frozen evidence, authorization, or cash transaction was changed in this review.

