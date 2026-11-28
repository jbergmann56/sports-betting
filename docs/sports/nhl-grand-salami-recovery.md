# NHL Grand Salami original authority recovery — 2026-11-28

## Source recovery and scope

Recovered exact local private source package `NHL_UNIFIED_AUTHORITY_V14_PACKAGE.zip` (October 12, 2026). SHA-256 `535487cda369273e0367500c50be8434372782e62b3c01318009b1e2a7d85147`. Byte-identical to the nested V11 source archive. Independently retrieved original V14 workbook and authority status document from ChatGPT Library; workbook and markdown hashes match the ZIP. Original V14 JSON specifies `NHL-GS-DAY0-AUTH-V1-2026-10-12`, benchmark summed individual-game totals, mean daily market confidence weighting, raw bucket count shrinkage N/(N+50), Lean-only historical scoring authority. Original frozen program not recovered; this is a numerical replay reconstruction from original source data and documented formula.

| Source member | SHA-256 |
|---|---|
| NHL_MODEL_AUTHORITY_STATUS_V14.md | 9dac8f63e21e6fb47a20966a2471b66a40e0c19fba899325677f904ec98b0d55 |
| NHL_MODEL_AUTHORITY_V14.json | 4db1e217587d762df9f4c11bf7d26e10f225f0555e3f703c9d3e4a8923eacb24 |
| NHL_GRAND_SALAMI_DAILY_HISTORY_V1.csv | bbb0a6944bae7c4993079d842c3d28732ff9e9e5ccec6ccfc68c1d67f99eae4e |
| NHL_GRAND_SALAMI_BUCKET_STATS_V1.csv | 59d7321a37297ea1f4fea27c9acc8fe2979bdd4ad9e84f6d803fab202b126f6a |
| NHL_GRAND_SALAMI_DIRECT_LINE_AUDIT_V1.csv | 2e3ad1432687ea3cf2b7b511595f9c12adc6c2f884a15f43fc52e50ec63eb385 |
| NHL_GRAND_SALAMI_WALKFORWARD_V1.csv | 65c84c9d8679c7faa8953e84266cc32d407a46840686c739f9d85d9857598f22 |
| NHL_UNIFIED_AUTHORITY_V14.xlsx | 5e84eaf44f91ac2d765b11aaaf0418b7d0cef8401037e66162f27781391083e7 |
| NHL_V13_2026_RUNNING_AUDIT_2026-10-12.xlsx | b6ba354230c0305cdc3ad21fa16f3ea395fcee45edb4eec30af4436a1c85e492 |

The original daily ledger has 1,077 dates: 850 regular-season dates (6,112 games, 2021-01-13 to 2025-04-17) and 227 postseason dates excluded from the original fitted reference. Five bucket counts 170,250,163,173,94; confidence weights sum to 581.2489912864913. Independent local computation reproduces every archived bucket count, effective days, weighted mean, weighted population SD and three probabilities at delta 0 exactly. October 10 retrospective checkpoint (14 games, sum 85.5, GS 87.5, delta 2) reproduced exactly: P(Over)=0.4648287726477631, P(Under)=0.5137226355339212, P(residual equality)=0.02144859181831569. This verifies the original mathematical method, not economic validity.

## Critical settlement defect

A final total of integer goals cannot push at a half-goal GS line. Original V14 residual equality pools different historical sum-line parities; October 10's archived model assigns positive push probability to 87.5. It does not define a coherent final-goals lattice for every target line. Do not change the frozen historical algorithm or silently interpret residual equality as a legal push. `gs_v14_replay.py` exposes the exact original reconstruction as research-only and explicitly flags inconsistent half-line pushes, no settlement certification, no authorized stake, no adjusted Kelly. Do not replace V11's Poisson challenger or add new approved betsheet tiers until separate coherent-lattice challenger validation and review.

## Identical archived slate comparison (probability only)

All records here use saved constituent total lines and the same aggregate contract as the existing V11 archived replay. No new odds, outcomes or forward prediction. The original equality mass is not legal push probability at these half lines.

| Date | Games | Sum | GS line | Original O / U / equality | V15 Poisson O / U / push |
|---|---:|---:|---:|---|---|
| 2026-11-23 | 7 | 43.5 | 44.5 | .5553719205064982 / .4167993721907897 / .027828707302712134 | .4594155028664419 / .5405844971335582 / 0 |
| 2026-11-28 | 13 | 82 | 82.5 | .5207515944172384 / .46933202039277355 / .009916385189988107 | .43869338050701173 / .5613066194929882 / 0 |

Nov23 saved paired prices -115/-105, board SHA da13f2ee752ba5a6ba5e3f6bd4f971f234da09f15c53761a58aea812065005dd; saved GS CSV SHA b5cc73a7fe3cc10e8c46f69366a697e1314e1f0331ba2e97c112ddba9ace4475. Nov28 saved paired prices -120/+100, board SHA 9073f614125c697479a79e824a887d1aa8dbdc2eb671fc482df1251d9f3b4b34; saved GS CSV SHA e34b8a216d2e6ffd3f0058cd49e0756780c80db04710904218c885b1d091e410. The V14 direct quote audit has only ten examples and inadequate paired priced evidence for ROI. Do not claim profitability from these two comparisons.

## Margin distribution / spread / winner

The November 4 authority addendum (SHA 0cade6dbcdf56aacb16f2cf8c42c420512365d302b27c02ff61042f6785428c7) documents five bins [0,.35,.45,.55,.65,1], clipped away-minus-home goal margin support [-12,12], N/(N+100) shrinkage, convolution, original 2022-23 and 2023-24 seasons. V11's recovered training_2621.csv contains 2,621 games over 360 dates (1,311 and 1,310 by season); counts 489,754,684,494,200. Reconstruct PMFs from these rows: maximum absolute difference from V11 frozen PMFs 2.7755575615628914e-17. Convolving the original four November 4 inputs reproduces three probabilities to within 5.551115123125783e-17 of the frozen checkpoint. Both ML and spread use the same distribution at different thresholds. The V11 PMF is explicitly labeled reconstructed from equivalent count and replay, not original bytes. Original November 4 source points to NHL_DB_DAY0_MARKET_COMPLETE_AUTH_V13.csv inside NHL_DAY0_CHAMPION_AUTHORITY_V13_PACKAGE.zip in NHL_DAY0_PRODUCTION_ROLLOUT_OCT27_2026_10_26.zip; original ZIP checksum from freeze c6fadc43611f616b348b8e03983606901cca043d66277f045c00da50ba978e91. Not located via targeted Library/Drive search. V11 reconstructed source is NHL_ML_DIRECT_RECONSTRUCTION_PACKAGE_V3.zip, SHA 508bde322897706e25da16e6ccc4f13c4c863caa06382a3cee9e6be10ac65bd2. Original spread quote checkpoint still missing. Do not claim exact source-byte or spread parity.

## Run and remaining gates

`python -m gambling.models.nhl.gs_v14_replay --package /private/NHL_UNIFIED_AUTHORITY_V14_PACKAGE.zip`

Private source bytes remain outside public GitHub. Prior capture CI run 73 passed. Independent local numerical check used actual package; new replay module and four synthetic tests are committed, current CI pending. No SQLite migration, model promotion, refitting, or modification of V11 betsheet outputs. Next: reproduce original spread quote checkpoint if available; separately research coherent totals lattice, compare against V15 on same chronological held-out slates with actual quote evidence, and review before integration.
