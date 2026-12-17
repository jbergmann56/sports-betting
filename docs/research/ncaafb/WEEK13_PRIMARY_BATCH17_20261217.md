# Week 13 primary outcome review — batch 17

Recorded December 17, 2026 (America/Chicago). Authoritative source checkpoint: `fb79e8e9ed457f8b3558e3bc3ad9d52731c29a6e`, branch `research/ncaafb-plan-b-20261129`, PR #26 (currently closed with draft flag retained). Research-source supplement only.

## Objective and hypothesis

Test whether the next three queued retained Week13 game identities, finals and event dates agree with official school evidence. Source agreement can improve outcome coverage; it cannot authenticate original forecast timing. The latest PLAN_B and VERIFICATION_LEDGER_EVALUATOR were read first. Historical training/feature/quote chronology remains the priority; the latest plan supplies no new independent timing artifact clearing those gates. Completed bounded recovery searches, fixed61 finals and evaluator integration were not repeated. Continue this explicitly queued, unblocked source task.

## Exact inputs and selection

Unchanged recovered saved originals:
- `Sports-Betting/week13_finals.csv`, Library ID `libfile_a0e96d2368088191a47050e93e1d7679`, SHA-256 `a3d0d31574f4df54d8024b9b016f2f53e2f56e799248f17cf7c16c9d4d8fc9b3`.
- `Sports-Betting/NCAAFB_RESEARCH_AUTHORITY_R13.zip`, Library ID `libfile_d47bc04203d88191b521455ffa796894`, SHA-256 `5f93116453d6a00c736a375c593bb85c03256424ba68908ab8b51b5f1be9437e`.
- ZIP member `data/feature_audit/cfb_retrospective_schedule.csv`, SHA-256 `70bf24aa20bba17e95c1821f0af1a04943374a1e13588d70a47e333d697c0f4d`.

Population: 69 unique target finals, all with finite nonnegative integer score pairs represented as decimals, within 765 unique schedule rows. Retained target starts span November24 05:00UTC–November29 04:00UTC (November23–28 Central), with 41 TBD clocks. The original roster remains 0/69 completed-with-scores. The original yearless/undated On3 scoreboard source URL is not a producer receipt.

Include the next three targets ordered by retained start_date/game_id, excluding all prior48 reviewed IDs, exactly matching the latest queued task. No outcome, EV, probability or tier selection. Preserve retained labels/provider IDs/division provenance; do not newly certify provider crosswalks or classification.

## Method, comparator and results

Manually read official school recaps, game centers and box scores for opponent/orientation, final and explicit event date. Compare recorded observations against saved finals and retained starts converted with America/Chicago. The comparator is the saved source record, not another predictive model.

| ID / away at home | Saved and official final | Official event date | Retained Central date | State |
|---|---:|---|---|---|
| 401869947 Coastal Carolina at James Madison | 10–66 | 2026-11-28 | 2026-11-27, TBD | Date conflict |
| 401869954 Louisiana Tech at Georgia Southern | 3–41 | 2026-11-28 | 2026-11-27, TBD | Date conflict |
| 401869959 Louisiana at Georgia State | 40–38 | 2026-11-28 | 2026-11-27, TBD | Date conflict |

Each original start is `2026-11-28T05:00:00.000Z`. Preserve those TBD clocks unchanged.

