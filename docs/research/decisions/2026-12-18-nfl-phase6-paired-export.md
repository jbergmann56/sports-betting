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

## December 20 follow-up · Which contracts can overlap?

The [selection audit](../../../scripts/research/nfl_phase6_overlap.py) narrows the
original coverage finding. **Only spreads can produce an original same-side
pair under these two frozen December configurations.** Additional captured
boards cannot resolve the moneyline or total comparison. Keep those contrasts
unavailable. Continue tracking the two models individually against comparable
original market probabilities and nfelo when available.

| Market | REV2 numerical selection | W8 numerical selection | Matched comparison |
|---|---|---|---|
| Moneyline | Selected dog from +250 inclusive to +400 exclusive and reverse signal below −5 | At least +400 and positive relative slope | Disjoint price ranges, including at +400 |
| Total | Under with model edge at least 4 and below 12 | No selected rule | No W8 forecast |
| Spread | Selected side with point advantage at least 5 and below 7 | Positive handicap and positive relative slope | Possible on a common underdog, subject to all original evidence checks |

These are selection conditions, not instructions to synthesize predictions.
The spread conditions are compatible at the rule level. No observed eligible
pair follows from a boundary test. A shared contract must still satisfy all
release, receipt, timing, availability and outcome requirements above.

### Independent checks against observed rows

Through 20261221T001606Z, the 27 public Week 14–15 runs contain 942 offered
game-market observations. Exclude the manual board and all shadow forecasts.
Compare the original probability presence on both sides to archived signed
model inputs, without reading outcomes or reconstructing missing probabilities.
All rows matched. In particular the REV2 spread selections were −2.5 (16),
−3 (6), −10 (1) and −11 (1), so all failed the W8 underdog condition before
the slope check. All nine REV2 moneylines fell below +400. W8 produced zero
totals against 31 REV2 totals.

| Market | Neither | REV2 only | W8 only | Opposite | Same contract |
|---|---:|---:|---:|---:|---:|
| Moneyline | 289 | 9 | 16 | 0 | 0 |
| Spread | 189 | 23 | 101 | 1 | 0 |
| Total | 283 | 31 | 0 | 0 | 0 |

Counting the repeated December 20 capture once leaves 9 moneylines, 23 spreads
and 29 totals on the champion side, again with zero matched contracts.
Repeated observations cannot establish independent support. No performance
ranking, interval or significance test applies to an empty paired sample.

### Reproduction and owner handoff

The approved runtime remains at f9bbae63f316dcbd18da350eb43ac4fdc8c466e9.
The research audit starts from 31c118cd8bf118b9dcd3e22b8c08fa0cc08081b8.
It verifies archive integrity, recorded SQLite rows, selected rules and these
registered artifact digests across the full public population.

| Input | SHA-256 |
|---|---|
| REV2 core.py | 997e8b0d704b099644b8b2367fc854eaca365558f7b6351604471825f5791e88 |
| W8 segments.py | 641829bcff9d707cfcaaa947df8d599a95b6ab3e5f47d39eb77b857bf32f05d8 |
| W8 coefficients | 326e78b15462bcd00c38182356a86eb659bea7a8a374510abe5e63a1675dc8bc |
| Private both.json | 2bd90b8cd939b1778a0d36729b0761d2f7d956c557e0cb869f0749e0fda53c06 |

Run review(DATA_DIRECTORY) from scripts.research.nfl_phase6_overlap.
Encode with json.dumps(result, indent=2, sort_keys=True) in UTF-8 with Windows CRLF line endings and no
trailing newline for the recorded private digest. With LF only, the digest is
`ec08eb5f7cfaf81f63f737b5f70ae6a2a03e2d2ab346fd8549e4e81535c15e41`. Private evidence is under NFL_phase6_20261218/overlap-20261221T040409Z.
The manifest records individual source hashes. The previous raw-source checks
and [calibration report](../nfl/2026-12-20-phase6.md) remain separate.
Run python -m unittest scripts.research.test_nfl_phase6_overlap
scripts.research.test_nfl_phase6_refunds tests.test_nfl_phase6
tests.test_nfl_phase6_grades tests.test_nfl_phase9 tests.test_nfl_phase10
with the private data root. All 40 tests passed, including the sealed replay.

For prospective spreads, preserve original selections even when they disagree.
Respect the untouched Weeks 16–18 window and report an empty intersection
if necessary. For moneylines and totals, any common scoring extension would
require a separately approved and versioned research design before new games.
Do not broaden either existing release or backfill historical scores. Keep
authorization and all Phase 5 certification requirements unchanged.

## December 21 training evidence update

The [W8 reconstruction](../nfl/2026-12-21-phase6-training.md) verifies which
archived population reproduces the registered coefficients. Retain the request
for release-specific training records and point-in-time availability. A matching
offline fit alone cannot establish either. No observed pair was admitted.

The REV2 proxy reconstruction differs from the registered historical totals
by one decisive spread, two totals and two moneylines. Supply the original
row-level inclusion list and exclusion reasons, versioned market anchors
and the separately identified 2026 additions. Do not reconcile by selecting
a convenient subset of historical outcomes.

For moneyline, prioritize the original Weeks 1–7 selections and price
receipts. The [period fitting equations](../nfl/2026-12-21-phase6-training.md#moneyline-diagnostic--15571559-utc)
narrow a deletion-only hypothesis. Both periods still require authentication.
