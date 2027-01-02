# A11 totals early stopping and calibration windows

December 17, 2026. Main 56f331b and draft PR 78 at d3e9f1b. The previous checkpoint identified a sharp drop in raw HGB dispersion in 2024. Test whether automatic early stopping explains that drop and whether continuing training or shortening the calibration window improves later forecasts.

## Evidence

Use scripts/research/ncaabb/hgb_stopping.py compare(package) with a Path to NCAABB_V4_COMPLETE_PACKAGE.zip, saved libfile_a9f877c956448191bfbfdf9cfe17724b, SHA-256 e02a0a4a128fd6879e549fff292f7f115da28194ae7c3ba0312a429d23a6924c. Training cache members NCAABB_DB_CLEAN_REBUILT_2021_2025.csv, TOTAL_CORE_OUT_OF_FOLD.csv and NCAABB_WALK_FORWARD_PREDICTIONS.csv have individual pins in [the fitting audit](2026-12-17-ncaabb-hgb-fit.md). Python 3.12.16, sklearn 1.8.0. All comparisons were in memory. No release artifacts written.

Frozen V4 Total market mask includes D1 versus D1, safe weeks, both SRS values, present total and verified pre-tip status. All 24,714 snapshot timestamps precede scheduled tip. No future-result flags failed. The 511 missing maximum result dates still lack independent confirmation. Prices are incomplete for 2024 and 2025. No price selection or return inference. Start with 2,017 eligible games from November 25, 2020 through February 6, 2021. Fit before February 7, 2021 and then before each new season, excluding pushes from training. The initial imputer skipped the all-missing slope gap. All 22,697 raw and 21,592 walk-forward calibrated values matched at 1e-9. Evaluate November 9, 2021 through April 6, 2025, excluding 236 pushes for 21,356 decisions. These are previously inspected historical folds.

## Results

| Season | Nonpush training | Auto rounds | Raw SD auto / full 160 | Brier auto / full 160 |
|---|---:|---:|---|---|
|2022|3084|160|0.069848 / 0.069848|0.254727 / 0.254727|
|2023|7960|160|0.037916 / 0.037916|0.251428 / 0.251428|
|2024|13404|16|0.009396 / 0.032090|0.250043 / 0.250329|
|2025|18837|58|0.014746 / 0.026584|0.249939 / 0.250255|

Only 2024 and 2025 activated early stopping. The split160 control uses the same internal validation split and patience 161, verifying stage 16 or 58 against the original before continuing. Full160 trains without holding out rows. Matched uses all rows but stops at the auto-selected iteration. In inactive seasons the controls coincide. Holding the split fixed increased raw SD to 0.032609 and 0.026438 respectively at 160 rounds. Continuing explains much of the dispersion difference. Raw Brier increased by 0.000282 for split160, 0.000302 for full160 and 0.000148 for matched across 11,036 affected decisions. Lower is better.

Each calibrated method uses earlier out-of-fold scores only. Recent1 and recent2 limit those scores to the last one or two seasons available, including the partial 2021 fold when applicable. Full_cal uses its own full160 prediction history. Rate is the cumulative prior out-of-fold Over frequency.

| Method | Brier | Log loss |
|---|---:|---:|
|Archived expanding calibration|0.249965|0.693076|
|Recent1|0.249975|0.693098|
|Recent2|0.249978|0.693103|
|Full_cal|0.249961|0.693070|
|Rate|0.249947|0.693042|

Archived calibration versus rate Brier by stored regime was 0.249958 versus 0.249994 early (9,454), 0.249972 versus 0.249907 established (11,510), and 0.249901 versus 0.250002 postseason (392). These descriptive comparisons cannot support subgroup selection. Archived week labels can be inferred.

Paired game-weighted bootstrap of whole dates, 10,000 resamples with seed 27052025, 297 dates for raw comparisons and 580 for calibration. All seven unadjusted 95% percentile intervals include zero. Repeated teams, adjacent dates, fixed fits and prior inspection limit inference. No independent prospective, actual cash or sizing evidence. Keep the frozen V4/V5 roles. Next compare early and established calibration against a regime-specific historical frequency baseline using earlier seasons only, separating postseason and checking date and season sensitivity.

## Verification

The separate November 1 offline replay from libfile_9f19703d4d988191ab1d661129f15713 matched both CSV pins and all 365 by eight prior cells exactly. Live current SRS remains open. Targeted suite 38 passed and two external skips. Frozen audit integrity OK, zero foreign-key errors.

- hgb_stopping.py 7c4a9f23bbba7684bbe11193b8f9dd055e13f2f08aa9bd428d355b12a3bbe882
- 2026-12-17-ncaabb-hgb-stopping.csv 3ccc8fb2f3a464c93affcd29cded184baea2f983ca6e7b1d578c89e48cdccc4e
- 2026-12-17-ncaabb-hgb-paired.csv 45f4f1aa20f77654233444016bfe24f5fdf20a4c599660260ededaa1d15a50ba
