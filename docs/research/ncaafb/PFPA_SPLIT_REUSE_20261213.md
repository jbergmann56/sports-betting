# PFPA team/history reuse and candidate split audit

Recorded: 2026-12-13 (America/Chicago). Research input checkpoint: `3579fa6a60be5c401b10c4bebaad37f1a7b0ab18`, branch `research/ncaafb-plan-b-20261129`, PR #26.

## Objective and hypothesis

Continue the next incomplete task after the [component design audit](PFPA_COMPONENT_IDENTIFIABILITY_20261213.md). Test whether chronological week partitions separate target identities while retaining repeated teams and feature histories. Hypothesis: disjoint target IDs will coexist with substantial shared input history, so an independent-game uncertainty assumption or an untouched-holdout claim would need additional justification. No split is selected using outcome performance.

## Exact sources, population and exclusions

Read VERIFICATION_LEDGER_EVALUATOR.md and the current PLAN_B.md first. The original R13 archive remains available from saved project artifacts, persistent file ID `libfile_d47bc04203d88191b521455ffa796894`, SHA256 `5f93116453d6a00c736a375c593bb85c03256424ba68908ab8b51b5f1be9437e`. It is read directly without executing its bundled code.

| Input | Exact member/reference | SHA256 / coverage |
|---|---|---|
| Retained schedule | R13 `data/feature_audit/cfb_retrospective_schedule.csv` | `70bf24aa20bba17e95c1821f0af1a04943374a1e13588d70a47e333d697c0f4d`; 765 unique IDs |
| Original reconstructed features | R13 `data/feature_audit/cfb_retrospective_features.csv` | `b1ad8c01aff8c0ea261d8d7240c613bb88857cc9d94c2615460e81c6eacb9127`; 376 unique IDs |
| Source timing declaration | R13 `data/feature_audit/cfb_rebuild_receipt.json` | Explicit retrospective flag, declared cutoff Nov24 00:00 UTC; observation Nov27 03:50 UTC |
| Previously derived components | [376-row ledger](evidence/20261214_pfpa_components/ledger.json) | `946f0c59db4543348dd3c1c2ee171d175520f9da9331dd965e86d7bc96477e91`; DERIVED_RETROSPECTIVE |
| Existing identity evidence | [Week13 identity audit](WEEK13_IDENTITY_AUDIT_20261206.md) | Four official matchup corroborations; four provider-number crosswalks still unverified |

Include all 376 feature IDs: weeks8–13 have 56/56/62/67/66/69 rows. Exact ID, week and normalized away/home labels match the schedule. Saved scheduled starts span Oct20 23:00–Nov29 04:00 UTC, 2026. All 765 schedule rows are source-coded 2026 regular-season FBS/FBS; this is the source classification, not a fresh division audit. The 389 schedule rows outside feature weeks8–13 are excluded as targets. Completed strictly earlier nominal weeks supply history; no target-week or future-week result is included.

This population is distinct from the previously verified fixed61 Week12 cohort. Source completion/score-field counts do not confer primary verification on the 307 earlier targets.

## Model identity, chronology and method

No model is fitted or executed and no new release exists. The audited feature family is the recovered fixed PFPA average of away/home prior points-for/points-against; the prior component contrast remains a research feature. Frozen Champion, Continuous/Challenger and Shadow probabilities and selective totals rules are unchanged.

For each target, form (a) the set of completed prior-week schedule game IDs involving either team and (b) the set of team/history-game pairs. For development weeks8 through k versus diagnostic week k+1, k=8…12, count target-ID, exact-team-label and history-set intersections. Earlier development results in later features are counted explicitly; later targets in earlier features are screened separately. Compare source scheduled starts for each retained history/target pair, without treating those clocks as authenticated observations.

The receipt's declared cutoff precedes all 69 week13 saved starts; its declared observation follows three. Forty-one week13 source times are TBD-derived per the receipt, so these are metadata screens rather than actual-kickoff or capture-time certification. Exact native quote, feature-observation, score/execution and historical training clocks remain unverified. The source itself says “RETROSPECTIVE ONLY; later capture, not a pregame freeze.”

## Numerical findings

These are new descriptive input/dependence counts, with no outcome grading.

| Earlier weeks → later week | Target IDs earlier / later | Shared teams / later teams | Shared history games / later history | Earlier targets used in later history |
|---|---:|---:|---:|---:|
| 8 → 9 | 56 / 56 | 86 / 112 | 350 / 418 | 52 |
| 8–9 → 10 | 112 / 62 | 124 / 124 | 437 / 494 | 109 |
| 8–10 → 11 | 174 / 67 | 134 / 134 | 497 / 562 | 174 |
| 8–11 → 12 | 241 / 66 | 132 / 132 | 560 / 626 | 239 |
| 8–12 → 13 | 307 / 69 | 138 / 138 | 628 / 695 | 307 |

