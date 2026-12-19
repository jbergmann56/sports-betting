# NFL Phase 6 · Original forecast export request

## Identity

December 18, 2026 CT · Codex research · NFL-B01/B02 · RESEARCH ·
feature/nfl-phase6-20261218 on dedfa6a4d3650497fcd4a63d80e24ac6c1bbc121.
Champion NFL_REV2_CAL_SLATE_20261208, challenger NFL_W8_FULL_SLOPE_SLATE_20261208.
No proposed release or model change. Application owner is Claude Code.

## Research evidence and point-in-time population

The [analysis](../nfl/2026-12-18-phase6.md) and [per-run hashes](../nfl/2026-12-18-phase6.json)
pin inputs, training windows, exclusions, historical Brier scores, log losses,
uncertainty and the pre-grade cohort. Before deduplicating or inspecting outcomes,
compare original probabilities within each public Bovada run and game-market.
Repeated boards are observations of coverage, not independent games.

| Market | Neither | REV2 only | W8 only | Opposite sides | Identical contract |
|---|---:|---:|---:|---:|---:|
| Moneyline | 171 | 9 | 5 | 0 | 0 |
| Spread | 123 | 14 | 47 | 1 | 0 |
| Total | 171 | 14 | 0 | 0 | 0 |

Of 555 observations, 465 had no original probability and 89 had one.
On run 20261215T133110Z REV2 selected SF −11 and W8 selected LAC +11.
Both were conditional on a decisive result. No original same-side pair exists.
REV2 reports probabilities for A and B+ tiers. W8 selects among qualifying
segment rules. Different selection criteria explain why more finals alone cannot
repair this sample. The data do not establish that future overlap is impossible.

## Algorithm and output specification

For future, unexamined pregame boards preserve all original offers, passes,
unscored states and failures with reason codes. Before observing outcomes,
pin the forecast inventory and the first identical score opportunity per game
and market. Use physical game, bookmaker event, market, side, quote ID, line,
price, snapshot, score and kickoff timestamps. No EV or result filter.

Supply the [four evidence manifests](../nfl/PROSPECTIVE_COHORT.md) with independent
source hashes, release and training identities, feature cutoff and availability,
raw URL and response, per-quote receipt and score times. Require capture ≤ receipt
≤ score < kickoff. Append separately observed final and correction identities.
Link the exact applicable tie, push and void rules. Preserve conditional probabilities
and unknowns. Do not infer unconditional mass, complements or missing selections.
Retain contemporaneous nfelo identity and retrieval time when available.

If the original scorers do not emit a common forecast, return coverage and
reason codes. Any broader scoring algorithm requires a separate versioned
research proposal. Do not retroactively score missing rows. Keep October
preflight releases separate. The December coverage check cannot admit exports.

## Validation results and acceptance

Run `python -m unittest tests.test_nfl_phase6` (10 passed) and the linked
reproduction. Require the historical coverage table above, unchanged cohort hash,
no synthetic admissions, and unchanged original P, tier, EV, Full Kelly, Adjusted
Kelly and authority. Verify actual source bytes independently before evaluation.
Report paired Brier and log loss with uncertainty only after admission. Small
samples and selection drift limit inference. No return or account P&L conclusion.

## Decision, scope and safety

The user requested Phase 6 research on December 18. Application change and
promotion are NOT YET APPROVED. Wager authorization is NO. Request evidence
only. Reject changed historical scores, missing receipts or time leakage.
No changes to deployment, certification, operational schedules or databases.
An implementation PR, owner receipt and independent review remain outstanding.
