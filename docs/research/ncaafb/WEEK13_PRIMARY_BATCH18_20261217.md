# Week 13 primary outcome review — batch 18

Recorded December 17, 2026 (America/Chicago). Authoritative source checkpoint: `b227176d8d95142a894062a111b6eb265e7d7348`, branch `research/ncaafb-plan-b-20261129`, PR #26 (currently closed with draft flag retained). Research-source supplement only.

## Objective and hypothesis

Test whether the next three queued retained Week13 game identities, finals and event dates agree with official school evidence. Source agreement can improve outcome coverage; it cannot authenticate original forecast timing. The latest PLAN_B and VERIFICATION_LEDGER_EVALUATOR were read first. Historical training/feature/quote chronology remains the priority; the latest plan supplies no new independent timing artifact clearing those gates. Completed bounded recovery searches, fixed61 finals and evaluator integration were not repeated. Continue this explicitly queued, unblocked source task.

## Exact inputs and selection

Unchanged recovered saved originals:
- `Sports-Betting/week13_finals.csv`, Library ID `libfile_a0e96d2368088191a47050e93e1d7679`, SHA-256 `a3d0d31574f4df54d8024b9b016f2f53e2f56e799248f17cf7c16c9d4d8fc9b3`.
- `Sports-Betting/NCAAFB_RESEARCH_AUTHORITY_R13.zip`, Library ID `libfile_d47bc04203d88191b521455ffa796894`, SHA-256 `5f93116453d6a00c736a375c593bb85c03256424ba68908ab8b51b5f1be9437e`.
- ZIP member `data/feature_audit/cfb_retrospective_schedule.csv`, SHA-256 `70bf24aa20bba17e95c1821f0af1a04943374a1e13588d70a47e333d697c0f4d`.

Population: 69 unique target finals, all with finite nonnegative integer score pairs represented as decimals, within 765 unique schedule rows. Retained target starts span November24 05:00UTC–November29 04:00UTC (November23–28 Central), with 41 TBD clocks. The original roster remains 0/69 completed-with-scores. The original yearless/undated On3 scoreboard source URL is not a producer receipt.

Include the next three targets ordered by retained start_date/game_id, excluding all prior51 reviewed IDs, exactly matching the latest queued task. No outcome, EV, probability or tier selection. Preserve retained labels/provider IDs/division provenance; do not newly certify provider crosswalks or classification.

## Method, comparator and results

Manually read official school game centers and recaps for opponent/orientation, final and explicit event date. Compare recorded observations against saved finals and retained starts converted with America/Chicago. The comparator is the saved source record, not another predictive model.

| ID / away at home | Saved and official final | Official event date | Retained Central date | State |
|---|---:|---|---|---|
| 401871102 Marshall at UL Monroe | 27–17 | 2026-11-28 | 2026-11-27, TBD | Date conflict |
| 401871103 Southern Miss at Old Dominion | 27–10 | 2026-11-28 | 2026-11-27, TBD | Date conflict |
| 401858540 Michigan at Ohio State | 0–45 | 2026-11-28 | 2026-11-28, non-TBD | Date concordant |

Marshall and Southern Miss original starts are `2026-11-28T05:00:00.000Z`, TBD. Michigan's original start is `2026-11-28T17:00:00.000Z`, non-TBD. Date concordance does not certify that clock or original pregame capture. Preserve all three values.

