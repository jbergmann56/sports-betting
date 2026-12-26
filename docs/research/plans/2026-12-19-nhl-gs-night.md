# NHL Grand Salami | Night of December 19, 2026 CT

## 22:00 opening through 06:00 Dec 20

Continue [#39 plan](2026-12-03-nhl-grand-salami.md) via #55 and draft #94 from [prior close](2026-12-18-nhl-gs-night.md) at 456044dce4ba27b937e4826d46518fe044bbb5ef. No priority changes. The 78-date workbook and season influence diagnostics are complete. Preserve 728 proxy and 536 clone dates separately.

0. P0 check for new operational receipt plus independent actual SQLite readback. Require both. No imports.
1. P1 check for original NHL_V15_DAY0_RESEARCH_20261106.csv with issue and feature evidence and October 25 spread timing. Require byte identity, release, event and pregame parity.
2. P2 prepare a pre-outcome manifest under the [registered protocol](2026-12-04-nhl-grand-salami-paired-cohort.md). Check archived Dec 11–13 versions against membership, quote, time and freeze requirements. Keep revisions and gaps visible. Test five-minute boundaries with synthetic cases. No backfill.
3. P3 test whether integer split lowers mean three-state Brier vs market-sum Poisson on matched prospective regular slates. Include both sides, legal refunds, parity secondary, V14 audit only, exact V15 conditional on recovery. With no eligible pairs, independently reconcile the three archived GS lines to the pinned official outcomes from the Plan A research record if identities agree. Compare V15 independent Poisson vs sum on identical recorded lines, latest per date only, descriptive only. Exclude missing contracts, incomplete joins and ambiguous results. No tuning.
4. P4 retain train-only recency and paired date bootstrap (10,000, seed 20261204). Require reliable coverage, negative primary difference and upper limit below zero for evidence of improvement. No inference from sparse or unverified rows.
5. P5 publish dated checkpoints, exclusions, hashes, reproducible results and decision. Preserve all releases, V11, accounts and operational behavior. No promotion, sizing or wager. Follow the detailed all-sport reporting requirements in engineering policy.


## December 19, 23:00 CST checkpoint | P0 and P2

**P0 remains blocked.** This run found no shared operational `gambling/modeldata` SQLite receipt plus independent readback. The dated archives contain `nhl.sqlite` and `actual.sqlite` state snapshots, not evidence of an authorized shared-store synchronization. No import or account read occurred. P1 is unchanged: the exact original issued historical V15 ledger remains unavailable; the original spread checkpoint remains recovered only within its documented quote-timing limits.

**P2 completed capture-readiness audit.** The objective was to test whether the December 11–13 saved captures satisfy the December 4 pre-registered primary paired-cohort contract. The hypothesis was that a saved direct GS pair and pregame constituent board might qualify if official membership, same-book identity, market rules and original per-quote times were all present.

| Archive | SHA-256 | Run versions |
|---|---|---:|
| NHL_RUN_EVIDENCE_2026-12-11_12.zip | edb3865a060a70d07014c72c202ee927b99c6367f91d133ff1b7104b71574de1 | Dec 11 plus early Dec 12 |
| NHL_RUN_EVIDENCE_2026-12-12_UPDATED.zip | 0c453375630f7493179b942963522fc60e3ead68fe9b28a8c77dd635db23e5ba | updated Dec 12 |
| NHL_RUN_EVIDENCE_2026-12-13.zip | 31a4465b7202cde28f5ebd38f8bc65f524bd675aef575f6a10d2af627d912be3 | Dec 13 |

The latest saved run per date covers 3 dates, 21 regular-season games, 42 constituent-total sides and 6 direct-GS-total sides. The superseded early Dec 12 revision (11 games, no direct GS total) remains in the audit. All four runs started before first puck and use game-day-exclusive features with team history strictly before the slate. The frozen Day-0 artifact is `ae1f9c5bf3b26deb5b421a235c14bbb28a259429edfa198db422f05265107579`; V15 is `88dde89dcd47d4264e455bbc313cc79571eaf4be3547faf9ef7ce6fd4f1166ff`. Forecast labels in the archives include Day-0 V1, Legacy SegmentChampion research and V15 conditional-count V6. This audit evaluates capture eligibility, not forecast performance.

| Run | Games | Run lead before first puck | Direct GS sides | Direct original times | Constituent original times | Stable official IDs | Eligible |
|---|---:|---:|---:|---:|---:|---:|---:|
| Dec 11 | 4 | 269.19 min | 2 | 0/2 | 0/4 captures | 0/4 | No |
| Dec 12 early | 11 | 1,349.04 min | 0 | 0 | 0/11 captures | 0/11 | No |
| Dec 12 updated | 13 | 17.61 min | 2 | 0/2 | 0/13 captures | 0/13 | No |
| Dec 13 | 4 | 24.59 min | 2 | 0/2 | 0/4 captures | 0/4 | No |

The run-start lead is not substituted for a quote observation time. Every latest date has `observed_utc=null`, `schedule_coverage_certified=false`, zero official IDs, unauthenticated user-pasted direct quotes, no explicit settlement-rule field and no constituent `quote_last_modified_utc`. Therefore 0/3 dates qualify, 0 prospective paired rows are added, and Brier, log loss, calibration, EV, ROI and Kelly are unavailable for this cohort.

The five-minute rule is implemented as an inclusive 300-second maximum span with every capture strictly before first puck. Four unit tests passed; embedded cases accept 4:59 and 5:00, reject 5:01, reject a capture at first puck and reject missing time. Two executions were byte-identical.

```
61d3a4b7626da65e93c1525c5a643f8f887d9cb609468778d52c493940c73778  scripts/research/nhl_gs_paired_cohort_audit_20261219.py
172f5c7bd847619c7365dc3440d2cfdb0a0c62a7b938a310a386ba33b7145317  scripts/research/test_nhl_gs_paired_cohort_audit_20261219.py
66fbd1a4e5ccf7bc1fe03abb751585b9113a4ca0b0c5115f35494267ecc3fbcf  docs/research/reproduction/nhl-gs-2026-12-19/paired_cohort_audit.json
```

**Evidence class and decision.** Retrospective capture-readiness diagnostic only. It supports exclusion and a better capture gate; it does not support a model comparison, prospective validation, price edge, cash result, promotion, sizing or wagering. P2 is complete for these archived versions and the primary cohort remains at zero. Next execute P3's pre-specified descriptive fallback: reconcile the three archived GS lines to pinned official outcomes on exact slate identities, compare V15 independent Poisson with the market-sum control on the identical recorded line, retain latest version per date, and do not treat it as a prospective/direct-price comparison.

## December 20, 03:00 CST checkpoint | P1–P5

**Plan change: none.** The December 19 opening plan remains authoritative. The 01:00 fallback existed only in scratch and was not a verified GitHub checkpoint; it was rerun from pinned inputs here. The 02:00 slot was used for a different user-directed research job and added no Grand Salami checkpoint. Count only this verified rerun.

**P2 correction.** The readiness script calculated the five-minute flag but did not include it in `eligible`. The gate now fails closed, rejects missing/malformed/naive timestamps, and appends `five_minute_prepuck_window_unverified`. All five saved run versions still fail multiple independent gates. Latest per date covers 4 dates, 30 games, 8 direct-total sides, 60 constituent-total sides, and 0 original quote timestamps; 0/4 dates qualify and 0 prospective rows are added.

**P3/P4 fallback.** Objective: test whether saved V15 independent-Poisson GS totals beat a market-sum Poisson control when the paired cohort is empty. Primary data are the latest Dec 11–13 archives (3 dates, 21 games); Dec 19 is a predeclared sensitivity (4 dates, 30 games). V15 component release is `NHL-OU-CONDITIONAL-COUNT-AUTH-V6-2026-10-22`; aggregate release is `V15-INDEPENDENT-POISSON`. Features exclude the slate date and all history is prior. Exact archive, board, feature, V15, specification, audit, scored-output and official-outcome hashes are in the result.

| Cohort | Dates | Games | Metric | V15 | Market-sum | V15 − control | Paired date-bootstrap 95% |
|---|---:|---:|---|---:|---:|---:|---:|
| Dec 11–13 primary | 3 | 21 | Brier | 0.408249 | 0.412632 | -0.004382 | [-0.063327, +0.039253] |
| Dec 11–13 primary | 3 | 21 | Log loss | 0.601117 | 0.605340 | -0.004223 | [-0.063579, +0.039872] |
| Through Dec 19 sensitivity | 4 | 30 | Brier | 0.374291 | 0.390374 | -0.016083 | [-0.057257, +0.025090] |
| Through Dec 19 sensitivity | 4 | 30 | Log loss | 0.565975 | 0.582648 | -0.016673 | [-0.058801, +0.025455] |

The primary score is lower on only 1/3 dates. Omitting Dec 13 reverses the primary Brier difference to +0.025090. Expanded results are lower on 2/4 dates, but both intervals include zero. Bootstrap uses equal date weights, 10,000 replicates, seed 20261204. This is retrospective descriptive evidence only: no stable advantage, promotion, pricing/EV/ROI, Kelly/tier change, prospective claim, cash-P&L claim or operational synchronization is supported.

**P1 spread provenance.** The Oct 25 tracker hash `f8ae7fe03d6afbf2c682dafe4762bfd4d81a06e631bbe8a3f0c1a6d383fc647e` records `GS_SPREAD_DAY0_V1_RESEARCH`, five games, `HOME_GOALS_+2.5`, frozen P(win)=0.581754 and status `PENDING`. Exact pregame price timing and settlement coverage remain unverified, so it is not settled or cash evidence. The exact historical V15 issued ledger remains missing.

**Validation.** Fourteen unit tests passed. Two in-memory reruns of each result were byte-identical. P0 remains blocked: no authorized shared-store synchronization receipt plus independent SQLite readback. Next capture a complete eligible same-book slate, verify the Oct 25 checkpoint before settlement, and continue P0/P1 recovery.

## December 20, 05:00 CST | December 19 night | P1 spread chronology and finals

No priority changes. Resume 28360afd0ab3c29a74ea29386fc8c3827830f396. The midnight audit is on [the original plan branch](https://github.com/jbergmann56/sports-betting/commit/05a41c83ca98eb00365b0818a24747f318e5d87b). The 22:00 opening here controls. No separate 04:00 GS checkpoint verified.

**P1 question.** Can independent records establish when the October 25 frozen forecast was saved, match the five registered games to official outcomes and verify book settlement eligibility? Compare the original package against the unchanged V2 tracker. Require exact source digest, same frozen result and probabilities, same five oriented matchups, official final status and independent quote and coverage proof before grading. No refit, substitutions or backfill.

[Source transcriptions](../results/2026-12-20-nhl-gs-oct25-inputs.json) and [results with member hashes](../results/2026-12-20-nhl-gs-oct25.json). NHL official HTML summaries GS020180–184 dated October 25, 2026, checked December 20. The API endpoint was unavailable. The pinned digest covers transcribed facts, not raw NHL HTML. Florida at Chicago 3–2, NY Islanders at Dallas 3–6, Montreal at Winnipeg 2–1, Colorado at Nashville 2–6, Minnesota at Vancouver 4–2. All five registered games match, no exclusions. Away 14, home 17, margin −3 by both sums and game differences. This describes one historical slate.

**Chronology.** GS_SPREAD_DAY0_V1_RESEARCH, Home +2.5 probability 0.5817543778571932, preserved under NHL-GS-SPREAD-DAY0-V1-PRODUCTION-2026-10-25. Paired manual moneyline features, original V13 seasons ending 2023–24 training (2,621 games, 360 dates). Feature and quote collection times unverified. Saved metadata places source and tracker creation 58.39 and 36.88 minutes before the first scheduled start (14:00 CDT), 74.39 and 52.88 minutes before reported play (14:16). Two byte-identical authority notes count once, earliest saved 109.20 minutes after play began. Creation timestamps alone cannot prove market observation, approval timing, immutable pregame issuance or book coverage.

**Decision.** The controls still mark all five games UNKNOWN for Bovada eligibility. Exact market timestamp, side IDs and official-time terms remain absent. Preserve PENDING. Zero graded or prospective additions. No Brier, log loss, calibration, EV, ROI, sizing or cash inference from this reconciliation. No change to V11, authority or operations. P0/P1 title checks found no shared operational receipt with independent readback or exact NHL_V15_DAY0_RESEARCH_20261106.csv and issuance evidence. P2 remains 0/4 in the December audit. October predates the protocol. P3/P4 totals fallback unchanged. P5 evidence only.

**Verification.** Six tests passed and two executions were identical. From repository root with the four files named in the input manifest under a private directory, use PYTHONPATH=scripts/research and call nhl_gs_oct25_20261220.analyze(folder, "docs/research/results/2026-12-20-nhl-gs-oct25-inputs.json"). Serialize with sorted keys and indent 2 plus final newline.

```
64da5b1b60d23448a101916f3ca0fb5f7c2ad305de7b31a5ca90f2d93ad4ac43  scripts/research/nhl_gs_oct25_20261220.py
2fdc6076a514783da1a91b4d2fa508c8d5c1c36d963f9867006f58ecc8323634  scripts/research/test_nhl_gs_oct25_20261220.py
a1baf23bc3dec68995ae8f83d392dd8840d34ce472bec2e43016f030f64e573b  docs/research/results/2026-12-20-nhl-gs-oct25-inputs.json
7862c78f2c9d18526cc3e1e5c5848808a16139f07f66efe1c491a4968bd0c305  docs/research/results/2026-12-20-nhl-gs-oct25.json
```

Next seek the original timestamped book event and game scope. If still absent, test P2 pre-outcome manifest completeness against synthetic missing or mismatched evidence, keeping every archive excluded.
