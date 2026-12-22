# NBA reconciled ticket windows · December 21, 2026

## Scope

The private daily and full-market deliveries use `gambling.accounts.cash_windows`. The release bases are main `d6d1c0c` and the scheduled checkout `befb5c1`. The latter retains its R3 shadow handling and CLV work. No model, account migration, task registration or new linker version is required. R4 `NBA_R4_V27_20261030` remains champion, R3 `NBA_R3_20261029` remains challenger and `NBA_V3_FULL_MARKET_20261122` remains research.

## Reading a row

1. Read the most recent passed reconciliation and matching current linker in one read transaction. A pending import, newer failed check, stale link version or settlement mismatch blocks the amounts. Use original pre-bet exact or price-difference links to sealed, intact rows with verified chronology and a settled account ticket.
2. Deduplicate the account reference within release, market and original segment before removing the reference from window data. Broad research uses its own release and EV bucket. A ticket may appear in separate model views. Never sum repeated rows or overlapping model views.
3. Cap the window at the earlier of the quote and the latest complete account coverage end. Compute Monday midnight in America/Chicago and take the four preceding complete Monday–Sunday weeks. YTD starts at local midnight on January 1 of the cutoff year and includes the cutoff. Convert each boundary separately to UTC. Include settlements by settlement time.
4. Require continuous coverage independently for each period. Missing coverage, missing links, invalid evidence and missing settlement amounts have explicit statuses. A settled push contributes one ticket and zero net cents. A verified zero net is displayed. Missing figures remain null in the typed ledger and appear as dashes in the visible table. There is no substitution from retrospective performance, paper returns or unlinked segment totals.
5. Use the private CSV, XLSX and JSON ledger, master CSV, XLSX and HTML, or the eight-column `nba_inline.html` with expandable evidence. Full-market account views append the fields after the model columns. The original scored contract and archived model-only exports remain unchanged. Pipeline recording strips private window fields. Older sealed runs are never rewritten.

## Validation

The private offline rehearsal used the sealed December 21 noon run `20261221T180006Z`, reconciliation 7 and link run 3. The 4W period was November 16 through December 13. Coverage began September 20, so January through the December 15 cutoff could not be certified. Keep the YTD cells unavailable until the missing history is reconciled. New eligible runs advance the dates automatically.

- Executed `run_nba_daily` with the original capture, previous run and clock in a new directory. The original and new archives verified intact. `reproduce_nba_run` returned `REPRODUCED`. All 120 rows matched on price, probabilities, EV, Kelly, tier and permission. The account and scoring database hashes were unchanged.
- Independently grouped distinct account references in read-only SQL using the Central week boundaries in UTC. All 120 rows matched in each of the daily, slate and combined ledgers. Compared the verified count, net and unsupported YTD cells across CSV, Excel, JSON and HTML. Four positive contracts remained. The template script passed a DOM simulation covering the eight visible columns, all 120 rows, filters and reset.
- Private hashes, logs, account figures and rendered examples stay outside Git. Revert the delivery commit to roll back future output. Keep sealed historical outputs and original link history.
- Ran the complete `unittest` discovery set from `tests` across seven module groups with a membership check. Initial parity testing flagged the four new prior-quote fields. The revised test checks those fields against the first run and retains score equality. Final discovery ran 1,627 tests, with 1,554 passed, 73 skipped and zero failures.
- On the scheduler base, `python -B -m unittest tests.test_nba_cash_windows tests.test_nba_policy_fields tests.test_nba_master_view tests.test_nba_n3_n5 tests.test_nba_clv tests.test_nba_intraday tests.test_nba_priorities` passed all 76 tests. Eleven synthetic SQLite scenarios checked the reconciliation and link gates. Two recordings into a disposable in-memory database confirmed idempotency and no private window fields in the 120 stored scoring rows.