Official evidence:
- Coastal/JMU: [JMU recap](https://jmusports.com/news/2026/11/28/football-jmu-buries-coastal-in-senior-day-victory) and [box score](https://jmusports.com/sports/football/stats/2026/coastal-carolina/boxscore/20921) establish visitor10/home66 on November28 at Bridgeforth Stadium in Harrisonburg. Scheduled2PM and actual02:02PM displays lack explicit timezone; no actual UTC inferred.
- LouisianaTech/GeorgiaSouthern: [game center](https://gseagles.com/game-center/17437) and [box score](https://gseagles.com/sports/football/stats/2026/louisiana-tech/boxscore/17437) establish visitor3/home41 on November28 at Allen E. Paulson Stadium, Statesboro. Scheduled12PM and actual12:07PM lack explicit timezone; no actual UTC inferred.
- Louisiana/GeorgiaState: [Louisiana game center](https://ragincajuns.com/game-center/15367) and [Georgia State box score](https://georgiastatesports.com/sports/football/stats/2026/louisiana/boxscore/10473) establish visitor40/home38 on November28. The box-score site field is blank; Louisiana's page identifies Atlanta and Center Parc Credit Union Stadium. Preserve that source distinction rather than claiming every field is complete. Actual02:02PM lacks timezone.
- Louisiana's schedule explicitly displays1PM CT /2PM ET, agreeing with the [Georgia State preview dated November23](https://georgiastatesports.com/news/2026/11/23/football-panthers-host-louisiana-for-senior-day.aspx). Both scheduled zones convert to November28 19:00UTC. This current read of an earlier-dated preview is event-schedule evidence, not independently authenticated historical capture, quote/feature timing or actual UTC kickoff.

Other season records, statistical differences and conference labels are outside this outcome/date review. Preserve original names, division labels and provider identifiers without new classification/crosswalk certification.

| Supplement coverage | Before | After | Batch17 |
|---|---:|---:|---:|
| Reviewed / target games | 48/69 | 51/69 (73.9%) | 3 |
| Official final pairs matching saved scores | 48 | 51 | 3 |
| Source-score conflicts | 0 | 0 | 0 |
| Retained CT dates concordant | 13 | 13 | 0 |
| Retained CT dates conflicting | 35 | 38 | 3 |
| Not yet reviewed in supplements | 21 | 18 | -3 |
| New timing-qualified / performance / prospective games | 0/0/0 | 0/0/0 | 0/0/0 |

## Frozen models, chronology and uncertainty

Unchanged model references: Champion V2; Challenger1/Continuous `FROZEN-CONTINUOUS-v1-20261023`; Shadow `NCAAFB-KEYAWARE-COHERENT-SLOPE-MLE-SHADOW-v3-20261119`; PFPA fixed prior-four average/equal weights/no fit. Distinct Challenger2 identity remains unsupported.

R13 declares feature cutoff November24 00:00UTC (November23 6PM Central), observed November27 03:50UTC (November26 9:50PM Central), and retrospective status. Independent feature observation, historical training, quote capture and build/execution chronology remain unverified. Quote-as-of and verified actual UTC kickoff remain null for all three new rows; declared cutoff is not an independently verified cutoff.

No new probabilities, paired model performance sample, Brier/log loss, calibration/error estimate, ROI, Kelly result or actual cash P&L is available from this review. Counts are descriptive source diagnostics on a deterministic retained population. No inferred population error rate, model superiority, independent out-of-sample or prospective evidence follows. The earlier-dated Georgia State preview clears no forecast-timing gate.

Missing probabilities remain explicit unsupported states, not 0.5 estimates or losses. Separate P(win), P(push), P(loss), eligibility, prices/EV gates, tiers and authorization under [PROBABILITY_OUTPUT_CONTRACT](PROBABILITY_OUTPUT_CONTRACT.md). No forecast, model, sizing, operational betsheet or wagering authority changes.

## Validation and changes

[Append-only evidence](evidence/20261217_week13_primary_batch17/review.json) records all51 cumulative IDs and 16 prior review hashes. Local validation passed original/archive-member hashes; existing prior-reference hashes; 69-outcome/765-roster uniqueness; valid final-score fields; ordered queued selection excluding48; exact names/orientation/scores; Central-date conversions; cumulative IDs/counts; Louisiana/Georgia State explicit CT/ET scheduled conversions; next-three queue. Automated checks validate recorded observations and do not authenticate websites.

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

No new authority is needed for batch18: 401871102 Marshall at UL Monroe; 401871103 Southern Miss at Old Dominion; 401858540 Michigan at Ohio State. Exclude prior51 and preserve original clocks/classifications. Advance multiweek supported-model validation only when its independent inputs qualify.
