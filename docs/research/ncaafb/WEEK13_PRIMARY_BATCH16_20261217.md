# Week 13 primary outcome review — batch 16

Recorded December 17, 2026 (America/Chicago). Authoritative source checkpoint: `a86a982c3d270189a92d8be320a8072e3cb3e0ad`, branch `research/ncaafb-plan-b-20261129`, PR #26 (currently closed with draft flag retained). Research-source supplement only.

## Objective and hypothesis

Test whether the next three queued retained Week13 game identities, finals and event dates agree with official school evidence. Source agreement can improve outcome coverage; it cannot authenticate original forecast timing. The latest PLAN_B and VERIFICATION_LEDGER_EVALUATOR were read first. Historical training/feature/quote chronology remains the priority; the latest plan supplies no new independent timing artifact clearing those gates. Completed bounded recovery searches, fixed61 finals and evaluator integration were not repeated. Continue this explicitly queued, unblocked source task.

## Exact inputs and selection

Unchanged recovered saved originals:
- `Sports-Betting/week13_finals.csv`, Library ID `libfile_a0e96d2368088191a47050e93e1d7679`, SHA-256 `a3d0d31574f4df54d8024b9b016f2f53e2f56e799248f17cf7c16c9d4d8fc9b3`.
- `Sports-Betting/NCAAFB_RESEARCH_AUTHORITY_R13.zip`, Library ID `libfile_d47bc04203d88191b521455ffa796894`, SHA-256 `5f93116453d6a00c736a375c593bb85c03256424ba68908ab8b51b5f1be9437e`.
- ZIP member `data/feature_audit/cfb_retrospective_schedule.csv`, SHA-256 `70bf24aa20bba17e95c1821f0af1a04943374a1e13588d70a47e333d697c0f4d`.

Population: 69 unique target finals, all with finite nonnegative integer score pairs represented as decimals, within 765 unique schedule rows. Retained target starts span November24 05:00UTC–November29 04:00UTC (November23–28 Central), with 41 TBD clocks. The original roster remains 0/69 completed-with-scores. The original yearless/undated On3 scoreboard source URL is not a producer receipt.

Include the next three targets ordered by retained start_date/game_id, excluding all prior45 reviewed IDs, exactly matching the latest queued task. No outcome, EV, probability or tier selection. Preserve retained labels/provider IDs/division provenance; do not newly certify provider crosswalks or classification.

## Method, comparator and results

Manually read official school recaps and box scores for opponent/orientation, final and explicit event date. Compare recorded observations against saved finals and retained starts converted with America/Chicago. The comparator is the saved source record, not another predictive model.

| ID / away at home | Saved and official final | Official event date | Retained Central date | State |
|---|---:|---|---|---|
| 401862842 Navy at Charlotte | 28–26 | 2026-11-28 | 2026-11-27, TBD | Date conflict |
| 401862843 UAB at North Texas | 8–23 | 2026-11-28 | 2026-11-27, TBD | Date conflict |
| 401864550 UTEP at Northern Illinois | 24–31 | 2026-11-28 | 2026-11-27, TBD | Date conflict |

Each original start is `2026-11-28T05:00:00.000Z`. Keep it unchanged rather than silently replacing a placeholder with a postgame clock.

