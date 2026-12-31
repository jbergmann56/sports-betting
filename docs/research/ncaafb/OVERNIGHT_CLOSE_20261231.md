Tonight’s analysis plan

**Night beginning December 30, 2026 · 6 AM close December 31 · America/Chicago.** Resume `research/ncaafb-plan-b-20261129` at `9d782f6d9631da2c184c4fb6ed91eb33b6384c3d`. Opening plan was recorded before analysis at `e06969d87725b658ef3148afef978fccc30aebf2`; opening is verified, with no midnight reset. PR #26 is closed/unmerged and historical only.

1. **N30-1 / B2/B3/B5 — Original source and execution evidence.** Recover football originals from Gambling's NCAAFB Model and NCAAFB Data Clean leads, retaining exact dates/version hashes and distinguishing later summaries/reconstruction from execution. Three September 11 sources were recovered; original executed membership remains open.
2. **N30-2 / B2/B5 — Retrospective robustness.** Hypothesis: outcome-provenance composition can affect the fixed archived model–market difference. Retain the predeclared six tiers, both provenance groups and all within-year/week scenarios. Bounded analyses completed; matched-week contrast is unsupported because overlap is zero.
3. **N30-3 / B1–B5/B8 — New December evidence.** Require original receipt/snapshot hash, event/date/participant identity and frozen probability/manual-quote consistency before admission. Five new finals qualified overnight. The close's fresh source-pointer check yields no further admission.
4. **N30-4 / all — Verify and close.** Reconcile all earlier reports, coverage, unique methods and arithmetic without replaying performance experiments. Closing invariants passed; publish records and update/read back the same Page. No plan replacement or scope expansion.

## Eligible data, comparator and final checks

Historical population is the frozen **1,075 decisive late-spread forecasts / 963 original keys**, from 2021/2022/2024. From 1,123 distinct forecasts, retain exclusions of 30 input-ambiguous forecasts, 15 pushes, two price-ambiguous records and one Memphis date conflict. Cohort SHA-256 remains `a93b703e77149c9575bf87c147d43102f8a100adcdf033f456639f50e03664e8`. Use archived probabilities and original two-side manual prices, decisive no-vig market comparator, equal-key losses; do not average probabilities or fill missing values.

Closing validation reads the **eight verified reports and sixteen evidence/test files at current HEAD**, inventories AST test methods, verifies the frozen hash, tier/year/week/scenario conservation, and reconciles stored P6/P7/Active summary arithmetic from already-saved scores. It does not generate predictions, rescore old probabilities, rerun bootstraps, fit or calibrate. Required tolerance is 1e-12; maximum discrepancy was **3.552713678800501e-15**. Three recovered 2023 original-source hashes also remain unchanged. [Closing code](../../../scripts/research/ncaafb_close_20261231.py) is at repository path `scripts/research/ncaafb_close_20261231.py`; [closing evidence](evidence/night_close_checks_20261231_0600.json) includes the exact per-slot report/test hashes and forty method identities.

The first closing harness assertion expected Boolean false where the prior JSON stores numeric zero. This type-only assertion was corrected and passed. A stale local opening-report staging copy was detected; all eight report copies were refreshed from authoritative HEAD before recording final hashes. Closing verification was rerun after that repair; no performance experiment was repeated. These resolved staging/harness issues do not constitute missing or failed report slots.

## Whole-night plan reconciliation and slot accounting

| Chicago slot | Verified accomplishment | New unit methods |
|---|---|---:|
| Dec 30, 10 PM | All six outcome tiers and two provenance groups reported; three new December review files recovered | 5 |
| Dec 30, 11 PM | Review→receipt→manifest→snapshot chain; 31-event review reconciled with 34-game frozen roster; five candidates identified | 5 |
| Dec 31, midnight | Five finals admitted after frozen contract checks; 15 new canonical scores combined with 30 unchanged prior records | 5 |
| Dec 31, 1 AM | Separate Active own-price increment: five new plus ten unchanged scores | 5 |
| Dec 31, 2 AM | All six year/provenance cells, including empty and tiny cells, reported | 5 |
| Dec 31, 3 AM | 2024 common-week support is zero; unsupported contrast stopped, unmatched population retained | 5 |
| Dec 31, 4 AM | All nine predeclared within-group week omissions completed | 5 |
| Dec 31, 5 AM | Three original 2023 files pinned; population, market agreement and postseason relabels reconciled | 5 |
| Dec 31, 6 AM | Final hash, coverage, saved-summary arithmetic and once-counted inventory passed | 0 |

