# NHL Grand Salami recency sensitivity — fixed prospective research protocol

**Registered:** 2026-12-05 (America/Chicago)  
**Status:** Research protocol only. No model refit, score, tier, Kelly or wager authorization.  
**Parent:** [Grand Salami research plan](2026-12-03-nhl-grand-salami.md) and [paired-cohort protocol](2026-12-04-nhl-grand-salami-paired-cohort.md).

## 1. Objective and hypothesis

Test whether giving more weight to recent complete-season historical slate residuals improves the settlement-consistent integer-split Grand Salami totals probabilities on future complete, direct-price slates. The directional hypothesis is lower mean three-outcome Brier than the **unchanged** integer-split research baseline. This is one prespecified sensitivity, not a search over half-lives. The market-sum Poisson control remains the primary protocol baseline; recency cannot replace that comparison.

## 2. Sources, population, inclusion, exclusion and cutoff

Use the already hash-identified original V14 daily-history member `NHL_GRAND_SALAMI_DAILY_HISTORY_V1.csv` (SHA-256 `bbb0a6944bae7c4993079d842c3d28732ff9e9e5ccec6ccfc68c1d67f99eae4e`) from `NHL_UNIFIED_AUTHORITY_V14_PACKAGE.zip` (SHA-256 `535487cda369273e0367500c50be8434372782e62b3c01318009b1e2a7d85147`). Freeze its 850 regular-season slates, 6,112 games, latest historical date 2025-04-17. Exclude the 227 postseason dates and any historical row lacking valid slate size, summed constituent line, final integer goals, date or original confidence weight. Retain a rejection manifest; a changed historical input hash voids this preregistration until reviewed.

For evaluation, use every future 2026–27 regular-season Central Time slate in the paired-cohort coverage ledger, starting no earlier than 2026-12-05 and only after this protocol commit. Primary paired metrics require the parent protocol's official full slate, pre-puck-drop model inputs, same-book direct GS and all constituent total quotes, each with original time inside its five-minute window and legal settlement. Dates without qualifying quotes remain in the coverage ledger with a reason and are excluded only from paired metrics. No historical proxy sum-line slate enters the prospective primary result. No result may be used to change this candidate's constants.

## 3. Model family, version and quote/feature cutoff

Research ID: `GS_INTEGER_SPLIT_RECENCY_730D_R1`. It is a new challenger built from the pinned integer-split projection in `gambling/models/nhl/gs_lattice.py` at `sport/nhl` commit `9816cdf27a35eca1cf698670b591b5062580d738`. Frozen V14 totals, V11 operation and original historical predictions remain unchanged. The original V15 ledger is not an input.

For each target slate, freeze the official membership, direct GS quote and constituent quotes before the first scheduled puck drop. Freeze a per-slate manifest containing source hashes, Git commit, research ID, input/quote capture times, predictions for both sides and blocked reasons. Historical V14 training ends 2025-04-17 for the entire experiment; do not update it with 2026–27 outcomes.

## 4. Fixed method and comparison baseline

Let `d` be the target Central Time date and `h` a historical eligible date. Multiply the original historical confidence weight by `2^(-(d-h).days/730)`. The 730-day half-life was fixed before scoring prospective outcomes and is a sensitivity assumption, not a fitted optimum. Use the integer-split method's projection of historical residuals onto the target summed constituent lines, including its symmetric split across adjacent integer goals and nonnegative-goal clipping. Build pooled and same-slate-size-bucket PMFs with these recency-adjusted weights. Set local mixture strength to `W_local/(W_local+50)`, where `W_local` is the sum of recency factors for rows in the target size bucket; 50 is fixed, inherited from the existing integer-split shrinkage scale. Normalize each PMF and verify nonnegative probabilities summing to one. This defines a separate challenger, not a reinterpretation of the existing baseline.

Compare on identical quoted lines and eligible dates against (a) the unchanged `gs_lattice.py` integer-split method, and (b) market-sum Poisson, the parent protocol's primary control. Original V14 and parity remain descriptive secondary comparisons. For a half-integer direct GS line, require exactly zero push mass. For an integer line, score Over/Under/Push and refund ties according to the actual captured rule. Report both quote sides, including negative EV and pass/blocked rows. No stake recommendation.

## 5. Quantitative state, uncertainty and decision rule

At registration there are **0** scored prospective slates for this candidate, **0** paired Brier differences and **0** calibration observations. Historical season-forward tests already inspected are descriptive and are not reused as an untouched validation set.

Use mean three-category Brier per slate as the primary probability metric, recency minus unchanged integer split on common eligible dates; lower is favorable. Report the simultaneous recency minus market-sum control as a secondary check, log loss, calibration by predeclared forecast bins, slate-size and date coverage. Use the parent protocol's paired Central Time date bootstrap: 10,000 draws, seed 20261204, two-sided percentile 95% interval. Because recency is an additional comparison, do not claim superiority from an unadjusted interval alone; report the number of comparisons and a multiplicity-aware decision in the later record. A single-season date bootstrap does not measure between-season transfer. No promotion decision is supported until sufficient genuine prospective coverage and separate review.

## 6. Explicit boundaries and next step

This registration does not establish calibration, an edge, ROI, Kelly, model promotion or operational SQLite synchronization. The candidate's implementation, synthetic probability invariants and fixed-source hash check must be reviewed before any prospective score is counted. Next obtain a complete timestamped paired slate, freeze all model manifests before outcomes, and evaluate only after official final settlement. If no qualifying slate is captured, report coverage failure rather than filling prices retrospectively.
