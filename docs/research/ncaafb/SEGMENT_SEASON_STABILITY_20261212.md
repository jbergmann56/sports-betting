# Original41 segment-by-season stability — 2026-12-12

## Objective and disposition
Continue PR #26 at a1f9470c4cb05476e6920b58157c5b1a2fc4cdf6 after fixed26 calibration diagnostics. Assess original Moderate/Strong segment support by season, keeping the41-game historical calibration population separate from its26-game outer-test slice.

Strong has a higher observed cover rate in all3 seasons and after each season deletion. Its individual season samples have only6,2,5 games; the magnitude and future stability of that advantage are not established. The pooled41 association has an unadjusted Fisher p=.0447, but it is a retrospectively selected calibration population. The26-game outer slice is contained within41 and is not independent confirming evidence. No tier, probability or model change is supported by this task.

## Source, model identity and population
Use original NCAAFB_SLOPE_CALIBRATION_SUPPORT.zip (saved ID libfile_8700a0ed5de481918c47e70ee9416d8d, SHA256d26edebb597baa5aafa9a470380546fda084d5aba9f6041ad79c1dc16aab84c5). Pin both original members before parsing:
- slope_calibration_oct23/frozen_primary_population.csv:cb85b4d2119d18e9dbfcece2f8db5fc079a806541797c6660860cf2fd50041c2.
- slope_calibration_oct23/outer_predictions.csv:974a7794f48253e9d24e50614b799ad69a4340a23e6f11f722743b72a3e5ab32.

[Machine output](evidence/20261212_segment_stability/results.json) records aggregate cells, uncertainty, exploratory tests and season-deletion summaries. Original game records, account data, stakes and monetary returns are not published.

The41 physical games span2023–25:15/16/10. Preserve stored group0/1 and verify them against the original abs(Z)=1.75 split:Moderate1.243<=abs(Z)<1.75,Strong>=1.75. Retain the original higher-slope underdog signal population and saved decisive W/L outcomes. Do not regenerate features, reselect quotes or regrade outcomes.

These are the historical predecessor calibration segments inherited by the later NCAAFB-W8PLUS-SPREAD-PARTIAL-POOLING-V2-20261028 Champion. The four2026 Week8 additions in V2's45-contract population are excluded here; no later calibration update is silently mixed in. The original outer slice contains exactly the same26 IDs from2024–25 previously audited. No Shadow V3 game is included.

Historical feature-observation, quote-capture and execution clocks remain unverified; candidate/group design was retrospectively informed. This work adds no prospective evidence.

## Method and uncertainty
Count stored wins/losses within each season/group, pooled calibration population, fixed26 outer slice and each leave-one-season-out subset. One physical game contributes once to each scope; overlapping scopes are not independent samples.

For each nonempty bin, calculate the nominal95% Clopper–Pearson binomial interval by beta-quantile inversion. Empty groups retain null rate/interval and MISSING_GROUP comparison rather than probability0 or a usable test.

Report two-sided Fisher exact association tests for Strong versus Moderate as exploratory, unadjusted diagnostics. They do not test a calibrated forecast against its predicted probability, do not prove stability and do not incorporate team/week dependence, retrospective selection or multiple comparisons. The marginal binomial intervals are not simultaneous or cluster-robust. Interval overlap alone is not used as a significance test.

No random effects, seasonal adjustments, group probability model or new segmentation is fitted.

## Season results
Cells show W–L, observed rate and nominal95% binomial interval.
|Season|Moderate|Strong|Fisher p, unadjusted|
|---|---|---|---:|
|2023|6–3 (66.7%; 29.9%–92.5%)|5–1 (83.3%; 35.9%–99.6%)|0.6044|
|2024|7–7 (50.0%; 23.0%–77.0%)|2–0 (100.0%; 15.8%–100.0%)|0.4750|
|2025|1–4 (20.0%; 0.5%–71.6%)|4–1 (80.0%; 28.4%–99.5%)|0.2063|

|Population|Moderate W–L|Strong W–L|Strong-minus-Moderate rate|Fisher p, unadjusted|
|---|---:|---:|---:|---:|
|Original41 calibration|14–14|11–2|34.62 percentage points|.0447|
|Original26 outer slice|8–11|6–1|43.61 percentage points|.0809|

For the41 population, nominal95% intervals are30.65%–69.35% for Moderate and54.55%–98.08% for Strong. For the26 outer slice they are20.25%–66.50% and42.13%–99.64%. These are empirical outcome-rate intervals, not operational model probabilities.

The2024 Strong2–0 cell has a nominal interval15.81%–100%. Reporting100% as a reliable season-specific win probability would therefore be misleading. The per-season association tests are all above.20; this reflects limited evidence, not proof that segments are equal.

## Season-deletion sensitivity
|Omitted season|Remaining Strong-minus-Moderate rate|Fisher p, unadjusted|
|---|---:|---:|
|2023|43.61 percentage points|.0809|
|2024|31.82 percentage points|.2077|
|2025|30.98 percentage points|.2028|

The positive direction persists, but three small, selected seasons cannot establish a stable effect size or transportable forecast advantage. Deleting2023 produces exactly the existing26 outer slice, so it must not be presented as a second replication. No new tests are used to change original tier authorization or maximize returns.

## Implementation and verification
New research-only CLI:scripts/research/ncaafb_segment_stability.py. It reads a local original archive, checks both exact member hashes, validates41 unique IDs and original segment/outcome support, and verifies the26-game outer subset. It emits aggregate JSON only; no sportsbook calls, source writes, stakes, account access or database updates.

Reproduce:
```sh
python scripts/research/ncaafb_segment_stability.py --archive /path/to/NCAAFB_SLOPE_CALIBRATION_SUPPORT.zip > segment-stability.json
python -m unittest discover -s tests -p test_ncaafb_segment_stability.py -v
```

Six focused tests passed:analytic binomial boundary intervals, empty/invalid counts, explicit absent-group states, identical-segment comparison, analytic four-game Fisher reference/gap direction and changed-source rejection. External source replay and independent aggregate assertions passed; repeated JSON is byte-identical. Source counts reconcile41,28 Moderate/13 Strong,14/11 wins; all3 season/deletion direction checks pass. Inspect GitHub workflow state after synchronization; prior model tests are not represented as newly run.

## Decision impact, status and next task
Advance B5 segment stability across seasons from Pending to Partial for this descriptive support/uncertainty assessment. Broader independent stability validation is not complete. B1–B5/B8 remain Partial; B6/B7 Pending. No B2 tier optimization, model promotion, probability adjustment, eligibility/Kelly change or actual cash inference follows.

No new Brier/log loss, ROI, drawdown, actual cash P&L, modeldata import or prospective game is produced. Operational frozen Champion/Challenger/Shadow releases and daily betsheet behavior remain unchanged.

Next original B5 benchmark task: inventory original fixed61 SP+ benchmark fields, units, supported game IDs and publication/observation timing against the existing verified outcome cohort before a paired same-game margin evaluation. Read existing benchmark reports to avoid repeating completed work; do not convert a margin to probabilities without a separately supported calibration model or add new sources as if contemporaneous.
