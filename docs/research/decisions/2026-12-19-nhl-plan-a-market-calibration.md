# NHL Plan A market calibration checkpoint

Night of December 18, 2026 (America/Chicago; identified by the 10 PM start
date). This checkpoint continues the approved
[Plan A](2026-11-29-nhl-plan-a.md) research scope. It does not change the
operational roadmap, frozen model releases, scoring, tiers, sizing, or daily
betsheet behavior.

## Plan recorded before analysis — 3:07 AM CST

The opening plan was not recorded on this branch at 10 PM. This checkpoint
reconstructs the plan from the latest verified PR #30 records and identifies
that gap. The plan remains active across midnight.

1. **P1 — market-separated probability calibration.** Compare Day-0 Champion
   with Week 8 Structural for moneyline, puck line, and totals, and include V15
   Conditional Count for totals only. Hypothesis: the challengers reduce
   proper scoring loss relative to Day-0 on matched, pregame forecasts.
   Baseline: Day-0 by market. Eligible population: exact matched forecast rows
   from the saved December 11–13, 2026 evidence archives, restricted to runs
   that began before the first game and outcomes independently matched to an
   official NHL game summary. Validation: probability-complement checks,
   release and archive hashes, forecast/run chronology, three-state
   win/push/loss Brier and log loss, and date-separated paired deltas.
   Decision criterion: descriptive evidence may advance the gate, but no
   authority change is supported without materially larger chronological
   holdout coverage and stable uncertainty. Deliverables: a reproducible
   research script, a pinned JSON result, and this decision record.
2. **P2 — Grand Salami dependence and chronology.** Retain the completed
   December 7 residual-dependence checkpoint. Advance only if new verified
   slate inputs add chronology-valid coverage; do not repeat the completed
   audit. Baseline and decision criterion remain the current market-sum proxy
   and chronological holdout gates. Deliverable: a new checkpoint only when
   eligible inputs exist.
3. **P3 — segment and tier evidence.** Remains blocked pending the exact frozen
   v0.1 registry/export and eligible price-linked observations. No return,
   tier, or price-dependent claim is permitted without those sources.
4. **P4 — Adjusted Kelly recovery.** Retain the December 6 partial method
   recovery. Continue source recovery for the original approval, solver/version,
   posterior draw generator, calibrated uncertainty inputs, and dependence
   assumptions. Do not certify or change sizing from incomplete evidence.

### Completed before this checkpoint

- Plan A scope and research boundaries were committed on PR #30.
- Feature parity and exploratory weighting were audited on 6,551 games; no
  promotion was supported.
- Grand Salami same-date residual dependence was evaluated on 6,116 regular-
  season games; it remains descriptive and all reported intervals crossed
  zero.
- The approved Adjusted Kelly concept was partially recovered, while the
  original solver and non-null reference output remain missing.

### Remaining at this checkpoint

- Execute P1 on the newly outcome-verified December 11–13 matched cohort.
- Preserve P2 rather than repeat it unless new eligible inputs appear.
- Keep P3 blocked until the frozen v0.1 export and eligible prices are found.
- Continue P4 source recovery without sizing certification.

## Restrictions

This work is retrospective research. It excludes Plan F, actual-store
integration, imports, application changes, daily betsheet changes, wagers,
cash-P&L inference, model promotion, and production probability/tier/Kelly
changes. Saved prices are not treated as eligible historical quote evidence;
return, EV, and closing-line metrics remain unavailable.

## 3:07 AM checkpoint status

- **P1:** in progress. Archive SHA256 values, member hashes, frozen release
  identities, and pregame run timestamps have been recovered. Twenty-one
  distinct games across three dates have official NHL final-score matches.
- **P2:** completed previously; unchanged.
- **P3:** blocked by the missing frozen v0.1 registry/export and eligible
  price provenance.
- **P4:** partially completed previously; original approval and solver evidence
  remain blocked.
- **Next action:** run the P1 scorer and verify its generated artifact before
  marking any new result complete.

## 3:11 AM verified analysis checkpoint

### Objective, cohort, and chronology

P1 tested whether Week 8 Structural improves on Day-0 Champion separately for
moneyline, puck line, and totals, and whether V15 Conditional Count improves on
Day-0 for totals. The paired cohort contains 21 distinct regular-season games:
4 on December 11, 13 on December 12, and 4 on December 13. For each game the
canonical evaluated contract is the away side for moneyline and puck line and
Over for totals. This produces 147 model-market observations: 21 each for
Day-0 and Week 8 in all three markets, plus 21 V15 totals observations.

The source archives and forecast members are pinned in the generated artifact.
Their archive SHA256 values are:

| Forecast date | Archive SHA256 | Run lead before first game |
|---|---|---:|
| 2026-12-11 | `edb3865a060a70d07014c72c202ee927b99c6367f91d133ff1b7104b71574de1` | 269.19 min |
| 2026-12-12 | `0c453375630f7493179b942963522fc60e3ead68fe9b28a8c77dd635db23e5ba` | 17.61 min |
| 2026-12-13 | `31a4465b7202cde28f5ebd38f8bc65f524bd675aef575f6a10d2af627d912be3` | 24.59 min |