All five splits have zero exact target-ID overlap and zero later-target inclusion in earlier feature history. Across all 376 targets, there are zero target self-inclusions and zero history rows whose saved start is at/after its target's saved start.

For the 307/69 candidate: earlier targets use 628 distinct history games and 1,252 distinct team/history pairs; later targets use 695 games and 1,390 pairs. All 628 earlier history games and all 1,252 earlier team/history pairs are reused later. Later-week reuse is therefore 90.36% of unique history games and 90.07% of team/history pairs. These are input-overlap fractions, not effective-sample-size estimates or predictive correlations.

| Source availability in retained snapshot | Weeks8–12 | Week13 |
|---|---:|---:|
| Targets | 307 | 69 |
| Source flagged completed with both score fields | 307 | 0 |
| LOCAL_REVIEW target IDs | 0 | 4 |
| Unique team labels | 138 | 138 |
| Target/history-game uses, counting each history game once per target | 4,493 | 1,386 |

The 1,386 later target/history uses and 1,390 team/history pairs use different units. Four later targets each reuse a prior matchup between the same two teams: Boise State–Colorado State (prior ID401860911), San Diego State–Washington State (401860909), Texas State–Utah State (401860906), Oregon State–Fresno State (401860924). A history game involving both target teams counts once as a game and twice as team history. Earlier and later target team-pair sets overlap on these four pairs only; this does not mean duplicate physical events. The existing official identity audit corroborates the November28 matchups and warns that season/team-pair-only keys conflate games. Preserve date/orientation and LOCAL_REVIEW states; do not invent canonical provider IDs.

## Uncertainty, interpretation and decision

Shared prior history is expected in expanding-week features and is not by itself leakage. It means these counts cannot establish independence, generalization to unseen teams, or an appropriate standard error. Six nominal weeks in one season do not measure cross-season stability. Retrospective feature availability and unresolved observation/training clocks remain separate from the clean saved-schedule ordering screen.

No Brier/log loss, calibration intercept/slope, error improvement, ROI, Kelly, drawdown or actual cash P&L is calculated; those metrics are unavailable from this feature-only audit. Zero new performance or prospective admissions follow. No model comparison or promotion is supported, and no modeldata import is claimed.

The narrow team/history audit is complete. B1–B5/B8 remain Partial at workstream level; B6/B7 Pending, with individual Pending tasks preserved. The standing every-run analysis setting remains in [MODEL_ANALYSIS_REPORTING.md](../../handoff/MODEL_ANALYSIS_REPORTING.md).

Next unblocked task: inventory exact69 Week13 target outcome coverage in saved original project artifacts, using existing identity/verification evidence and exact date/orientation/ID keys. Separate source score presence from primary verification and probability/timing qualification; do not repeat fixed61 finals verification, fit outcomes or call Week13 untouched. Review retained source/receipt chronology alongside any candidate outcome artifact. The original R47 native90-row ledger hash `8fb519760acbe3a471fca99bc4c465b60a99e77475fd4da9be13337b036fcf40` still requires original historical bytes and matching inputs/run receipt; this run does not retry or replace that blocked source.

## Evidence and verification

[Aggregate split evidence](evidence/20261213_pfpa_split_reuse/evidence.json) SHA256 `189bc180d5b20b6a9b3325a719bbe0ad6c8e1207f8df8fb40122f4615f53411f` and [independent verification](evidence/20261213_pfpa_split_reuse/verification.json) SHA256 `d64677dd405f1f037be3bfc8db988f49611eb37b3e880bc14b1b0b897a5536be` preserve counts, input hashes, the prior checkpoint and explicit non-performance status.

Read-only workspace commands executed: `python3 split-audit-work/audit.py` twice with byte-identical output; `python3 split-audit-work/independent.py` builds a separate per-team prior-week index, reconciles all five split/team/history inventories and checks all376 away/home denominator pairs against the committed component ledger. Archive hash, unique IDs, source-domain/label/week agreement and saved-start ordering assertions pass. No bundled source tests, scorer, importer or repository production regression is executed. Changes are documentation and aggregate evidence only; no repository executable code or frozen evidence is changed.

PR #26 is observed closed with draft=true; its state is preserved. Inspect the exact new branch head and available GitHub status/check contexts after synchronization. Absent contexts or pending with zero contexts must not be reported as CI passing.