Official evidence:
- Navy: [box score](https://navysports.com/sports/football/stats/2026/charlotte/boxscore/27702) and [recap](https://navysports.com/news/2026/11/28/football-navy-holds-off-charlotte-28-26-for-third-straight-victory.aspx) establish Navy28/Charlotte26 on November28 at Charlotte. Actual12:02PM display lacks timezone.
- Navy's [preview dated November23](https://navysports.com/news/2026/11/23/football-navy-closes-out-american-conference-action-saturday-at-charlotte.aspx) explicitly lists November28 noonET. That schedule converts to 17:00UTC/11AM Central. This current read of an earlier-dated preview is event-schedule evidence, not independently authenticated historical capture, feature/quote timing or actual UTC kickoff.
- UAB: [recap](https://uabsports.com/news/2026/11/28/football-uab-falls-in-regular-season-finale-at-north-texas-23-8) and [box score](https://uabsports.com/sports/football/stats/2026/north-texas/boxscore/23162) establish UAB8/NorthTexas23 on November28 in Denton. Recap scheduled3PM and box-score actual03:05PM lack explicit timezone.
- UTEP/NIU: [NIU recap](https://niuhuskies.com/news/2026/11/28/football-huskies-hold-off-utep-for-season-finale-victory.aspx) and [UTEP box score](https://utepminers.com/sports/football/stats/2026/niu/boxscore/12425) establish UTEP24/NIU31 on November28 in DeKalb. Actual02:35PM display lacks timezone. NIU/Northern Illinois is the same institution; preserve original labels. Do not certify other season-record, statistic or conference-label differences from this narrow review.

| Supplement coverage | Before | After | Batch16 |
|---|---:|---:|---:|
| Reviewed / target games | 45/69 | 48/69 (69.6%) | 3 |
| Official final pairs matching saved scores | 45 | 48 | 3 |
| Source-score conflicts | 0 | 0 | 0 |
| Retained CT dates concordant | 13 | 13 | 0 |
| Retained CT dates conflicting | 32 | 35 | 3 |
| Not yet reviewed in supplements | 24 | 21 | -3 |
| New timing-qualified / performance / prospective games | 0/0/0 | 0/0/0 | 0/0/0 |

## Frozen models, chronology and uncertainty

Unchanged model references: Champion V2; Challenger1/Continuous `FROZEN-CONTINUOUS-v1-20261023`; Shadow `NCAAFB-KEYAWARE-COHERENT-SLOPE-MLE-SHADOW-v3-20261119`; PFPA fixed prior-four average/equal weights/no fit. Distinct Challenger2 identity remains unsupported.

R13 declares feature cutoff November24 00:00UTC (November23 6PM Central), observed November27 03:50UTC (November26 9:50PM Central), and retrospective status. Independent feature observation, historical training, quote capture and build/execution chronology remain unverified. Quote-as-of and verified actual UTC kickoff remain null for all three new rows; declared cutoff is not an independently verified cutoff.

No new probabilities, paired model performance sample, Brier/log loss, calibration/error estimate, ROI, Kelly result or actual cash P&L is available from this review. Counts are descriptive source diagnostics on a deterministic retained population. No inferred population error rate, model superiority, independent out-of-sample or prospective evidence follows. The earlier-dated Navy preview clears no forecast-timing gate.

Missing probabilities remain explicit unsupported states, not 0.5 estimates or losses. Separate P(win), P(push), P(loss), eligibility, prices/EV gates, tiers and authorization under [PROBABILITY_OUTPUT_CONTRACT](PROBABILITY_OUTPUT_CONTRACT.md). No forecast, model, sizing, operational betsheet or wagering authority changes.

## Validation and changes

[Append-only evidence](evidence/20261217_week13_primary_batch16/review.json) records all48 cumulative IDs and 15 prior review hashes. Local validation passed original/archive-member hashes; existing prior-reference hashes; 69-outcome/765-roster uniqueness; valid final-score fields; ordered queued selection excluding45; exact names/orientation/scores; Central-date conversions; cumulative IDs/counts; Navy explicit ET scheduled conversion; next-three queue. Automated checks validate recorded observations and do not authenticate websites.

Only this report, new JSON evidence, PLAN_B and ROADMAP change. No production/evaluator code changes, fixed61 replay or unit-suite repetition. Branch readback and GitHub check inspection follow synchronization; absent checks are not CI success. Standing per-run reporting requirements remain present in [MODEL_ANALYSIS_REPORTING](../../handoff/MODEL_ANALYSIS_REPORTING.md). Original sources and prior reviews remain immutable; no evaluator-ledger replacement, modeldata import, model fitting/promotion or cash inference.

## Full plan status, blockers and next task

| Area | Current status |
|---|---|
| B1 segmentation | Six tasks Partial |
| B2 spread | Six Partial; model-specific tiers Pending |
| B3 moneyline | Evaluation, SRS calibration, favorite/underdog Partial; odds optimization, coherence, tiers Pending |
| B4 totals | PFPA evaluation and offense/defense Partial; four tasks Pending |
| B5 validation | Ten Partial; independent chronology/multiweek validation open |
| B6 portfolio/sizing | Five tasks Pending |
| B7 promotion/release | Pending: independent validation, Champion comparison, prospective evaluation, criteria and approval |
| B8 comprehensive probabilities / separate eligibility | Eight tasks Partial |

Unresolved: independent older training/feature and Week13 quote/build/execution clocks; original outcome producer receipt not recovered in the completed bounded saved-artifact search; four LOCAL_REVIEW provider crosswalks; distinct Challenger2 identity; exact original R47 native90-row ledger SHA-256 `8fb519760acbe3a471fca99bc4c465b60a99e77475fd4da9be13337b036fcf40` with matching original inputs/run receipt. These are specific evidence gaps, not global source-unavailability claims. New original independently timestamped evidence would unblock chronology; reconstruction/current publication metadata alone cannot.

No new authority is needed for batch17: 401869947 Coastal Carolina at James Madison; 401869954 Louisiana Tech at Georgia Southern; 401869959 Louisiana at Georgia State. Exclude prior48 and preserve original clocks/classifications. Advance multiweek supported-model validation only when its independent inputs qualify.