Every feature cutoff is date-exclusive, and every recorded team-history date
precedes its forecast date. All 21 outcomes were independently matched to the
official NHL HTML game summaries, games 0510–0530. The result JSON preserves
each game number, URL, score, release, line, probability vector, and scored
outcome. The saved prices remain `SAVED_INPUT_UNVERIFIED`; they are excluded
from all metrics.

Frozen/research release identities are:

| Market | Model | Forecast version |
|---|---|---|
| ML | Day-0 Champion | `NHL-ML-DAY0-V1-2026-10-25` |
| PL | Day-0 Champion | `NHL-PL-DAY0-V1-2026-10-25` |
| OU | Day-0 Champion | `NHL-OU-DAY0-V1-2026-10-25` |
| ML/PL/OU | Week 8 Structural | `Legacy SegmentChampion (research)` |
| OU | V15 Conditional Count | `NHL-OU-CONDITIONAL-COUNT-AUTH-V6-2026-10-22` |

### Method and results

The scorer evaluates the full win/push/loss probability vector with three-state
Brier and log loss. Negative challenger-minus-Day-0 deltas are improvements.
The class-marginal L1 value compares mean predicted class shares with observed
shares; it is descriptive and is not a binned calibration curve.

| Market | Model | n | 3-way Brier | 3-way log loss | Marginal L1 | Δ Brier vs Day-0 | Δ log loss vs Day-0 |
|---|---|---:|---:|---:|---:|---:|---:|
| ML | Day-0 | 21 | 0.432794 | 0.621125 | 0.230939 | — | — |
| ML | Week 8 | 21 | 0.423173 | 0.610867 | 0.210543 | -0.009621 | -0.010258 |
| PL | Day-0 | 21 | 0.456247 | 0.648108 | 0.219473 | — | — |
| PL | Week 8 | 21 | 0.457174 | 0.649939 | 0.231923 | +0.000927 | +0.001832 |
| OU | Day-0 | 21 | 0.543448 | 0.880346 | 0.116835 | — | — |
| OU | Week 8 | 21 | 0.555256 | 0.835567 | 0.215105 | +0.011808 | -0.044779 |
| OU | V15 | 21 | 0.517067 | 0.795107 | 0.073705 | -0.026381 | -0.085239 |

The strongest numerical result is V15 totals: Brier improved by 0.026381 and
log loss by 0.085239 versus Day-0. Its date-level Brier deltas were -0.013102,
-0.018125, and -0.066494; its nominal three-date cluster-bootstrap interval was
[-0.066494, -0.013102]. The log-loss interval was
[-0.448072, +0.004818], so that metric does not establish stable superiority.

Week 8 moneyline improved both aggregate proper scores, but its nominal
date-cluster intervals cross zero: Brier [-0.018254, +0.015420] and log loss
[-0.020717, +0.017616]. Week 8 puck line was essentially flat and slightly
worse. Week 8 totals produced conflicting proper scores and a large December
13 effect: Brier worsened overall while log loss improved. That disagreement,
plus only one totals push in the entire cohort, prevents a calibration claim.

### Uncertainty, validation, and decision impact

Only three date clusters are available. The 10,000-replicate paired
date-cluster bootstrap is nominal and highly discrete; it is not a promotion
test. Outcome rates and mean forecast shares are also too sparse for reliable
binned calibration, tier analysis, or market-segment conclusions. This is
retrospective descriptive evidence, not out-of-sample/prospective validation
and not actual cash evidence.

Validation passed:

- all three archive hashes and nine required member hashes;
- 21/21 forecast games matched to 21/21 official NHL outcomes;
- all daily runs preceded their earliest game;
- all feature and team-history chronology guards;
- all seven model-market release identities;
- 147/147 side-complement probability checks;
- deterministic byte-identical replay; and
- independent readback of all four paired proper-score deltas.

Artifact SHA256:
`85cf11e5a5684d6dd90e37e0ce556cf58bea087bf0cb397121f4e007d9adcd16`.

Decision: P1 advances from unscored overlap to a verified, outcome-scored
retrospective checkpoint. It does **not** support promotion, scoring changes,
tier changes, Kelly certification, EV/return claims, or actual cash-P&L claims.
The P1 evidence gate remains open for a materially larger chronological
holdout. P2 is unchanged and not repeated. P3 and the unresolved portions of
P4 remain blocked as described above.

### Current full plan status

1. **P1 — market calibration:** small-cohort checkpoint complete; overall gate
   remains active. Next: extend the same frozen scorer to additional matched,
   pregame, officially verified dates without tuning on these 21 outcomes.
2. **P2 — Grand Salami dependence/chronology:** prior checkpoint complete;
   no new eligible slate inputs in this run, so no duplicate analysis.
3. **P3 — segments/tiers:** blocked on the exact frozen v0.1 registry/export
   and eligible historical price provenance.
4. **P4 — Adjusted Kelly:** partial method recovery complete; blocked on the
   original approval, solver/version, posterior draw generator, calibrated
   uncertainty inputs, dependence assumptions, and a non-null reference output.

Exact next task: locate additional archived Plan A forecast dates whose runs
precede start time, then independently match them to official outcomes and add
them without modifying the locked scoring specification. If no such dates are
available, continue P4 source recovery rather than infer sizing behavior.

