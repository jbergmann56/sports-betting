# NCAABB Plan A | January 1 night | January 2, 2027 at 6 AM Central

## Close design

Follow the [opening plan](2027-01-01-ncaabb-night-plan.md). Independently reconstruct weekly contributions from the archived cohort and repeat all three block designs using block sums. Check seasonal and shift intervals, empty draws, adverse counts and decisions. Compare component and deletion estimates to the same game data. Reconcile scheduled slots against their reports, hashes and GitHub checks.

Additional support diagnostic within the planned verification. Compute the exact distribution of distinct active weeks represented per draw by counting unions of block supports. Report expected distinct weeks and the probability of at most two, including zero, as concentration measures only. No new decision threshold.

## Decision

The relative advantage of reducing spread confidence weakened in 2025 versus 2024. Both losses support the shift under all three block designs. Versus 2023, the positive point estimates survive every informative deletion but the adjusted intervals include zero. The four-way criterion failed. Keep V4 frozen and V5 in shadow. The 2025 sample alone supports no change in either direction.

[Support](2027-01-02-ncaabb-06-support.csv) · [Decision checks](2027-01-02-ncaabb-06-decisions.csv) · [Analysis](../../../scripts/research/ncaabb/spread_calendar_close.py) · [Tests](../../../scripts/research/ncaabb/test_spread_calendar_close.py) · [Draft PR 78](https://github.com/jbergmann56/sports-betting/pull/78) · [Prior close](2027-01-01-ncaabb-06-close.md)

### New at close

Each draw uses 21 positions, but many are empty or repeated. Count ordered combinations of start positions exactly, combining contributing weeks by set union. The expected number of distinct weeks increases slightly with triples while the chance of concentrating on very few weeks also rises. These probabilities concern calendar support only. They cannot attribute the score shift to a particular cause.

| Season | Active weeks | Expected distinct, pairs / triples | At most two, pairs / triples | At most two, nonwrapping pairs |
|---|---:|---:|---:|---:|
| 2023 | 9 | 5.85 / 5.94 | 2.217% / 3.804% | 1.630% |
| 2024 | 11 | 7.15 / 7.26 | 0.419% / 1.135% | 0.261% |
| 2025 | 10 | 6.50 / 6.60 | 1.007% / 2.135% | 0.687% |

Each year has 350,277,500,542,221 possible circular pair draws, 215,040,000,000,000 nonwrapping pair draws and 1,801,088,541 triple draws. Empty mass for a comparison is the probability either season lacks support. For 2025 versus 2024 this rose from 0.04135% to 0.38169% under triples. For 2025 versus 2023 it rose from 0.1202% to 0.8193%.

### Reconstructed results

| 2025 minus | Score | Shift | Previous independent-week 97.5% | Adjacent pair 97.5% | Pair adverse 99% upper |
|---|---|---:|---:|---:|---:|
| 2024 | Brier | +.001442 | [.000225, .002730] | [.000318, .002916] | .3636% |
| 2024 | Natural log | +.002888 | [.000451, .005468] | [.000636, .005840] | .3630% |
| 2023 | Brier | +.003189 | [.00000234, .006507] | [−.001197, .006450] | 3.0609% |
| 2023 | Natural log | +.006423 | [.00002120, .013090] | [−.002396, .012975] | 3.0480% |

Use broader segmentation dropping venue and 28-day slope agreement versus V4 Segment_Rule. Take broader minus V4 loss, then confidence reductions minus increases within each Monday week weighted by TA/(T+A) for the two counts. Negative favors reductions. Compare 2025 minus the earlier year. Reuse the same 5,849 of 8,977 D1 games throughout. Use previous results and prior-season estimates, safe Week 8+ and opposing pre-tip spreads. Exclude prior phase, pushes, ties, side switches, unchanged probabilities and weeks lacking both directions.

| Shared dates | Eligible | Reduced / increased | Parent pre-tip seconds | Brier [95%] | Log [95%] |
|---|---:|---:|---:|---:|---:|
| Jan 8–Mar 5 2023 | 2,972 | 925 / 929 | 21–29,002 | −.002804 [−.005414, .000447] | −.005652 [−.010898, .000885] |
| Jan 7–Mar 16 2024 | 3,049 | 1,551 / 467 | 81–14,782 | −.001057 [−.001802, −.000335] | −.002117 [−.003608, −.000672] |
| Jan 12–Mar 16 2025 | 2,956 | 1,294 / 683 | 201–65,062 | +.000385 [−.000218, .001330] | +.000771 [−.000438, .002664] |

Rebuilt from the archived cohort using separate direction means, reciprocal weights and sums per block. For each design draw 500,000 samples per year using PCG64 seed 20270101, years independent in ascending order, ten pairs plus a singleton or seven triples. Use supported draws for intervals, Bonferroni adjustment across two baselines per score. Require all four positive lower limits and one-sided 99% Wilson upper bounds below 1.25% for nonpositive or unsupported draws. Wilson bounds describe simulation precision. Rechecked prior enumeration decisions against that cutoff without recomputing score histograms. The present exact count concerns distinct-week support. Repeated teams, limited weeks, different movement profiles, historical reuse and overlapping deletion samples limit generalization. No new calibration, untouched validation, prospective evaluation, executable ROI, Kelly or cash evidence.

## Overnight reconciliation

[Plan](https://github.com/jbergmann56/sports-betting/commit/a1c91e04b5798a538885627c3b9ed708da8d1081) recorded first. Nine of nine scheduled slots verified. No failed, missing or unverified slots. The 11 PM continuation counts within that slot. The December 28 M6c handoff was previously completed and contributes no slot or new observation here.

| Central | Item | Verified outcome |
|---|---|---|
| 10 PM | [M10a](2027-01-01-ncaabb-22.md) [074059d](https://github.com/jbergmann56/sports-betting/commit/074059df8dfdb92c52a74a3e2d7c0161656e534f) | Both paired scores pass only against 2024. |
| 11 PM | [M10b](2027-01-01-ncaabb-23.md) [c0f4b2d](https://github.com/jbergmann56/sports-betting/commit/c0f4b2defc03aa8539ef226a931ef4061b8b28a7) and [boundary check](2027-01-01-ncaabb-23-boundary.md) [0300bcb](https://github.com/jbergmann56/sports-betting/commit/0300bcbaf75ffabfea237606ba3fb4a8760d6982) | Enumerated worst-case Brier adverse rates .34568–.34588% versus 2024 and 2.98303–2.98347% versus 2023. Simulation uncertainty cannot reverse the decisions. |
| Midnight | [M10c](2027-01-02-ncaabb-00.md) [9acd49b](https://github.com/jbergmann56/sports-betting/commit/9acd49b1a5e8686c9afdcce52a705f66a16a9af6) | Nonwrapping Brier lower limits +.000359 and −.000800. Decisions unchanged. |
| 1 AM | [M10d](2027-01-02-ncaabb-01.md) [328c320](https://github.com/jbergmann56/sports-betting/commit/328c3203c3d596968ba7c8699831a7f1a56ba539) | Triple Brier adverse rates .998% and 6.228%. Only 2024 passes. |
| 2 AM | [M10e](2027-01-02-ncaabb-02.md) [8283e74](https://github.com/jbergmann56/sports-betting/commit/8283e741ed9241805ee3bf003d66451350bfa452) | Versus 2024 Brier linear +.001517 and squared −.000075. Linear exceeded signed remainder on both scores and comparisons. |
| 3 AM | [M10f](2027-01-02-ncaabb-03.md) [8c84b4c](https://github.com/jbergmann56/sports-betting/commit/8c84b4c6b4cf698eaf016cbbfe17df60274027e0) | Starting-confidence term rose .000418 and .002855. Outcome changes uncertain. |
| 4 AM | [M10g](2027-01-02-ncaabb-04.md) [16aa0ca](https://github.com/jbergmann56/sports-betting/commit/16aa0ca1b18e28aceaf702803732a852677a94e8) | All 23 and 21 active single-season windows preserved shifts. Omitting Jan 13–26, 2025 moved 2025 alone to −.000007 Brier and −.000015 log. |
| 5 AM | [M10h](2027-01-02-ncaabb-05.md) [f9c6bab](https://github.com/jbergmann56/sports-betting/commit/f9c6bab3de7d39bbf4c4ddac0b442a9dcda33699) | Both scores positive in 12/12 active matched windows per comparison. Maximum Brier attenuation 30.47% and 43.90%. Matching month and day agreed. Leap-day test fixture corrected before completion. |
| 6 AM | Close | Verified decisions, support and coverage. Corrected the closing verifier's attribution orientation before export. No historical evidence changed. |

### Provenance and audit

Rechecked main c625a82c7f75f6611c3dc492f4d9a2985f1bd884, draft head f9c6bab3de7d39bbf4c4ddac0b442a9dcda33699, the opening plan and nine pre-close reports against their GitHub commits. All 20 earlier workflow checks and 29 recorded artifact hashes passed. JOB_SCOPE_RULES.md already references the project reporting policy.

NCAABB_V4_COMPLETE_PACKAGE.zip (libfile_a9f877c956448191bfbfdf9cfe17724b, SHA-256 e02a0a4a128fd6879e549fff292f7f115da28194ae7c3ba0312a429d23a6924c) supplied the cohort. [Ledger evidence](2027-01-02-ncaabb-03.md) traces NCAABB_DB_CLEAN_REBUILT_2021_2025.csv (29,008), SPREAD_CORE_OUT_OF_FOLD.csv (22,697) and 21,593 V4 spread checks. Searches of [Clean NCAA Dataset Modeling](https://chatgpt.com/g/g-p-69f09a5b720c8191bd605c0001167452/c/6ac3c75f-3ac0-83e9-8945-7099aac7162d) and [NCAABB bet Modeling](https://chatgpt.com/g/g-p-69f09a5b720c8191bd605c0001167452/c/6ac4fa4c-3c50-83e9-af27-6abbe7ce2a55) returned partial October 5–6 evidence on NCAABB_DB_Gamble_Excel2.xlsx CB_Results cleanup, missing 2025 reconstruction and discovery instructions. Prior SRS through Week 7, pregame current from Week 8, postseason above 90. Prefer observed weeks, 22,481 inferred codes and seven conflicting regimes excluded from SRS fitting. NCAABB_INITIAL_MODEL_V1_ANALYSIS.md line 11 documents 2022 tuning and 2023–24 chronological validation with fit through 2024 reserving 2025. NCAABB_V4_MODEL_REVIEW.md lines 13–15 document subsequent inspection and separate through-2025 refit. Discovery instructions do not prove learner membership. Complete chats, exact membership, publication timestamps and paired 2024–25 executable prices remain unverified.

Reproduce with spread_calendar_close.analyze(Path(package)), exporting both frames with to_csv(index=False), PYTHONPATH=.:legacy_models/ncaabb_v4:scripts/research/ncaabb and OPENBLAS_NUM_THREADS=1. Reproduced 30 intervals and 12 shift decisions, 85 component point estimates, 60 single-season windows and 640 matched rows at 1e-12. Both CSVs matched byte for byte. The first check used raw signed movements for the weekly product. Orienting movement and cover to the original predicted side restored the archived split and passed a complement test. Ran python -m unittest scripts/research/ncaabb/test_spread_{equal,calendar}*.py tests/test_ncaabb*.py tests/test_research_path_guard.py. 315 passed including four new tests, two external adapters skipped without GOLDEN_EXTERNAL_DIR and pinned environment. python -B -m gambling audit integrity OK and zero foreign-key errors.

### Carryforward

No saved files modified since 5 AM at review. Rechecked libfile_9f19703d4d988191ab1d661129f15713, two source CSVs, four scorer pins and prior bytes. [November 1](2026-12-14-ncaabb-prior-rating-reproduction.md) previously passed 365 × 8, maximum error zero at 1e-9. A7/A12 remains partial at 157 UTC cutoffs. Prioritize November 8–10 eligibility, original week codes, publication times, 28-day histories, independently timed builds and quote-linked forecasts. A9-S3 lacks 763 pre-tip event-side prices December 22, 2025–January 10, 2026. M3q–M10h complete where supported. M8e lacks comparable 2024 games. If sources remain unchanged, next quantify how much adverse probability comes from draws with at most two contributing weeks in either year, keeping the original unconditional decisions and all draws. No new exclusion, refit or authorization.

### SHA-256

```
e87dbf34a891a3bd6775cbe0661120daf7f88979e751ddb4f9027e2bc61a9663  docs/research/implementations/2027-01-02-ncaabb-06-support.csv
433af67774e0d751a8ba853a04cdfe18ef56c07bbdc97f816554b9327f1486f3  docs/research/implementations/2027-01-02-ncaabb-06-decisions.csv
cbbc231b8f99cca2d3bbcf7820e5aab3941974ee2a1d8a47e22e8b595e0268ae  scripts/research/ncaabb/spread_calendar_close.py
0ed897dbb20203c52ac301ddc379cd8805050aa646421487c8f3c9b60f87afde  scripts/research/ncaabb/test_spread_calendar_close.py
```
