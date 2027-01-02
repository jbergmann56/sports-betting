# NCAABB Plan A continuation: evidence separation and next validation
Date: 2026-12-13 America/Chicago
Status: RESEARCH ONLY; documentation review and arithmetic on published aggregate metrics. No raw cohort recomputation.

## Objective
Assess whether the recorded 94-game comparison supports challenger superiority and establish the next analysis without treating a repeated source audit as model progress.

## Sources and chronology
- Current main AGENTS.md, docs/engineering-policy.md and docs/research/JOB_SCOPE_RULES.md.
- PR #40: closed, unmerged; owner comment says research imported through #57. Its feature branch is historical evidence, not the current integration base.
- Historical branch reports docs/research/implementations/2026-12-13-ncaabb-kelly-coverage-boundary.md (blob 7de43f2c187b9d67584e8147cac54535879aa34f) and 2026-12-13-ncaabb-trank-baseline-availability.md (blob 81f56630477d2b0eac6cb97cd13dac2a1a340a5b).
- Recorded overnight result for run aff76d1b-db38-8332-ad40-fb32744fb62e; completed December 13. Aggregate metrics below are quoted from that result, not independently replayed here.
- Archive SHA256 a6ab7b0a36a0bedf6c55a769396034208b1fc98fe83edf4e6ced00b81effa9e1; embedded SQLite SHA256 55e8774b2c286df6d9f80c12b6afd81b2960ae8d37a63366df666a4868773577. Hashes are referenced from prior verification, not rechecked this run.

Population: Nov 8–10, 2026; 14 + 29 + 51 = 94 paired away-moneyline games from 106 board events. Twelve missing-moneyline games excluded; repeated captures and other markets excluded. Releases NCAABB_V4_THROUGH2025 and NCAABB_V5_PROSPECTIVE_SHADOW. Original feature build cutoffs and full quote chain remain uncertified.

## Findings
Lower Brier is better.

| Model/baseline | Previously reported Brier | Difference from no-vig |
|---|---:|---:|
| V4 | 0.114996 | -0.001287 |
| V5 | 0.115504 | -0.000779 |
| No-vig market | 0.116283 | 0 |

V5 minus V4 = +0.000508: V5 is descriptively worse on this population. The aggregate difference cannot establish significance or inferiority on new games. No paired uncertainty interval or power calculation can be recovered from three aggregate means. No new log-loss, calibration curve, prospective score, EV, return or actual cash metric was computed.

V4 Full/Adjusted Kelly coverage is 94/94; legacy evidence-factor status explicitly disclaims joint portfolio certification. V5 Full Kelly is 94/94; Adjusted Kelly is 0/94 with pending implementation. Neither field inventory validates sizing. T-Rank has no verified same-game pre-tip snapshot; the later Nov 26 58-game artifact is excluded.

## Next executable model analysis
Once exact model-only rows and outcomes are accessible, pin a research projection by SHA256 with event ID, date, frozen V4 and V5 away probability, contemporaneous no-vig away probability, binary away outcome, source hashes and cutoff verification statuses. Never include account data.

1. Reproduce the 94 unique physical-game cohort and all three published Brier values; fail with explicit exclusions if counts, side orientation or means disagree.
2. Compute per-game paired loss differences V5 minus V4 and each model minus market. Report date-level contributions and leave-one-date-out means. There are only three dates; treat day-level robustness as descriptive, not reliable cluster inference.
3. Report probability-bin counts, mean probability, observed frequency and Brier components where identifiable. Show log-loss with exact zero/one probability failures explicitly; do not silently clip.
4. A game-paired bootstrap may be exploratory only: preserve pairing across all models, record seed/resample count and its independence assumption. It cannot repair selection, time dependence or feature leakage. No superiority claim based on this exploratory cohort alone.
5. Freeze any proposed candidate and validation specification before acquiring/evaluating a distinct later cohort. Report retrospective and prospective evidence separately. Do not optimize calibration or shrinkage against the inspected 94 games and call the same sample validation.

This is an analysis specification, not a new model, sizing rule or production policy. No candidate parameter or release role is changed.

## Full status carried forward
A1 partial; A2 Nov10 partial/Nov15 blocked; A3–A5 named-cohort replay parity only; A6 partial; A7 independent SRS pending; A8 slopes pending; A9 historical transition pending; A10 descriptive coverage assessed/cash profitability blocked; A11/A12 retrospective 94-game diagnostic, broader validation pending; A13 ongoing; A14 methodology validation pending; A15 matched T-Rank blocked; A16 explicit authorization gate; A17 partial.

## Verification and handoff
Verified repository policy, PR closure comment and prior run/report contents. Arithmetic: 14+29+51=94; 106-94=12; differences above from reported six-decimal means. No code modified; no model tests, raw replay, archive hash verification or CI result claimed. Research paths only; ROADMAP.md is intentionally untouched under the stricter job path restriction. This document is the scoped status record.
Next task: recover the exact model-only 94-row projection or a new independent frozen cohort; execute paired diagnostics before further claims. Overnight jobs must start from current main and a permitted research branch, carrying historical feature-branch evidence by explicit reference.
