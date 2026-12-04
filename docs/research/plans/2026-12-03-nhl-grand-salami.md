# NHL Grand Salami research plan

**Updated:** 2026-12-04 (America/Chicago)  
**Status:** research only; no release or wager authorization.  
**Source index:** [commit-pinned GitHub and private-source register](../nhl-grand-salami-source-index.json).  
**Existing detailed evidence:** [recovery and matched comparison](https://github.com/jbergmann56/sports-betting/blob/9816cdf27a35eca1cf698670b591b5062580d738/docs/sports/nhl-grand-salami-recovery.md).

## Purpose and authority

Continue Grand Salami probability research on reproducible, point-in-time evidence. The GitHub repository is the authoritative record for code, specifications, small fixtures and research decisions. Original frozen model artifacts and saved predictions remain the authority for their historical outputs. The existing private shared `gambling/modeldata` SQLite store is the intended research-data store; actual account P&L comes only from the separate reconciled account store. Do not copy private mixed archives, raw sportsbook/account data or runtime SQLite into public Git.

The source index pins Git blobs on `sport/nhl` (PR #23, merged there on December 3) and on the open shared-data PRs #21 and #22. None of those sources was merged to `main` at this review. A research-plan PR from `main` makes this roadmap discoverable; it does not integrate the feature code, certify live scoring or promote a model. Daily manual betsheet operation can continue on its own release path.

## Current evidence and limitations

- Original V14 daily residual formula has been reproduced numerically from a hash-verified package: 1,077 dates in source, including 850 regular-season slates and 6,112 games. The original October 10 S=85.5/G=87.5 checkpoint replays as Over .4648287726477631, Under .5137226355339212, equality .02144859181831569. That equality at a half-goal Grand Salami line cannot be a legal push; retain V14 as an audit reference.
- Integer-split and parity-matched integer-goal challengers eliminate impossible half-line pushes. The season-forward test has 728 slates (2022–25) and 2,912 model-date rows. It evaluates at the **sum of constituent game lines**, not a captured direct Grand Salami quote. The simple market-sum Poisson control has Brier .544280 and log loss .824207; integer split .544422/.825743, parity .546364/.829310, original V14 .547164/.861237. Integer split does not beat the control in the 2023, 2024 and 2025 season folds. The prior bootstrap is descriptive because history had already been inspected.
- The original V13 rollout CSV was recovered and hash-verified. Its 2,621 regular-season training games reproduce the frozen V11 moneyline PMF and aggregate winner checkpoint to machine precision. An independent original spread quote/score checkpoint is still missing.
- A recovered V15 **prior-season clone** is a retrospective PoissonRegressor refit with proxy inputs, not the exact historical V15 forecast ledger. On 536 complete matched slates (3,911 games; 373 observed-input game rows, 3,538 proxy rows), the market-sum Poisson control scores Brier .546512/log loss .834851 and the clone .548725/.837305. Only 49 slates have all observed constituent inputs, and those are not independently verified direct Grand Salami price snapshots. This does not establish a V15 edge, direct-price ROI or an actionable betting signal.
- The standalone November 28 reproduction package and report are hash-indexed in the source index. They are historical checkpoints and remain private because the package includes mixed research/account material. The newer repository scripts are the active reproducible code references.

## Work sequence

| Priority | Work | Output and acceptance gate |
|---|---|---|
| 0 | Verify Git and data synchronization | Confirm pinned file SHAs and PR state; locate the actual shared `modeldata` SQLite, inspect migrations and import receipts, register only reviewed research sources with exact archive/member digests and byte-identical readback. Record missing files and duplicates. Keep existing historical records immutable; no account import through research tables. Mark actual-store synchronization complete only after an operational-store receipt and independent readback exist. |
| 1 | Recover exact frozen comparisons | Seek the original historical V15 per-game forecasts and an independent original Grand Salami spread scoring checkpoint. Verify byte hashes, release IDs, time cutoffs, event joins and golden score parity. If inaccessible, keep each comparison explicitly blocked; never substitute the V15 clone or reconstructed spread probabilities as original outputs. |
| 2 | Freeze one paired cohort and protocol | Pre-register date range, regular-season eligibility, complete-slate IDs, source cutoffs, constituent and direct Grand Salami quote timestamps, sportsbook, line, side, price, market rule, missingness and exclusions. Evaluate all eligible slates and both sides, including negative EV and blocked rows. Split discovery and later holdout by season/date; preserve a genuinely prospective set. Never select slates after seeing finals or a favorable candidate. |
| 3 | Compare probability models | On the same chronological, price-matched cohort compare frozen V14 audit, integer split, parity matched, exact V15 if recovered, and market-sum Poisson control. Score three outcomes (Over, Under, Push) using legal integer-goal settlement; return stakes on ties where the actual quote rules specify a push. Report paired Brier/log loss, calibration, coverage, season and slate-size segments, effective sample size, missingness, and uncertainty clustered by date/season. Keep the 728 and 536 retrospective cohorts distinct. |
| 4 | Pre-specified sensitivity and prospective collection | Test recency weighting, shrinkage and bucket hierarchy using training seasons only; do not tune on the holdout. Collect user-pasted or certified source quotes prospectively with original individual retrieval times and direct Grand Salami price, then score before outcomes. Audit late/missing and mismatched sportsbook quotes rather than backfilling them. |
| 5 | Decide and hand off | Publish a decision record with dataset/manifests, script commit, seed, exact commands and outputs, paired comparisons, uncertainty, failure modes, and a reject/research-only/shadow recommendation. Promotion requires separate approved implementation, frozen golden parity, calibrated price-based EV, eligible tier rules, CI/review, and explicit release/authorization record. Do not treat this plan, STAGED imports or retrospective EV as promotion. |

## Measurement contract

- Primary probability outcomes are the legally settled Over/Under/Push categories for the actual line; a half-integer total has zero push probability. Discard no slate merely because a model or quote is missing; label its coverage reason and restrict paired metrics to explicitly listed common rows.
- Use the same as-of inputs for all comparators and report paired differences with a method fixed before evaluating the new holdout. State whether intervals are descriptive historical uncertainty or genuinely prospective evidence. Retain date and season as grouping units. Publish counts for complete slates, games, prices, proxy inputs and excluded dates.
- Direct-price EV requires contemporaneous quoted decimal/US odds, rule and time for both the candidate and the control. Proxy lines and modeled probabilities alone cannot establish market ROI. Actual cash P&L is never inferred from hypothetical quote settlements; it requires reconciled user wagers, settlement and account transactions.
- Full Kelly and Adjusted Kelly remain unavailable where the verifiable frozen release/posterior and exposure-dependent solver are missing. The V10/V12 joint posterior-aware adjustment must be recovered and validated before a new number is shown. No arbitrary shrink factor or stake recommendation.
- Refit challengers under new research IDs. Preserve V11 operational scoring, frozen original tiers, recorded authorization, original V14 formula and all prior predictions.

## Reproduction and synchronization checklist

1. Resolve the source-index branch heads against GitHub; a moved branch does not alter pinned commit URLs. Update the index only with a new reviewed commit and state what changed. Keep the research record on a PR and merge after documentation/CI review.
2. Hash private input archives and members before any read; record file inventory, row/date counts, release/source cutoffs and import plan. Run the existing `gambling/modeldata` staged import on a safe copy first, then an authorized operational store, and verify byte-identical readback, deduplication, ledger row counts and receipt. Record a blocked state if the actual store cannot be accessed. No inferred import from a successful isolated test.
3. Re-run the V14 checkpoint, 728-slate walk-forward, and 536-slate matched comparison with the exact private inputs and repository commit when available. Compare outputs to the published hashes and numeric summaries; capture command, Python/dependency version, seed and result hashes. A missing private archive leaves that gate unverified, not passed.
4. For each new research experiment, commit code/tests/small fixtures and a decision or implementation report in the same GitHub PR; update this plan/index and `ROADMAP.md` as needed. Confirm remote branch SHA and CI result. Daily betsheet development and production release decisions remain separate.

**Next actionable gate:** verify actual shared modeldata import/readback; obtain exact frozen V15 ledger and original spread checkpoint if accessible; then lock a new prospective paired direct-quote cohort before assessing challengers.


## Run status — 2026-12-04 synchronization check

**Priority 0 result: BLOCKED, not passed.** GitHub source pins and PR state were rechecked. PR #21 remains an open draft and explicitly lists actual operational SQLite import, private artifact location, full current-store integration and clean-checkout parity as remaining work. PR #22 remains an open draft; its evidence covers isolated temporary source-table tests, while actual current synchronization is explicitly unverified. The current Work Mode workspace contains no project clone or operational SQLite, so no operational-store receipt or independent readback can be produced in this run. No import, account write, model promotion or scoring change was performed.

The next required input for this gate is access to the existing private shared gambling/modeldata SQLite and the exact private source archive through the approved local path. Once available, run the existing staged sync/readback procedure and publish the reconciliation receipt; until then, keep operational_shared_modeldata_import_readback_verified=false.


## Run status — 2026-12-04 frozen-comparison search

**Priority 1 result: BLOCKED, not passed.** The private Library search located related evidence: a frozen V15 prospective-control workbook with 24 totals and 24 ML/PL rows, and an October 27 11-game pregame report containing a Grand Salami 69.5 diagnostic. These artifacts do not provide the exact historical V15 per-game forecast ledger requested by the gate. The prospective-control workbook marks Grand Salami as blocked because the posted quote was missing. The October report explicitly labels its Grand Salami calculation unvalidated, notes that the quoted date/title was inconsistent with the fixtures, and says no historically verified same-slate Grand Salami residual calibration exists. Therefore neither artifact is substituted for the missing original V15 ledger or independent original spread checkpoint. No model, price, P&L, tier or authorization claim changed.

The search is evidence that related private research artifacts exist; it is not evidence that the exact frozen ledger or original spread checkpoint has been recovered. Keep `exact_frozen_historical_v15_forecast_ledger_available=false` and `independent_original_gs_spread_checkpoint_available=false` until byte hashes, as-of inputs, event joins and replay parity are independently verified.
