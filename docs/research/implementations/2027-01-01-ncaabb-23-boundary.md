# NCAABB Plan A | January 1, 2027 night | 11 PM Central continuation

[Opening plan](2027-01-01-ncaabb-night-plan.md) · [M10b](2027-01-01-ncaabb-23.md) · [Draft PR 78](https://github.com/jbergmann56/sports-betting/pull/78)

## Timing clarification recorded before calculation

The 11 PM scheduled slot already has verified M10b artifacts at c0f4b2defc03aa8539ef226a931ef4061b8b28a7 and a Page entry. Run history identifies the 11:33 PM continuation with that same slot. Count M10b once, two of nine slots through 11 PM, no missed slots. All three artifact hashes and both checks passed. Main c625a82c7f75f6611c3dc492f4d9a2985f1bd884 unchanged.

Start M10c with nonwrapping count bounds in this continuation. Keep the midnight M10c checkpoint for independent simulation and interval verification. No change to the hypothesis, sample, estimand or decision criteria. Compare ten uniform pair starts from 20 adjacent pairs plus an independent uniform singleton from all 21 positions with M10b's circular draws. Preserve both endpoints, even though both have zero weight. Use the same 5e-8 bin width, conservative adjacent-bin treatment and 1.25% cutoff. Compare changes in the supported tail and missing probability separately. At midnight use M10a's 500,000 draws per year and seed 20270101 with separate start and singleton ranges, paired across losses, and verify against these counts.

## M10c boundary counts

Dropping the empty pair that connects the last week with the first lowers all four adverse frequencies. Both losses still support a smaller relative benefit of lowering confidence in 2025 versus 2024. Neither supports that conclusion versus 2023 under this test. Keeping neighboring weeks together explains more of the difference from [independent resampling](2027-01-01-ncaabb-06-tails.csv) than this endpoint convention does. Dependence between weeks remains an assumption. The 2025 preference alone remains uncertain.

[Results](2027-01-01-ncaabb-23-boundary.csv) · [Code](../../../scripts/research/ncaabb/spread_calendar_boundary.py) · [Tests](../../../scripts/research/ncaabb/test_spread_calendar_boundary.py) · [Circular reference](2027-01-01-ncaabb-23-counts.csv)

| 2025 minus | Score | Shift | Circular adverse % | Nonwrapping adverse % | Nonwrapping supported only % |
|---|---|---:|---:|---:|---:|
| 2024 | Brier | +.001442 | .34568–.34588 | .24266–.24282 | .21988–.22004 |
| 2024 | Log | +.002888 | .34557–.34566 | .24257–.24265 | .21979–.21987 |
| 2023 | Brier | +.003189 | 2.98303–2.98347 | 2.56799–2.56840 | 2.49620–2.49661 |
| 2023 | Log | +.006423 | 2.96657–2.96680 | 2.55275–2.55296 | 2.48095–2.48116 |

Ranges rounded outward. Adverse counts nonpositive shifts plus draws with no positive weight for either season. Supported only conditions on both seasons having positive weight. Joint unsupported frequencies fell from 0.04135% to 0.02283% against 2024 and 0.12023% to 0.07363% against 2023. Even treating every unsupported draw as positive leaves the 2023 nonpositive share above 2.47% for both losses. These are bootstrap frequencies, not p-values.

Each endpoint occurs in one of 20 possible pairs, each interior position in two. Including the independent singleton, expected appearances are 10/20 + 1/21 = 0.547619 for endpoints and 20/20 + 1/21 = 1.047619 for interior weeks, compared with one each under circular sampling. All active weeks are interior. Removing one empty start increases their expected appearances equally without changing the original point estimates. Nonwrapping enumeration covers 20^10 × 21 = 215,040,000,000,000 ordered draws per season. Exact integer counts use pair multiplicities and all singleton positions. Integer cross-season comparisons bracket equal and adjacent bins. Finer bounds nest inside those at 1e-7.

## Population, sources and limits

Rechecked [M9a](2026-12-31-ncaabb-22-weeks.csv) and [M9b](2026-12-31-ncaabb-23-weeks.csv) against the [archive reconstruction](../../../scripts/research/ncaabb/spread_calendar_cell_loss.py) to 1e-12. NCAABB_V4_COMPLETE_PACKAGE.zip (libfile_a9f877c956448191bfbfdf9cfe17724b, SHA-256 e02a0a4a128fd6879e549fff292f7f115da28194ae7c3ba0312a429d23a6924c) includes training_cache/NCAABB_DB_CLEAN_REBUILT_2021_2025.csv (29,008 games), SPREAD_CORE_OUT_OF_FOLD.csv (22,697) and V4 walk-forward scoring and prediction ledgers supporting 21,593 spread checks. Earlier results, previous-season estimates, D1, safe inferred Week 8+, opposing pre-tip spreads. Exclude prior phase, pushes, unchanged probabilities, ties, side switches and weeks without both directions. Compare broader groups dropping venue and 28-day slope agreement against archived V4 Segment_Rule. Subtract loss change among increases from change among reductions toward 50% within Monday weeks. Weight by TA/(T+A) using direction counts.

| Dates | Eligible | Reduced / increased | Active weeks | Parent lead seconds |
|---|---:|---:|---:|---:|
| Jan 8–Mar 5 2023 | 2972 | 925 / 929 | 9 | 21–29002 |
| Jan 7–Mar 16 2024 | 3049 | 1551 / 467 | 11 | 81–14782 |
| Jan 12–Mar 16 2025 | 2956 | 1294 / 683 | 10 | 201–65062 |

Same 5,849 games of 8,977 eligible. Repeated teams, few active weeks, different adjustment profiles and retrospective reuse constrain generalization. Searches of [NCAABB bet Modeling](https://chatgpt.com/g/g-p-69f09a5b720c8191bd605c0001167452/c/6ac4fa4c-3c50-83e9-af27-6abbe7ce2a55) and [Clean NCAA Dataset Modeling](https://chatgpt.com/g/g-p-69f09a5b720c8191bd605c0001167452/c/6ac3c75f-3ac0-83e9-8945-7099aac7162d) returned partial October records about V4 and week conventions. [M6c](2026-12-28-ncaabb-m6c.md) and M10b trace original NCAABB_DB_Gamble_Excel2.xlsx CB_Results cleanup and missing 2025 reconstruction. Prior SRS before Week 8, current pregame SRS 8–90, postseason above 90. 22,481 inferred weeks and seven excluded conflicts. Checked NCAABB_INITIAL_MODEL_V1_ANALYSIS.md line 11 and NCAABB_V4_MODEL_REVIEW.md lines 13–15. V1 tuned on 2022 and validated chronologically in 2023–24, fit through 2024 and reserved 2025. V4 later inspected 2025 and separately refit through 2025. Proposals do not prove execution. Full transcripts, exact learner membership, publication times and 2024–25 executable price pairs remain unresolved. No new untouched, prospective, calibration, ROI, Kelly or cash measurements. NCAABB_V4_PROD_THROUGH2025 remains frozen and V5 shadow.

## Checks and next action

No modified saved files since 11 PM found. Verified source libfile_9f19703d4d988191ab1d661129f15713, two CSVs, four scorer pins and prior bytes. [November 1 replay](2026-12-14-ncaabb-prior-rating-reproduction.md) complete, 365 × 8, maximum error 0 at 1e-9. A7/A12 partial, 157 UTC cutoffs, pending November 8–10 eligibility, weeks, publication timestamps, 28-day histories, independent builds and quote-linked forecasts. A9-S3 awaits 763 pre-tip event-side prices December 22, 2025–January 10, 2026. M3q–M9h complete where supported. M8e lacks a comparable 2024 sample.

With PYTHONPATH=.:legacy_models/ncaabb_v4:scripts/research/ncaabb and OPENBLAS_NUM_THREADS=1, use spread_calendar_boundary.analyze().to_csv(index=False). Ran python -m unittest scripts/research/ncaabb/test_spread_{equal,calendar}*.py tests/test_ncaabb*.py tests/test_research_path_guard.py. 282 passed including three new synthetic tests and one historical reproduction. Two external adapter tests skipped without GOLDEN_EXTERNAL_DIR and pinned environment. CSV matched byte for byte. python -B -m gambling audit returned integrity OK with zero foreign-key errors. Standing reporting requirements already recorded via JOB_SCOPE_RULES.md.

Midnight M10c should check for new evidence, then simulate directly and report seasonal and adjusted shift intervals against the bounds above. Continue M10d three-week blocks, M10e/f components, M10g/h omissions and 6 AM reconciliation. No duplicate scheduled slot or added game sample.

## SHA-256

```
d81ec73b5a219559c144343fe43057323caa03c891063e0f676d7e3fedb76f2e  docs/research/implementations/2027-01-01-ncaabb-23-boundary.csv
5c4fb5843d26588cfef5264798e9b7a499fc4059686564a9a6701637d493bfee  scripts/research/ncaabb/spread_calendar_boundary.py
6c29f4ee799f2204ab1157c8b696d04478df7f527579507c94dc2732878c6dfb  scripts/research/ncaabb/test_spread_calendar_boundary.py
```
