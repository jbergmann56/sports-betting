# December 6 NBA account-source recheck

The latest Bovada file attached to the Gambling P&L project conversation,
`bovada_transactions_2026-11-24_to_2026-12-01.json`, is already represented in
the separate local accounts database. Its SHA-256
(`f77dae0d962630ad4e35aee9ef87d86d6193a47c2afd57c5c8add767de9460ab`) exactly
matches the imported `json` artifact for that run. The database also retains
the companion original pages, run log, and CSV; their SHA-256 values are
`0dd5c5eaa3cc55dfd022b53d32ccf5865688c81f642196ce9be2bad22f68a425`,
`76ac2c6656f9077facf5dc684bb888a4d35938682c8b9ddaeb777247bace7220`, and
`7f5693693a77ec550f38f5ef5af486116c5f79ecc12cf2e34fbcfaef858f3443`.

All 32 files across 11 source-run records were recovered from the read-only
accounts database to a git-ignored workspace directory and checked against
their stored hashes. The existing profile code verified the source pages
against the derived exports:

- Seven runs are complete; four are failed attempts with no received data.
- The complete coverage union runs from September 20, 2026 00:00 CT through
  December 1, 2026 8:06 p.m. CT. September 2–20 remains `NOT_COVERED`.
- 2,872 observations resolve to 2,716 unique transactions. There are no
  missing IDs, within-run duplicate IDs, or changed cross-run versions.
- The per-currency USD balance chain has zero breaks. Category-level balances
  have discontinuities, so the shared-currency grouping is the only grouping
  that satisfies the existing profile's balance-chain check.
- Accounts cleanse run 5 remains `PASSED`, with all 20 non-metadata gates
  passing. The raw source attachment did not need re-importing.

The existing strict attribution engine was rerun against the December 1
09:32 a.m. CT board cutoff (`2026-12-01T15:32:00Z`):

| Evidence | Settled wagers | Stake | Cash P&L | Attribution |
|---|---:|---:|---:|---|
| NBA moneyline | 41 | $561.79 | −$296.67 | Raw ticket ledger only |
| NBA spread | 69 | $1,749.76 | +$129.62 | Raw ticket ledger only |
| NBA total | 13 | $522.03 | −$287.07 | Raw ticket ledger only |
| Exact-linked spread | 1 | $20.00 | −$20.00 | Market only; original tier missing |
| Exact-linked total | 1 | $90.00 | −$90.00 | Market only; original tier missing |

The raw market totals overlap the two exact-linked wagers and must not be added
to them. Strict release/market/tier attribution remains empty, per-bet model
cash P&L remains unavailable, and the original-tier requirement is unchanged.
The account coverage window contains the December 1 morning cutoff; reconstructed
open exposure is zero tickets and $0 risk. Later boards after December 1
8:06 p.m. CT remain `UNKNOWN_COVERAGE`.

The accessible public Dunks & Threes page now shows win probabilities and
projected scores for completed games, after their finals are public. Those
postgame values are not quote-time forecast evidence and were not used for EV.
The December 6 pregame capture still had null forecast fields for all seven
listed games. Dunks & Threes' [product notes](https://dunksandthrees.com/whats-new) identify Premium as the route
to view projected lines before tip-off. The operational route is a user-side
time-stamped pregame capture; no postgame values or third-party replacement
were substituted. No verified Hoops provider or forecast file was found in the
project repository, local account workspace, or connected Drive searches.

No source rows, original tier values, scores, authorization records, model
outputs, or cash records were changed. This source recheck does not close the
strict cash-attribution or outside-forecast milestones, and Plan A remains 24
of 33 certified milestones.

Verification commands and results for this recheck:

- `.venv\Scripts\python.exe -m gambling accounts profile --export-dir data/accounts/source-audit-recovered-20261206 --since 2026-09-02 --out data/accounts/source-audit-recovered-20261206/reports` — import-ready; source hashes, page-derived exports, coverage, duplicate versions, and account balance chain checked.
- `gambling.pipeline.nba_fullmarket.actual_attributable(...)` with separate account/scoring databases and the December 1 board cutoff — market and strict attribution results above; no writes.
- `.venv\Scripts\python.exe -m unittest discover -s tests` — 299 tests passed, 4 skipped, 860.015 seconds.
- `.venv\Scripts\python.exe -m gambling audit` — integrity `ok`, zero foreign-key errors; frozen archive counts unchanged.
- `.venv\Scripts\python.exe -m gambling replay --date 2026-11-11` — 41 games, 269 Pass, 11 production-qualified, 9 research-positive; frozen replay counts unchanged.
