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

## Settlement-consistent empirical challengers (2026-11-28)

Two new research methods preserve the original mean-market-confidence weighting, slate-size buckets and raw count N/(N+50) shrinkage. Integer split projects each historical residual onto the target sum of constituent lines, divides fractional goals symmetrically between adjacent integers, and clips negative projected counts at zero. Parity matched restricts history to the target summed-line parity, then shrinks with eligible raw counts. Neither alters the frozen V14 source or V11 operational compatibility path.

Test: exact 850-date V14 regular ledger; season-forward folds train only on earlier complete seasons (2021 through year-1), predict 728 dates in seasons ending 2022–25. All models evaluated at the archived *sum of constituent lines*, not a fabricated direct Grand Salami quote. No actual price ROI claimed. Four methods x 728 dates = 2,912 records. Brier is sum of three outcome squared errors; log loss uses probability floor 1e-12. Comparison baseline is Poisson with mean equal to summed market total, NOT V15 fitted conditional count. V15 historical exact per-game as-of predictions are missing from this matched ledger; separate two-slate archived V15 comparison below.

| Method | Brier | Log loss | Impossible half-line pushes |
|---|---:|---:|---:|
| Original V14 | .547164 | .861237 | 352 |
| Integer split | .544422 | .825743 | 0 |
| Parity matched | .546364 | .829310 | 0 |
| Market-sum Poisson proxy | .544280 | .824207 | 0 |

Integer split versus original paired slate bootstrap Brier difference -.002742, percentile 95% interval [-.004746,-.000903]; versus parity -.001942 [-.006184,.002279]; versus Poisson proxy +.000142 [-.015694,.015855]. 10,000 resamples fixed seed 20261128; descriptive only, assumes dates independent, previously inspected historical data. Split loses to proxy in seasons 2023, 2024 and 2025. No superiority or promotion. Prior direct price audit remains sparse.

Full original history (no refit of V14) archived slate probability comparison: Nov23 GS 44.5, integer split O/U .569286/.430714, parity .560127/.439873, V15 .459416/.540584. Nov28 GS 82.5, split .525710/.474290, parity .520130/.479870, V15 .438693/.561307. All corrected models have legal zero push at half lines. These are retrospective method comparisons, not pregame signals. No approved betting tier, staking, Kelly or change to betsheet scoring.

Reproduction: `python -m gambling.models.nhl.gs_lattice_walkforward --package /private/NHL_UNIFIED_AUTHORITY_V14_PACKAGE.zip --output /private/walkforward.csv`. Independently executed local evaluation with the same integer-distribution code and archived rows. Repository driver and three synthetic invariant tests committed; full driver/CI acceptance pending. Initial V14 CI run 78 failed documentation gate (missing central model-authority change), golden replay passed; corrected central authority documentation without promoting a release.

## Original V13 recovery and matched V15 historical clone (2026-11-28)

Recovered original October 27 rollout archive from Library by dated ZIP inventory (previous title-index searches missed it). SHA-256 c6fadc43611f616b348b8e03983606901cca043d66277f045c00da50ba978e91 matches November 4 frozen authority source. Nested NHL_DAY0_CHAMPION_AUTHORITY_V13_PACKAGE.zip SHA 956ba6277040d78b9b88247c41db17dc80fed8cd80ce852efb7698c90d521f91; NHL_DB_DAY0_MARKET_COMPLETE_AUTH_V13.csv SHA ae2b264667e91ea1fc16e2b35ca9f840ff8624750cd6d84bc5f65ee10ae5df12, 6551 rows. Original 2023–24 regular ML-eligible rows: 2621 games/360 dates; exact training game-ID set, dates, season, moneyline prices, source fields and final margins versus V11 training_2621.csv. 612 no-vig decimal representations differ by at most 8.33e-17; identical five bins (489,754,684,494,200). Original-source recomputed PMF differs by at most 2.78e-17 from reconstructed frozen PMF, November 4 aggregate winner checkpoint by 1.12e-16. This closes original source recovery, not independent spread-contract checkpoint or forward certification; frozen V11 bytes unchanged. Original spread package listed but raw-byte access denied.

Recovered NHL_V15_JOINT_SCORE_ML_PL_RESEARCH_2026_10_27.zip SHA 744d8c91593d95b0f15c5fcbed5a01dd5b4544f09aa9661da2d5be1c10fe4f99; results/HISTORICAL_WALK_FORWARD_RESEARCH.csv SHA c7cf89895ad3dc02d7a3f3734833ef5b6b3d98b944413b53e8d61b60b32f4b43. Source report explicitly labels v15_oos_clone_mu a prior-season PoissonRegressor(alpha=10) refit, not original frozen forecast ledger; 3933 games, 373 observed archived totals inputs, 3560 retrospective Day0 proxy. All game IDs join V13. On 539 V14 regular dates in seasons ending 2023–25, exclude 2022-12-17 (12/13), 2024-01-18 (10/11), 2024-03-29 (0/1). Remaining 536 slates (3911 games, 373 observed, 3538 proxy) match complete V13 regular game-ID sets, dates, seasons, final sums, summed Day0 lines, and prior-season training labels. 49 slates have entirely observed constituent inputs per source classifications, not independently authenticated market snapshots. Aggregate clone means summed and evaluated as independent Poisson on same proxy line as prior V14/empirical evaluation. 2680 matched prediction records.

| Method | All 536 Brier | Log loss | Observed-only 49 Brier | Log loss |
|---|---:|---:|---:|---:|
| Market-sum Poisson proxy | .546512 | .834851 | .524854 | .778743 |
| V15 prior-season clone | .548725 | .837305 | .534493 | .788494 |
| Integer split | .562403 | .851445 | .539540 | .785991 |
| Parity matched | .563236 | .853317 | .542875 | .787898 |
| V14 reference | .565731 | .888719 | .540290 | .798151 |

Paired clone minus market-sum Poisson Brier +.002213, descriptive date bootstrap 95% [-.009715,.014463] (10000 samples, seed 20261128). Clone beats proxy in seasons ending 2023 and 2024, loses in 2025; no reliable advantage. Neither 536-date proxy sample nor 49-date observed-input subset is direct GS price history. No actual ROI, staking or model promotion. Original 2023–25 V15 historical scoring artifact remains unrecovered: Library V15 executed upgrade/C5-C6/Under65 validation packages listed but raw-byte access denied. Do not substitute clone for frozen V15.

Reproduction driver gs_v15_matched.py pins recovered original sources and prior 2912-row evaluation CSV SHA 98e1d7c2ae5af7a67505c9ea4cebad14b27aeda49153cf1bcc7f4a8912e72b33, validates entire slate IDs and chronology, and produces the matched ledger. Independent local audit executed; new committed CLI still needs execution acceptance. CI run 85 passed before this change. Source archives contain mixed research/account evidence and remain private. Next: seek exact V15 historical ledger and original spread scoring checkpoint; perform prior-season-only recency sensitivity and prospective slate validation without selection on held-out results.

The [November 14 pregame reconstructed margin forecast](../research/decisions/2026-12-22-nhl-nov14-margin-replay.md) now has an original-training-data replay across three winner outcomes and five spread displays. All agree at printed precision. The quoted original spread-contract gate remains open.
