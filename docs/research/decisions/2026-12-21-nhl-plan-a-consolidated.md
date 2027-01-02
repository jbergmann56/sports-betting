# NHL Plan A | December 21 research checkpoint

Use this record to resume Plan A. Preserve the original [plan](2026-11-29-nhl-plan-a.md), the [Week 8 comparison decision](2026-12-19-nhl-week8-champion.md) and the operational releases. This checkpoint makes no production change.

## Ownership and evidence

The [index](../results/2026-12-21-nhl-evidence-index.csv) pins the research changes at the three branch snapshots. It records 351 path versions across 350 distinct paths. The November 29 Plan A document differs between #94 and #99. Keep the December 18–19 chronology, push audit and slate evidence from [the #94 version](https://github.com/jbergmann56/sports-betting/blob/c6431cf93ec0b8881af2bff79560b5198762dbf4/docs/research/decisions/2026-11-29-nhl-plan-a.md) alongside the individual-model history here. Only #99 should extend the shared plan. Each path in the index is relative to its own commit. These entries are evidence versions, never independent game counts.

| PR | Pinned commit | Scope and handoff |
|---|---|---|
| [80](https://github.com/jbergmann56/sports-betting/pull/80) | 739c2dd14b4d0377ac3067f015079de89d6b697d | 247 research paths. Historical replay, price provenance, external baselines and first-pair evidence. Pre-existing ROADMAP change excluded. Merge conflict at snapshot. |
| [94](https://github.com/jbergmann56/sports-betting/pull/94) | c6431cf93ec0b8881af2bff79560b5198762dbf4 | 71 paths. A1/A2 aggregate receipts, protocol, coverage and dependence. Use its own plan and source index. |
| [99](https://github.com/jbergmann56/sports-betting/pull/99) | d9fa4f26312082beca3a7d73296b8454777fbadb | 33 paths before this addition. Owns the joint checkpoint, A3 game analysis, A4 and A5. |

The previous overnight reports were identical despite distinct run IDs. Independent work did survive on a [former branch](https://github.com/jbergmann56/sports-betting/commit/37ee287a572febb3b890a98fd0bdd31b05a9f76b). Retain its December 20 cohort, solver search and closing record by commit. Do not count other analyses of the same games again. Both overnight assignments now use separate PRs, job keys and evidence gates. Confirm distinct slot records after the next opening. An automation success flag alone cannot verify new research.

## A3 | Reconciliation of December 2–20

Question: does the Week 8 comparison hold up after the eight additional games and after isolating push probabilities? The locked reference for this paired diagnostic remains the original Day-0 release. Lower loss is better. Use the exact V11 Legacy SegmentChampion research track and V15 Conditional Count V6 only where supported. The user-selected Week 8 lead remains unchanged.

The [80-game baseline](../results/2026-12-20-nhl-plan-a-80.json) includes the final San Jose–Vancouver outcome in the means. Its field prior_games_by_date stops at 79. The [prior extension](https://github.com/jbergmann56/sports-betting/blob/d559a59a12e55652b5cc4fc986d52f79aea3f170/scripts/research/nhl_plan_a_dec20_20261221.py) reused eight for December 19 instead of nine, so the date weights totaled 87 while the raw means used 88. Supersede the prior date-based contrasts, intervals and omission ranges only. All single-model means survived.

Exact input replay recovered the 80-game result and the original normalized extension. We verified the 56 new canonical forecasts against [official finals](https://github.com/jbergmann56/sports-betting/blob/608c2e8972de17a33f3322f332a6beeb422bf4be/docs/research/reproduction/nhl-2026-12-04/dec20_official_finals.csv). Ottawa at Chicago was absent from the preserved eight-game archive. Its exclusion applies to native comparisons even though all nine games have publisher evidence. The December 20 archive was saved at 13:55:25 UTC with history through December 19, before the first included start at 18:00 UTC. No price-based eligibility follows. The 88 games across 12 dates yield 616 canonical model scores. They are a descriptive mixed historical sample.

| Model minus Day-0 | Summed three-state Brier difference | Nominal 95% date interval | Natural log-loss difference | Nominal 95% date interval |
|---|---:|---:|---:|---:|
| Week 8 ML | −0.007731 | [−0.017177, +0.003578] | −0.008494 | [−0.018809, +0.004280] |
| Week 8 PL | −0.005928 | [−0.012920, +0.001622] | −0.005662 | [−0.013249, +0.002718] |
| Week 8 total | −0.001745 | [−0.019095, +0.015047] | −0.018252 | [−0.077807, +0.021571] |
| V15 total | +0.000238 | [−0.014807, +0.016002] | −0.016964 | [−0.074543, +0.014461] |

Inverting leave-date-out contrasts recovers date sums, never individual historical forecasts. Sample 12 whole dates with replacement 10,000 times, preserving model pairing and recomputing game-weighted means. Use seeds 20261220 and 20261221 for Brier and log loss and sorted positions 250 and 9750. The contrasts equal differences between published model means within 1e-12. An independent rerun of the earlier estimator correcting only December 19's weight matched all 40 estimates and endpoints within 4.7e-16. Every interval spans zero. Omitting any single date preserves the ML and PL Brier signs. Both totals contrasts can reverse.

### What drives totals performance

| Total | Games | Day-0 log loss | Week 8 | V15 |
|---|---:|---:|---:|---:|
| 5.5 | 8 | 0.68454 | 0.69024 | 0.69194 |
| 6.0 | 39 | 0.98440 | 0.98600 | 0.98728 |
| 6.5 | 39 | 0.69211 | 0.69439 | 0.70038 |
| 7.0 | 2 | 2.25803 | 1.35664 | 1.26470 |

Across the 82 decided totals, conditional direction loss is 0.68884 Day-0, 0.69019 Week 8 and 0.69148 V15. Push-status loss across all 88 is 0.21468, 0.19517 and 0.19525 respectively. The aggregate advantage comes from push treatment. Excluding the two 7.0 games reverses the log-loss ordering to 0.82396, 0.82624 and 0.82970. This is a sensitivity check. Preserve both games and all roles. Never interpret a small retrospective cell as a tier or stake rule.

## Next evidence and decisions

- **A1/A2**. [December 21 GS check](https://github.com/jbergmann56/sports-betting/blob/c6431cf93ec0b8881af2bff79560b5198762dbf4/docs/research/decisions/2026-12-21-nhl-gs-slate-audit.md) confirms five official members and an explicit rule. Zero of the five reviewed dates satisfies the primary paired protocol. The October 25 spread and tracking ZIPs match the existing #94 hashes. Original quote receipts and the exact issued historical V15 ledger remain missing. Resume with new evidence only.
- **A3**. [December 21 recovered pregame ledger](https://github.com/jbergmann56/sports-betting/blob/739c2dd14b4d0377ac3067f015079de89d6b697d/docs/research/results/2026-12-21-nhl-native-first-pairs.json) contains 35 canonical forecasts from five games. Both external ML files match all five identities and scheduled starts. Five native game-total pairs are preserved for review, four at 6.5. Neither group adds a final to this comparison. Verify actual starts and settlement against first-snapshot evidence. Apply [ordered totals through January 17](https://github.com/jbergmann56/sports-betting/blob/739c2dd14b4d0377ac3067f015079de89d6b697d/docs/research/decisions/2026-12-20-nhl-prospective-ordered-totals.md) and [6.5 through February 14](https://github.com/jbergmann56/sports-betting/blob/739c2dd14b4d0377ac3067f015079de89d6b697d/docs/research/decisions/2026-12-19-nhl-prospective-totals-cohort.md) separately. Keep all missed dates visible. Use the tested window functions after adjudication and closure only. No interim testing or estimates.
- **A4**. The [17-tree audit](https://github.com/jbergmann56/sports-betting/blob/37ee287a572febb3b890a98fd0bdd31b05a9f76b/docs/research/decisions/2026-12-21-nhl-adjusted-kelly-repository-gate.md) lacked executable code. The [October 29 shadow replay](2026-12-21-nhl-shadow-recovery.md) now recovers and reproduces a research optimizer, posterior and reference rows from external evidence. Original production approval, market timing, exposure and independent validation remain open. Keep production Adjusted Kelly unavailable.
- **A5**. The [registry audit](https://github.com/jbergmann56/sports-betting/blob/739c2dd14b4d0377ac3067f015079de89d6b697d/docs/research/decisions/2026-12-21-nhl-registry-recheck-workbook-payload.md) remains controlling. The additional [private package fingerprints](../results/2026-12-21-nhl-registry-candidates.json) include a 12-row prospective registry matching the standalone CSV exactly. The source report describes a post-2025 freeze. V13, V4 and V2 registries are different releases. No independently dated v0.1 rule set or eligible matched historical prices was established. Keep the original holdout sealed.

## Reproduction

Use [reconciliation code](../../../scripts/research/nhl_plan_a_reconcile_20261221.py) with the pinned baseline, [old extension](https://github.com/jbergmann56/sports-betting/blob/d559a59a12e55652b5cc4fc986d52f79aea3f170/docs/research/results/2026-12-21-nhl-plan-a-dec20.json) and final CSV. SHA-256 pins are in the [result](../results/2026-12-21-nhl-plan-a-reconciled.json). The [replay fixture](../results/2026-12-21-nhl-plan-a-replay-input.json) preserves the 56 forecast vectors, authoritative IDs, source hash and finals without private fields. The [tests](../../../scripts/research/test_nhl_plan_a_consolidated_20261221.py) cover exact paired replay, rejection of duplicate or live outcomes, counts, uncertainty, missing blocks, pushes and closure controls. The 44 scoped tests passed locally with `python -m unittest discover -s scripts/research -p 'test_nhl*.py' -q` on the Plan A scripts in this checkout. Two additional checks passed on each linked PR. No full application test claim.

Report source hashes, samples, cutoffs, exclusions, uncertainty and changes per job. Distinguish newly verified results from repeated evidence. Do not infer realized cash outcomes or eligibility for pricing, tiers, sizing or promotion.