**Nine slots accounted for; no failed, missing or unverified report slot identified. Forty distinct passed unit methods counted once.** Closing checks add no new unit methods; previous night's 39 and earlier interactive tests remain excluded. Source-access gaps are retained below. [All dated reports and plan](NIGHT_20261230.md) preserve the opening hypotheses and later predeclared refinements.

## Quantitative results versus opening baseline

| Coverage | Opening | Close | Overnight change |
|---|---:|---:|---:|
| P6/P7 admitted / pending / quarantined | 10 / 23 / 1 | 15 / 18 / 1 | +5 admitted, −5 pending |
| Active admitted / pending / quarantined, separate 31-game cohort | 10 / 20 / 1 | 15 / 15 / 1 | +5 admitted, −5 pending |
| Frozen historical records / keys | 1,075 / 963 | 1,075 / 963 | 0 / 0 |
| New original 2023 source byte streams audited | 0 this night | 3 | +3 |

The same five physical games advance both December cohorts; do not count ten new games. IDs and away/home finals: 401874417 Virginia–Northwestern 14–20; 401874418 James Madison–Pittsburgh 31–17; 401874419 Illinois–North Carolina 35–14; 401874420 Marshall–Central Michigan 41–24; 401874422 Minnesota–Central Florida 3–24.

| P7 Brier | Opening n10 | Closing n15 | Change | Closing P6 | Closing own-quote market |
|---|---:|---:|---:|---:|---:|
| Moneyline | 0.241449 | 0.232783 | −0.008666 | 0.232949 | 0.193370 |
| Spread | 0.342881 | 0.315068 | −0.027813 | 0.312510 | 0.246898 |
| Totals | 0.231722 | 0.263379 | +0.031656 | 0.260285 | 0.249296 |

These are sample changes under unchanged models, not improvements to the model. P7−market nominal 95% Brier intervals: ML **[−0.021768,+0.098913]**, spread **[−0.002656,+0.146258]**, totals **[−0.027027,+0.060549]**. All updated P7−market and P7−P6 Brier/log-loss intervals include zero. Active Brier **0.236062791→0.226526336**, change **−0.009536455**; own-price market **0.192700951**, Active−market **+0.033825385 [−0.021633167,+0.085821858]**. All Active paired Brier/log-loss/margin-MAE intervals include zero. Nominal game-level bootstrap intervals are small-sample descriptive results, not independent pregame certification or multiplicity-adjusted selection evidence.

Historical full-cohort equal-key Brier remains model **0.251745641**, market **0.250157847**, difference **+0.001587793**, prior descriptive 95% key interval **[−0.001099126,+0.004193381]**. No full-cohort bootstrap replay or metric change. Opening subgroup results: stored-original **846 forecasts/752 keys**, difference **+0.003437368 [+.000484012,+.006363108]**; other sources **229/211**, **−0.005004055 [−.010351790,+.000477623]**. Year composition is unequal: 209/211 other keys are 2024 versus 149/752 original keys.

Within 2024, original **159/149** is on weeks 10–12 and other **227/209** on weeks 13–15/90–92: **zero common weeks**. All 386 records/358 keys remain unmatched. Original within-group Brier difference spans **−0.001814573 to +0.000937464** under all three omissions, changing sign when week 11 or 12 is omitted. Other-group differences remain **−0.006223031 to −0.004742451** under all six omissions. These are sensitivity ranges, not confidence intervals; they establish neither source causality nor held-out superiority. All year cells retained; intervals unavailable below 30 keys, including 2021-other n2 and empty 2022-other.

## Original historical sources, clocks and evidence limits

The standing search used the exact football chat titles, August 30 original spread/calibration build details and September 11 artifact names. Retrieved statements and later reconstruction are not executed membership receipts. The verified 5 AM source audit identifies original saved `/Gambling/betting_2023.csv`, `/Gambling/cfb_schedules_2023.txt` and `/Gambling/NCAAFB_2023_RECONSTRUCTED_GAME_MARKET_LAYER.csv`, created September 11, 2026 at 06:14:32.722412, 17:36:35.470502 and 17:44:20.760894 UTC, respectively. Full version hashes and byte sizes are in [source evidence](evidence/source_2023_audit_20261231_0500.json) and [source metadata](evidence/source_2023_manifest_20261231_0500.json).

New lineage results: raw 911 unique IDs → reconstructed 910, all matched; excluded ID401551470 is Howard–Florida A&M FCS–FCS. Retained 792 FBS–FBS/118 FCS at FBS; all 881 comparable spreads/totals agree; all 42 week1→90 rows are schedule-postseason games. All 910 rows are labeled reconstructed, 374 notes use final-2023 SRS, and all moneyline prices, slopes and predicted-probability fields are blank. This cannot certify pregame inputs, original training membership or the separate 2024 week dictionary. The full originating chat transcript and exact `(1)` raw-file variant remain unverified.

