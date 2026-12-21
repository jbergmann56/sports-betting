# NBA P0 attribution verification · December 21, 2026

Candidate built against origin/main `1c3f89b141a2367a383e0f66af3eea3edea7163e`. The local morning deployment at `032b717` still has linker /2. The saved account run uses /3. This work tests /4 separately and leaves the scheduled working directory and live databases alone.

## What changed

The previous timing check allowed placement after a scheduled start if scoring occurred before both. The NBA gate now requires timezone-aware quote ≤ score ≤ placement, with placement strictly earlier than the start in both the sealed row and the ticket. Equal, missing and conflicting late times are excluded. These schedules cannot establish the actual opening tip. A dispute requires independent timing evidence and a reviewed new attribution version. Do not change the original record or infer in-play status.

The account linker requires an exact event ID and full-game side and line. The latest eligible sealed row must have an unambiguous release and row reference, original authorization, an offered pregame quote and a verified Bovada receipt. Match the observed event, side price ID, market, line, American price, quote time and start. Require the original successful HTTPS response, matching SHA-256 and retrieval by score time. Keep the placed price distinct. The evidence note retains the receipt digest, both start times and original release authorization. Different releases retain separate views and one primary disposition. No positive EV can promote a challenger.

The existing constrained reason code CHRONOLOGY_UNVERIFIED carries the detailed reason in the reason field, including TIP_UNVERIFIED or MISSING_PREGAME_RECEIPT. Failed proof leaves model numbers blank. Raw settlement and risk stay in the cash ledger. Old linker versions and superseded imports require a new link run before a weekly package or linked NBA cash values can be produced. Idempotence compares the selected sports, version, input pins and actual link rows so a changed external receipt cannot leave a stale result on rerun.

## Verification and release gates

- Reproduced failures with the new boundary fixture before the fix. Exercised exact-start and offset times, ambiguous runs, missing authority, wrong IDs, changed response bytes, late retrieval, stale versions, preserved cents and re-link idempotence.
- Verified SHA-256 and SQLite quick checks on private backups. Ran `link_tickets` twice on a separate account copy against the scoring snapshot and original read-only evidence. Located all recorded NBA folders. Five lacked a sealed scored artifact. The November 28 archive was one of those five. A valid raw quote alone cannot restore the missing seal.
- Compared every primary ticket to the passed import and prior version by reference, risk, net cents, status and settlement time. Only the two NBA timing dispositions changed. All other sports retained their prior primary reason codes. The second run returned UNCHANGED. The weekly report passed all five checks. Verified unchanged live database hashes. Detailed receipts, account totals and replay hashes remain private.
- Before publication, independently review the disputed placements against any available official tip evidence, check for newer reconciled exports and review the link diff. Run the full suite and verify all delivery formats. Keep the prior version for rollback. No automatic cutover. The four-week and YTD window implementation remains P1.

Historical scores, EV, tiers, wager authorization and actual settlements are unchanged. Certification, RC1, Kelly, refreshes and closing observations continue independently.

## Test record

The broader selection passed 140 tests, including frozen NBA and NHL reconciliation. The focused selection passed 51 tests after adding the receipt contract and late retrieval fixture. These selections overlap. The full repository suite remains a pre-release check.

```powershell
python -B -m unittest tests.test_sheet_links tests.test_weekly_report tests.test_nba_policy_fields tests.test_nba_master_view tests.test_nba_priorities tests.test_wager_attribution tests.test_reconcile tests.test_accounts_balance_exception tests.test_accounts_cleanse tests.test_accounts_import tests.test_accounts_ledger tests.test_accounts_nonsports tests.test_accounts_profile tests.test_retro_nfl
python -B -m unittest tests.test_sheet_links tests.test_weekly_report tests.test_nba_policy_fields
```
