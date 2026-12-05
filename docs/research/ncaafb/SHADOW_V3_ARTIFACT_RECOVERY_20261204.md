# Shadow V3 artifact recovery and numerical replay — 2026-12-04

## Finding and scope

The four manifest-referenced Shadow V3 files were recovered from the user's saved project artifacts. Every SHA-256 matches the original freeze manifest. A read-only mathematical replay reproduces all 61 saved three-outcome spread predictions with maximum absolute probability error **0.0** at parsed float precision.

This clears artifact recovery for this specific Week 12 release. It does not establish historical feature chronology, score verified outcomes, certify a general daily scorer, or complete a Champion/Challenger comparison.

The earlier branch check was limited to exact repository paths. Its broad statement that no artifacts were available was too strong. The files were absent at those Git paths but available in saved project artifacts. Commit-history text search also does not search every historical file's contents.

## Immutable sources

| Artifact | Persistent source ID | SHA-256 |
|---|---|---|
| Frozen 61-game source | libfile_940e7fc113308191ab28389072680782 | fca61cfa25ede6ca6374ddc1bf7f1de17d09f1d6adba3c3312855a516bb7a70a |
| Historical feature rows | libfile_eed8b4ea59f48191a2cbb102a61d7b71 | 3e9f0027c5e4e5a11aa1d373c07eef0df7712888dad63847ecf67bbf95f1ad30 |
| Frozen parameter audit | libfile_b20bb8d3f40081919a8ebb43c9196f15 | aee4ca9e0623199ce0f823e179a31e3f27e2d4cce12dfc8e724c243b5bc784f3 |
| Saved Shadow predictions | libfile_c02ee03063a081919bb5056b9659cd27 | d6313cff7d1fa3663ebaa07e32864f9165b7fbe09c2a9c5bb33bf11d17dd607c |
| Original freeze script | libfile_fb6032f5cbec8191943be047e8d14f5a | c791542d878414c6826556208b02b8268e09df106d8f389a34843b463038c189 |
| Original freeze manifest | libfile_f285bba8d3d881919ab7ddaf9296caf4 | 85a745eb7fc6a7e4975a747b5f0965ac3a24ecaac835e36130327655e99645b8 |

Raw sources remain in their persistent source location and the local working copy; they were not copied into public Git. Recovery does not imply import into the shared modeldata store. No modeldata import receipt exists for this run.

## Objective, release and method

Hypothesis: the recovered bytes are the exact dependencies of `NCAAFB-KEYAWARE-COHERENT-SLOPE-MLE-SHADOW-v3-20261119` and reproduce its frozen estimates without changing any archived file.

The verifier checks four manifest hashes and the original script hash, compiles only the six original mathematical function definitions, and never runs the original entry point, freeze clock or writer. It reproduces the recorded optimization using only the original 762 TRAIN_2018_2022 rows, then applies the manifest's frozen beta to the saved Week 12 quotes and slope differences. This optimization is a reproducibility check; no new fitted release is produced.

The original model uses sigma 15.803, key-3 multiplier 3.091 and key-7 multiplier 2.853. Its paired-price no-vig anchor is combined with the slope shift. The replay compares each game and team identity, all three probabilities, both side EVs, probability bounds/sums, quote-before-kickoff and freeze-before-kickoff chronology. Sources are rehashed afterwards.

## Quantitative results

| Check | Result |
|---|---:|
| Dependency hashes matching | 4/4 |
| Independent game identities replayed | 61/61 |
| Spread sides represented | 122 |
| Maximum absolute probability error | 0.0 |
| Both-side EV parity within 1e-10 | 61/61 games |
| Original optimization beta | 0.3930206998877582 |
| Reproduced optimization beta | 0.3930206998877582 |
| Integer spreads with explicit push probability | 35 |
| Positive Shadow sides at archived prices | 10 |
| Original Challenger non-Pass tiers | 2 |
| Original Champion non-Pass tiers | 0 |
| Training rows with quote timestamps | 0/762 |
| Training rows with feature timestamps | 0/762 |

The history file also contains 142 HOLDOUT_2024 rows and 67 FORWARD_2026_WEEK11 rows. Neither is included in the beta reproduction. No outcomes or additional independent observations were created by replaying opposite sides.

The manifest freeze is 2026-11-19 14:49:08.979391 UTC; the earliest kickoff is 2026-11-20 00:30 UTC. All saved quote timestamps are 2026-11-17 13:44:23.846721 UTC. The source declares completed Week 11 features with cutoff November 15, but that textual claim is not independent point-in-time verification. The saved predictions retain `NOT_AUTHORIZED_STALE_NOV17_PRICE`.

## Uncertainty and decision impact

Numerical parity is established for the recovered fixed cohort. Outcome accuracy, calibration, Brier/log loss, ROI and actual cash P&L are not estimated in this recovery check. Probability equality does not establish training chronology or rule out leakage in the historical source. The 10 positive sides describe saved prices; they are not new actionable wagers.

Champion comparison remains constrained by eligibility. Two saved source rows carry original Champion probabilities, while zero Champion tiers are non-Pass; those distinctions must survive a later adapter. No distinct Challenger 2 release was recovered.

B8 priority 4 advances to exact artifact recovery and numerical replay complete, with statistical validation open. B8 priority 8 remains Pending: verified result joins and an explicit supported common cohort are still required.

## Reproduction and validation

With the six original files above in one directory and NumPy/SciPy installed:

```sh
python3 scripts/research/ncaafb_shadow_v3_recovery_verify.py --source-dir /path/to/recovered/files
```

Local validation: two complete verifier runs passed, including the final CLI form, with NumPy 2.3.5 and SciPy 1.17.0. The committed aggregate receipt is [parity.json](evidence/20261204_shadow_recovery/parity.json). The previous branch head `2d7e5f9` passed GitHub Actions run 47372629176; new commit checks must be inspected separately.

## Next task

Join verified Week 12 finals to the 61 preserved game IDs, report missing/conflicting outcomes, then compare Shadow with the original market anchor and the two supported Challenger cases. Preserve the zero non-Pass Champion coverage and the distinction between stored probabilities and eligibility. Record feature/quote chronology limits and game-level paired uncertainty before drawing a model conclusion.
