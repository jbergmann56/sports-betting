# NCAAFB historical feature provenance and SP+ paired benchmark — 2026-12-04

Read-only research, following completion of the 61-game primary finals ledger (cb433d260bc70e2b2089182f0121f294c8b791e3). Prior primary evidence carried forward; no new official-source requests.

Recovered frozen source (SHA256 fca61cfa25ede6ca6374ddc1bf7f1de17d09f1d6adba3c3312855a516bb7a70a), historical feature rows (3e9f0027c5e4e5a11aa1d373c07eef0df7712888dad63847ecf67bbf95f1ad30), frozen predictions (d6313cff7d1fa3663ebaa07e32864f9165b7fbe09c2a9c5bb33bf11d17dd607c), settlement rows (68125d68018c4453e6beded3b5321297912e3e491b2c7f3072699e7e84348816). All four checksums match prior documentation. One-to-one game-ID joins across all 61 source/prediction/settlement rows, exact lines and settlement prices, identical saved slope differences between source and predictions.

## Provenance

Training 762 rows (2018:133, 2020:48, 2021:297, 2022:284) and 2024 holdout 142 rows: all have slope differences; none have Z, stable game ID, game key, quote/scoring/kickoff timestamps. No duplicate year/week/game label within either cohort. No independent feature creation timestamp in these rows. The 904 historical rows cannot establish leakage-free training or holdout chronology.

Week 11 forward: 67/67 stable game IDs, game keys, slope differences and Z; 67/67 saved quote <= scoring < kickoff. Week 12: 61/61 quote <= scoring < kickoff and freeze < kickoff, 61/61 slope differences and Z, declared completed Week 11 feature cutoff Nov15; no independent feature-observation timestamp. Only one Week 12 source row has its original official-schedule flag set; later final verification is separate evidence. No overlap in Week 11 and Week 12 IDs.

Week 12 saved Champion/Challenger common spread probability coverage: 2/61; Shadow V3 61/61. No gate removal or new estimates. SP+ home-win and margin coverage 61/61. SP+ observations all precede kickoff but all postdate archived odds by 13.6199815094 hours. Comparison is descriptive and not contemporaneous.

## New same-cohort SP+ benchmark

No ties. Recompute home no-vig market probability from both saved American ML prices; max deviation from saved market probabilities 1.11e-16. SP+ win probabilities equal saved settlements. Use binary Brier and negative log probability assigned to observed class (no clipping; one SP+ 1.0 prediction was a home win). Resample paired game differences 20,000 times with replacement, NumPy seed 20261204, percentile intervals.

| Metric | Market | SP+ | Market minus SP+ | 95% paired bootstrap interval |
|---|---:|---:|---:|---|
| Binary Brier | 0.17264830772538023 | 0.1810114754098361 | -0.008363167684455814 | [-0.02395336772760109, 0.005302624356166916] |
| Binary log loss | 0.5269293708022651 | 0.5452353770128189 | -0.01830600621055363 | [-0.06102710460158957, 0.01923666434137628] |

Both intervals include zero. No stable ranking established. On the same 61 games the saved home-margin columns yield:

| Estimate | MAE | RMSE | Mean forecast minus actual |
|---|---:|---:|---:|
| Market center | 11.245746 | 13.933530 | 0.154364 |
| Shadow V3 | 11.090305 | 13.846393 | 0.137714 |
| SP+ | 11.798361 | 14.596502 | 0.257377 |

Margin summaries are descriptive, not spread probability scores; no implied SP+ cover probability fabricated. No refitting, new training, eligibility changes, cash P&L, modeldata import or production promotion. No software regression suite run; actual local pandas/NumPy audit completed. B5 and B8 remain partial. Next recover original as-of feature snapshots and historical mapping for the 904 rows; do not substitute end-of-season ratings. Expand comparison only when release-identical supported estimates and fixed comparable game populations exist.
