# NBA Plan B close • December 26, 2026, 6 AM Central

Night 20261225. All nine slots have dated checkpoints. Continue unchanged [opening plan](PLAN.md) from a739a5ded11251ca9e497c376e5b7d56a049a0b0. Both 5 AM checks pass. [Draft PR #60](https://github.com/jbergmann56/sports-betting/pull/60) remains open for review.

## Final analysis • N25-03 descriptive early-season coverage

Hypothesis was that the nine November 6 candidates describe earlier-season coverage than the previously inspected November 22–23 cohort, whose teams had 14–18 prior games. [Closing protocol](CLOSE_PROTOCOL_0600.md), commit 53437e3f7228e44e25c33acfda6588af6b54f37f, preceded this calculation. The result is descriptive processed-history evidence with original availability unauthenticated.

Use the November 6 quote board from FIVE_SPORT_SCORING_SNAPSHOT_20261106.zip, archive SHA-256 09a2c9837121da564771beea093705cbe406bf790ebf6cea07708f44699813ef, and both processed histories from BOVADA_FIVE_SPORT_NOV7_RETRY_QUOTE_AND_SCORING_SNAPSHOT.zip, archive SHA-256 058914eb28849cedc4a376c1872622fd0b57bcb2864635d66691f76889ea7f2c.

R4 history SHA-256 f6be177725c5e5899fb53622b84781ac1604c47932871ab6455598537cc3bf3d; R3 history SHA-256 682aef95d8b77438fdc178b6c3ca26c606a43fdc6e1eab6e9085a49966dcf499. Quote-board SHA-256 e6bcbe6677141ff8f24f681d0e36d4ed95401b5234a639f271c705ec87cf9834.

Each history has 10,347 unique game records covering October 16, 2018–November 5, 2026. Read only date, season, game key and team identity. Count same-season 2026/2027 appearances strictly before November 6. No score, outcome, forecast, EV, cash or account fields analyzed. Include every board matchup, requiring distinct event IDs, exact team names and unique matchup identities. No fuzzy matching or performance exclusions.

First-ten coverage is 0–9 prior games for each team. Zero prior is reported separately. Exactly 10, 20 and 25 prior are separately counted without inferring model-transition behavior. Synthetic boundaries test these definitions.

| November 6 matchup | Away prior games | Home prior games |
|---|---:|---:|
| Portland at Los Angeles Lakers | 7 | 9 |
| San Antonio at Sacramento | 8 | 8 |
| Oklahoma City at Memphis | 8 | 8 |
| Philadelphia at Cleveland | 9 | 8 |
| Minnesota at New Orleans | 9 | 8 |
| Boston at Charlotte | 8 | 9 |
| Utah at Dallas | 8 | 8 |
| Washington at Atlanta | 8 | 9 |
| Toronto at Milwaukee | 8 | 8 |

All nine games and eighteen distinct teams match exactly. Both processed model histories give identical prior counts. Histogram is one team with seven prior games, twelve with eight and five with nine. First-ten coverage is 18/18 team appearances and 9/9 matchups. Zero-day, exactly-ten, twenty and twenty-five-prior coverage are all zero.

This adds nine descriptively classified candidate games. It does not add evaluated or admitted games, confirm official historical completeness or authenticate original input availability. Compared with the prior late-November source, these processed histories describe the sought earlier stage, while original-input and fit/selection provenance remain open.

## Model identity, timing and decision

Frozen releases remain NBA_R3_20261029, NBA_R4_V27_20261030 and NBA_V3_FULL_MARKET_20261122. The recovered package stored labels are NBA_AUTHORITATIVE_R3_20261029 and NBA_PREVIOUS_PRODUCTION_R4_20261030. Both core hashes, shared coefficients and corrected master matched the established pins at 1 AM.

November 6 recorded quote captures span 21:57:05.950647–22:04:41.160960 UTC. R4 froze 22:11:50.257752 UTC and R3 22:11:53.081143 UTC, preceding recorded starts by at least 108 minutes. All 54 forecast rows retain USER_BOVADA_UNTIMESTAMPED. Those times and model labels do not establish exact quote consumption or original feature availability.

Both November 7 manifests identify input hash ff540ad573c71f04d05a7d18a32b8dd00747959080349522f53a4f4d9afe0700. Neither retained processed history nor either declared reconstruction matches it. Original November 6 bytes are not certified by a later manifest.

Decision is to retain the nine games as descriptive early-season candidates and advance a separately preregistered reconstruction/parity analysis. No new calibration, error, Brier/log-loss, confidence interval, return, Kelly, prospective or actual cash-P&L metric was estimated tonight. New evaluated games and new reproduced forecast values remain zero. Certified untouched OOS remains zero.

Prior evidence remains 56 retrospective game identities, 336 reproduced forecast values and 3,136 reproduced features in separate 17-, 28- and 11-game samples. December 14 n=11 R3/R4 margin MAE remains 10.7453/10.8561, RMSE 13.7484/13.8718, Brier 0.19660/0.22421 and log loss 0.57735/0.63490. These are earlier results, not tonight's new evidence. No pooling or new superiority claim.

## Tests, artifacts and reconciliation

Function scripts/research/nba_nov06_early_coverage.py, commit 0a07a6890e7700cfb4aa9e412b2d3fc5390a97b4, SHA-256 f64cbaa957224e0b6d81225fc47b5a49795ee4c722022ddc5b124511e8986090.
EARLY_COVERAGE_0600.json, commit 93b130acc40cc085b61240a227cb624ccd7c94a9, SHA-256 82d928042a3a7ce1d2d4f623ec3df940fd6486797ee82146582a1843127e08e4.
RECONCILIATION_0600.json, commit 80c8e9f094dc0dffcd004e916ae2c6fa13315050, SHA-256 7f78dc70bc52dc279961b79ae6bebae0817e2652b2e2941a3fed2d273da1db9c.

Call validate(November6_archive_path, November7_archive_path), then serialize sorted keys, indent 2 and trailing newline. Repeat calculation, unchanged source fingerprints, exact lane count equality, six positive boundary fixtures and four rejection fixtures pass. Rejections cover duplicate histories, duplicate board entries, candidate/future history and unknown aliases. Positive fixtures cover zero, one, nine, ten, twenty and twenty-five prior games.

Closing reconciliation verified eight earlier aggregate SHA-256 pins and all sixteen CI checks at eight prior checkpoint commits. The first directory read used a trailing slash and returned no parseable JSON; retrying the canonical directory path succeeded. No evidence relies on that failed request. New publication readbacks passed. Final closing-head CI is checked after publication.

The opening-to-protocol diff contains 33 commits and 33 research files. Closing analysis adds four files/commits, bringing this night to 37 commits and 37 changed research files, subject to final published-head diff verification. These counts describe repository work, not model evidence. Protected and operational paths have no changes in the research diff. Standing detailed reporting remains in docs/engineering-policy.md.

## Full plan status and next task

N25-01 complete for the saved-run catalog. N25-02 partial with forecasts, frozen package, processed histories and original input fingerprint recovered; original receipt/byte provenance remains blocked. N25-03 descriptive prior-game coverage complete for this step; original feature/forecast parity and OOS certification remain pending. N25-04 initial ledger discovery complete. N25-05 complete with this close and final publication verification.

Formal Plan B remains MOD-01 in progress and FEAT-01 partial. EXT-01–10, MOD-02–09, FEAT-02–11 and SIZE-01–09 pending. Zero of 39 tasks complete, one in progress, one partial and 37 pending. No formal task was completed by source-discovery or descriptive substeps.

Exact next analysis task is to preregister a provenance-limited R3/R4 parameter and feature replay for the nine November 6 candidates using each lane's retained processed history, verified frozen code/coefficients and archived forecast outputs. Compare original forecast values only after defining parity tolerances and chronology constraints. Keep the processed-reference reconstruction label, identify any mismatch and avoid outcome evaluation until separate source/outcome gates are met. Continue original receipt recovery when a new identified source appears; avoid repeating these closed filename searches without new evidence.

Blockers remain original November 6 source history and provider receipts, original fit/selection provenance, authenticated historical clocks, representative zero-day and transition-boundary validation, 33 bridge exact-key gaps and missing original receipts for 47 inspected bridge records. No immediate user action is required for the identified next replay step.

## Overnight summary

| Verified slot | Unique work and result |
|---|---|
| 10 PM | Inventoried 21 NBA saved runs; none had a recorded cutoff before November 22 |
| 11 PM | Inventoried 396 earlier score rows; 111 exact-label market pairs across 37 game keys; identified archive leads |
| Midnight | Recovered both November 6 forecasts with exact ledger hashes; nine board identities and 27 paired markets matched |
| 1 AM | Verified both frozen scorer cores and shared coefficient/master hashes; identified distinct base histories |
| 2 AM | Audited retained history metadata; no exact earlier input; sixteen selected history hashes have matching stored lengths/counts |
| 3 AM | Recovered two processed histories through November 5 and the later manifest's original-input hash; 52 added games, 82 R3/R4 numeric score differences |
| 4 AM | Tested two bounded source serializations; zero original fingerprint matches |
| 5 AM | Searched seven original receipt dates; zero exact/nearby matches on inspected metadata/archive surfaces |
| 6 AM | Described nine first-ten-game candidates with 7–9 prior games; reconciled the night and preserved all limitations |

All nine checkpoints are present. No checkpoint is missing, failed or unverified. The two reconstruction identity tests failed as research findings; execution/validation tests passed. Auxiliary exploratory failures were corrected or stopped and not counted as evidence. Intervening nights December 22–24 remain unverified from the opening checkpoint and are not counted here.

Most important finding is the nine-game earlier-stage candidate cohort described by both processed histories, improving descriptive coverage beyond the prior 14–18-game cohort. Count it once. The 37 metadata game keys, 52 history additions, repeated market rows, two history lanes and later November 7 forecasts are not additional evaluation games.

Tonight added zero evaluated games, zero reproduced forecast values and zero certified untouched OOS games. No promotion or operational scoring change is supported. Carry the nine descriptive candidates into the preregistered replay, with original provenance and final-fit gaps explicit.

Frozen R3, R4, V3, Plan A scoring, release roles, tiers and sizing are preserved. No merge, runtime or database change. Raw/private/account data remain outside public Git.
