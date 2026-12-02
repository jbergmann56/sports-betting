# NCAABB operational betsheet acceptance - 2026-11-30

Scope: manually pasted Bovada quotes, existing frozen scorers, same-date replay. No database integration, automated odds retrieval, model research, promotion or wagering authorization.

## Verified exporter acceptance
The configurable cash-manifest exporter was executed against the archived November 29 seven-game evening scorer outputs, using the previous positive CSV for signal comparison. Output: 84 contracts expected, four positive rows, four cash cohort matches, four existing positives. The workbook was generated successfully. The archived November 24 ledger remains the test source; this does not certify a newer ledger or fresh-date scoring.

## Cash manifest contract
Private JSON manifest supplies ISO cutoff, settled_count, net_pnl_cents and ledger/report/exact source descriptors (path, SHA-256 of CSV bytes, optional ZIP member). Validate unique settled wager IDs, totals and market-level cohort count/stake/net reconciliation. Keep exact structural, original model-tier, retrospective role-tier and market-only cohorts distinct. Unknown is not zero; no paper substitution. Do not commit private manifests, ledgers or wager-level exports. Final column actual cash P&L; show attribution basis and settled count. Cohorts are overlapping and nonadditive.

## Remaining gates
- Synchronize actual operational source files and tests; this document alone is not code synchronization.
- Test newer ledger manifest and provenance, exact-segment attribution coverage, Excel/chat parity and fresh-date input acquisition.
- T-Rank freshness remains unresolved; retain archive capture timestamp.
- No model or registry changes.