P6/P7 releases remain `NCAAFB_JOINT_ANALOG_P6_20261219_V1` / `NCAAFB_P7_JOINT_TILT_20261219_V1`; Active remains `NCAAFB_POSTSEASON_W8_ACTIVE_V1_20261220`. Declared feature cutoff December15 22:18:26 UTC; P6/P7 manual quote December20 03:41:49 UTC; P7 score/seal 04:48:28.347240/04:48:29.002828 UTC. Active own quote December20 13:45:26 UTC, received13:50:38.607544 UTC, freeze/seal17:56:59.454892/17:56:59.870634 UTC. Independent feature/training/quote/forecast possession remains unverified; scheduled starts are not observation times.

Authenticated outcome snapshot was observed **December28 13:30:04.819344 UTC**, SHA-256 `b63b0d33d0241c92fc86c19d4556963080b127dcbff59722ed96835407f075be`; do not infer current live finals. Closing fresh NCAAFB folder listing returned 38 entries, no continuation token, same latest `postseason_w8_review_20261230T214653221023Z`; no later pointer or new admission observed.

| Evidence class | Close status |
|---|---|
| Retrospective | Frozen archived diagnostics, five receipt-bound outcome additions and source-lineage audit |
| Synthetic | Corruption/control tests only; no synthetic performance claim |
| Held-out | No new untouched holdout or original executed fit membership established |
| Prospective | Independent contemporaneous possession unresolved; no new certification |
| Actual cash | Unavailable; no account values, wagers or inferred cash P&L |

2023 Brier/log-loss/calibration/ROI are unavailable from the recovered layer. No missing probability filled. Preserve frozen Champion/Challenger/Shadow, tiers, eligibility, sizing, manual-line rule and operational betsheet authority. No promotion/model change or import claim.

## Full plan, blockers and carry-forward

| Area | Status | Completed / remaining |
|---|---|---|
| B1 Segmentation | Partial | 2023 population reconciled; stage/neutral-site and Texas–Wake/BYU–Georgia crosswalks remain |
| B2 Spread | Partial | All bounded tier/year/week diagnostics complete; original fit/calibrator/runtime and tier validation remain |
| B3 Moneyline | Partial | Own-price Active increment complete; price consistency/ranges/tiers remain |
| B4 Totals | Partial | 881 source comparisons agree; side/range/tier/calibration validation remains |
| B5 Validation | Partial | Source identities advanced; original August indexes/execution, 415 P7 feature tuples and independent clocks remain |
| B6 Portfolio/sizing | Pending | Needs validated portfolio-risk evidence; no sizing change |
| B7 Promotion/release | Pending | Validation and approval required; frozen authority retained |
| B8 Probability/eligibility | Partial | Supported coverage only; unknown probabilities remain blank |

Exact unresolved evidence: original August producer, fit/test/calibration indexes, calibrator and execution receipt; 415 P7 2023 training tuples; three P6 runtime identities; Active fit record; original manual quote conversion/writer and independent timestamps; missing manifest-listed `sources/sdv2024_release.parquet`/external repair receipt; November2 variants, Week11 package and provider-ID aliases. Earlier source reads and exact-title/date/artifact searches returned partial originals or summaries, not the missing receipts. No blocker requires user input now; research remains unfinished.

**Exact next priority N30-1d:** follow original August30 producer/index/calibrator/execution leads in NCAAFB Model and NCAAFB Data Clean, then the exact `betting_2023(1).csv` and separately observed connected `betting_2023.parquet` source leads, verifying bytes before equivalence or membership claims. Continue independent receipt-bound December evidence work. Do not repeat completed diagnostics or refit/import/promote.

GitHub publication uses an expected-HEAD lease; exact readback and workflow/status inspection follow publication, recorded in chat/Page. No returned CI checks means success is unavailable. [Current plan and progress](https://chatgpt.com/space/page_edd6c0c5d9548191bce476323f6a1ade) receives this verified close, readback and retained history. [Previous completed-night close](https://github.com/jbergmann56/sports-betting/blob/ca1002982afe368daaa126922ff9a5e2638b8f08/docs/research/ncaafb/OVERNIGHT_CLOSE_20261230.md).

## Overnight summary

All nine slots reconciled. Five unique December finals advanced P6/P7 and separate Active coverage from ten to fifteen; forty distinct unit methods passed once. Historical provenance differences remain confounded, with zero shared 2024 weeks and original-group sign sensitivity. Three original 2023 files resolve population/postseason lineage, not executed training or pregame timing. Closing invariants passed, no new performance experiment, no operational change. Original execution evidence and new receipt-bound December sources carry forward under the same frozen restrictions.
