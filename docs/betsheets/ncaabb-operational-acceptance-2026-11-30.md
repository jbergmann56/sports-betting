# NCAABB operational betsheet acceptance - 2026-11-30

Scope: manually pasted Bovada quotes, existing frozen scorers, same-date replay. No database integration, automated odds retrieval, model research, promotion or wagering authorization.

## Verified exporter acceptance
The configurable cash-manifest exporter was executed against the archived November 29 seven-game evening scorer outputs, using the previous positive CSV for signal comparison. Output: 84 contracts expected, four positive rows, four cash cohort matches, four existing positives. The workbook was generated successfully. The archived November 24 ledger remains the test source; this does not certify a newer ledger or fresh-date scoring.

## Cash manifest contract
Private JSON manifest supplies ISO cutoff, settled_count, net_pnl_cents and ledger/report/exact source descriptors (path, SHA-256 of CSV bytes, optional ZIP member). Validate unique settled wager IDs, totals and market-level cohort count/stake/net reconciliation. Keep exact structural, original model-tier, retrospective role-tier and market-only cohorts distinct. Unknown is not zero; no paper substitution. Do not commit private manifests, ledgers or wager-level exports. Final column actual cash P&L; show attribution basis and settled count. Cohorts are overlapping and nonadditive.

## Remaining gates
- Operational source and tests are synchronized on `sport/ncaabb` (PRs #33 and #34).
- December 1 authoritative accounts database reconciled by `refresh_cash.py`: 281 settled NCAABB tickets, $3,685.14 stake and -$1,152.03 cash P&L; three voids excluded. Market-only manifest accepted by `cash_cohorts.load`; 3/3 new exporter tests passed. A separately versioned December 1 research workbook with refreshed market-only cash was delivered, preserving 43 positive rows, 612 contracts, 80 T-Rank ML rows, 51 games and eight provenance entries. The original workbook remains available. Independent chat-to-Excel value parity is not certified by sheet row counts alone. Fresh-date feature input acquisition is pending.
- All 80 T-Rank ML rows in the December 1 research workbook carry one archived capture: November 26 at 13:48:22 UTC. December 1 pregame forecast freshness is unverified; retain the archive timestamp and research-only label.
- No model or registry changes.
