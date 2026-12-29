# NHL price-specific totals replay and training provenance

December 28, 2026, 10:57–11:01 p.m. Central. PR #80 base b3584495c059524be5716e26e96789e990ef2b9c and main a49a4a255f3df1a775e8b55cc466081980d8decd.

The original OU_price schema 0 reproduced all 360 archived conditional Over probabilities and push probabilities. Maximum absolute errors were 4.91 × 10⁻¹¹ and 4.83 × 10⁻¹¹ respectively. The replay establishes numerical equivalence. The original forecast delivery time remains unknown for every exact board match.

| Season | Original paired rows | Role in replay | Decisive rows added to later training |
|---|---:|---|---:|
| 2021–22 | 1,347 | Seed | 1,283 |
| 2022–23 | 301 | Schema selection | 287 |
| 2023–24 | 0 | No workbook pairs in this archive | 0 |
| 2024–25 | 59 | Historical test | 0 |

## A later workbook repair changes the training population

Compare the [Gambling project V3 master](2026-12-29-nhl-original-training-sources.md) against the original segment package, keyed by physical game. Both have 6,551 games and agree on analysis week. All 1,707 archived two-sided workbook totals agree on line, prices and source row after numeric normalization. The V3 eligibility flags admit one additional pair. Only that row has different provenance for the Over and Under sides.

Seattle at Vegas on November 9, 2021 (2021020191) had Over 5.5 at +100 and a missing Under in workbook row 707. The V3 repair uses an unspecified book's SportsbookReview close of −110, source SBR-12467. A separately [archived Bovada board](../reproduction/nhl-2026-12-04/pre2023_gap_observed_under_2021020191.json) shows Under −120. Neither price identifies the missing original cell. Preserve the original blank, keep the two source records distinct, and exclude the extra pair from the frozen training replay. [Field disposition](../reproduction/nhl-2026-12-04/pre2023_original_field_disposition.csv)

## Four timing candidates

Of 24 price-specific totals on the 218 recovered boards, ten match the line and both prices. Six fail the team-history timing rule. All ten carry recorded week 1. The remaining four use the same early-season adjustment, −1.77591 percentage points relative to proportional no-vig Over probability conditional on a decision. Its fitted cell has 360 prior decisive observations. That count happens to equal the number of archived evaluation rows across seasons. The populations differ.

| NHL ID | Workbook row | Total | Replayed push probability |
|---|---:|---:|---:|
| 2024020005 | 2599 | 6 | 17.0551% |
| 2024020007 | 2601 | 6 | 16.9669% |
| 2024020019 | 2613 | 6 | 17.0726% |
| 2024020020 | 2614 | 6.5 | 0% |

The [ten-row comparison](../reproduction/nhl-2026-12-04/price_totals_timing.csv) links to the [board edition, market IDs and response hashes](../reproduction/nhl-2026-12-04/all_available_price_tracks.csv) by game and capture. Keep these four separate from the 357 structural timing candidates. [Original workbook delivery check](2026-12-29-nhl-four-workbook-delivery-leads.md)

## Method and checks

Run python price_totals_replay.py NHL_SEGMENT_CHAMPION_CHALLENGER_PACKAGE.zip NHL_ML_DIRECT_RECONSTRUCTION_PACKAGE_V3.zip from the reproduction directory with the paths to the two archives. The [replay](../reproduction/nhl-2026-12-04/price_totals_replay.py) verifies the [segment archive pin](../results/2026-12-22-nhl-segment-archive-identity.json) and V3 master SHA-256 17573bed423f4f428ce4603d868b370572abb1c9777f80c5bf8defa5f160b8a8. Output SHA-256 with LF endings is 36efba226fa848540b7a7e0362c7dce6c9ea1af0d904833d11b42de801efc7b3.

The [shared totals calculation](2026-12-29-nhl-structural-totals-replay.md) supplies prior-season fits, rest and scoring form through the previous league date. At each archived workbook line, normalize implied Over and Under prices, then apply the saved schema's hierarchical residual adjustment using phase, forecast gap and total band. Exclude tied totals from binary training and use only earlier seasons. Whole-goal push mass is the normal probability within half a goal of the line conditional on the latent score exceeding −0.5. Half-goal lines have zero push probability. Compare the adjusted probabilities, cell counts, mean and dispersion with the archived ledger. Both quote sides were checked against the selected Bovada market ID, response hash and capture timestamp.

An initial numeric-only source-row comparison failed on text identifiers. The corrected audit compares numeric workbook rows within the original paired cohort and checks the added row's mixed identifiers separately. The shared helper change reproduced the prior 4,198-game structural result and the identical 83-row timing ledger. Both unittest discovery runs passed, eight tests under docs/research/reproduction/nhl-2026-12-04 with test_*.py and 34 under scripts/research with test_nhl*.py.

No holdout-performance comparison or market return was computed. Clustering, multiplicity correction and sampling intervals apply to subsequent performance tests. The 2023–24 price-specific validation gap remains open. The original v0.1 definitions, dispatch and dated forecast issuance are still missing. No native holdout, model promotion, sizing or betting decision follows from numerical parity. Next audit the original ML and PL price inputs for mixed-source repairs before reproducing their archived fits.