Official evidence:
- Marshall: [game center](https://herdzone.com/game-center/11551) and [recap](https://herdzone.com/news/2026/11/28/marshall-football-runs-past-ulm-27-17) establish visitor27/home17 at ULM on November28 in Monroe. UL Monroe/ULM denotes the same institution; keep original source labels. Explicit1PM ET/noonCT scheduled display agrees with the [preview dated November26](https://herdzone.com/news/2026/11/26/marshall-football-travels-to-ulm-for-saturdays-1-pm-season-finale); both zones convert to November28 18:00UTC.
- Southern Miss: [ODU's primary recap](https://odusports.com/news/2026/11/28/odu-football-falls-to-southern-miss-in-home-finale) establishes the visitor27/home10 final at S.B. Ballard Stadium, Norfolk. [Southern Miss's official-hosted AP recap](https://southernmiss.com/news/2026/11/28/football-southern-miss-forces-five-turnovers-to-defeat-odu-27-10-in-season-finale) agrees, but is syndicated corroboration rather than a second independent primary report. Its [preview dated November27](https://southernmiss.com/news/2026/11/27/golden-eagles-complete-football-season-saturday-at-old-dominion) explicitly schedules November28 noonCT, converting to18:00UTC.
- Michigan: [Ohio State game center](https://ohiostatebuckeyes.com/game-center/22225) and [Michigan recap](https://mgoblue.com/news/2026/11/28/football-michigan-shut-out-in-122nd-playing-of-the-game) establish visitor0/home45 on November28 at Ohio Stadium, Columbus. Selected pages display noon without an explicit timezone; no new UTC kickoff conversion or actual kickoff authentication is inferred.

Earlier-dated preview metadata is not independently authenticated historical capture. No exact actual kickoff UTC is established by these selected sources. Other season records, statistics, conference labels and venue renamings are outside this narrow review. Provider IDs and source division labels remain provenance, not newly certified classification/crosswalk authority.

| Supplement coverage | Before | After | Batch18 |
|---|---:|---:|---:|
| Reviewed / target games | 51/69 | 54/69 (78.3%) | 3 |
| Official final pairs matching saved scores | 51 | 54 | 3 |
| Source-score conflicts | 0 | 0 | 0 |
| Retained CT dates concordant | 13 | 14 | 1 |
| Retained CT dates conflicting | 38 | 40 | 2 |
| Not yet reviewed in supplements | 18 | 15 | -3 |
| New timing-qualified / performance / prospective games | 0/0/0 | 0/0/0 | 0/0/0 |

## Frozen models, chronology and uncertainty

Unchanged model references: Champion V2; Challenger1/Continuous `FROZEN-CONTINUOUS-v1-20261023`; Shadow `NCAAFB-KEYAWARE-COHERENT-SLOPE-MLE-SHADOW-v3-20261119`; PFPA fixed prior-four average/equal weights/no fit. Distinct Challenger2 identity remains unsupported.

R13 declares feature cutoff November24 00:00UTC (November23 6PM Central), observed November27 03:50UTC (November26 9:50PM Central), and retrospective status. Independent feature observation, historical training, quote capture and build/execution chronology remain unverified. Quote-as-of and verified actual UTC kickoff remain null for all three new rows; declared cutoff is not an independently verified cutoff.

No new probabilities, paired model performance sample, Brier/log loss, calibration/error estimate, ROI, Kelly result or actual cash P&L is available from this review. Counts are descriptive source diagnostics on a deterministic retained population. No inferred population error rate, model superiority, independent out-of-sample or prospective evidence follows. The earlier-dated Marshall and Southern Miss previews clear no forecast-timing gate.

Missing probabilities remain explicit unsupported states, not 0.5 estimates or losses. Separate P(win), P(push), P(loss), eligibility, prices/EV gates, tiers and authorization under [PROBABILITY_OUTPUT_CONTRACT](PROBABILITY_OUTPUT_CONTRACT.md). No forecast, model, sizing, operational betsheet or wagering authority changes.

## Validation and changes

[Append-only evidence](evidence/20261217_week13_primary_batch18/review.json) records all54 cumulative IDs and 17 prior review hashes. Local validation passed original/archive-member hashes; existing prior-reference hashes; 69-outcome/765-roster uniqueness; valid final-score fields; ordered queued selection excluding51; exact names/orientation/scores; Central-date conversions; cumulative IDs/counts; Marshall ET/CT and Southern Miss CT scheduled conversions; next-three queue. Automated checks validate recorded observations and do not authenticate websites.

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

No new authority is needed for batch19: 401866474 Central Michigan at Ball State; 401866475 Massachusetts at Bowling Green; 401870804 Kennesaw State at Western Kentucky. Exclude prior54 and preserve original clocks/classifications. Advance multiweek supported-model validation only when its independent inputs qualify.
