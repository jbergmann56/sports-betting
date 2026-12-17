# Week 13 primary outcome review — batch 19

Recorded December 17, 2026 (America/Chicago). Authoritative source checkpoint: `9bc426ba30e516777a0569448feaa9755491edb1`, branch `research/ncaafb-plan-b-20261129`, PR #26 (currently closed with draft flag retained). Research-source supplement only.

## Objective and hypothesis

Test whether the next three queued retained Week13 game identities, finals and event dates agree with official school evidence. Source agreement can improve outcome coverage; it cannot authenticate original forecast timing. The latest PLAN_B and VERIFICATION_LEDGER_EVALUATOR were read first. Historical training/feature/quote chronology remains the priority; the latest plan supplies no new independent timing artifact clearing those gates. Completed bounded recovery searches, fixed61 finals and evaluator integration were not repeated. Continue this explicitly queued, unblocked source task.

## Exact inputs and selection

Unchanged recovered saved originals:
- `Sports-Betting/week13_finals.csv`, Library ID `libfile_a0e96d2368088191a47050e93e1d7679`, SHA-256 `a3d0d31574f4df54d8024b9b016f2f53e2f56e799248f17cf7c16c9d4d8fc9b3`.
- `Sports-Betting/NCAAFB_RESEARCH_AUTHORITY_R13.zip`, Library ID `libfile_d47bc04203d88191b521455ffa796894`, SHA-256 `5f93116453d6a00c736a375c593bb85c03256424ba68908ab8b51b5f1be9437e`.
- ZIP member `data/feature_audit/cfb_retrospective_schedule.csv`, SHA-256 `70bf24aa20bba17e95c1821f0af1a04943374a1e13588d70a47e333d697c0f4d`.

Population: 69 unique target finals, all with finite nonnegative integer score pairs represented as decimals, within 765 unique schedule rows. Retained target starts span November24 05:00UTC–November29 04:00UTC (November23–28 Central), with 41 TBD clocks. The original roster remains 0/69 completed-with-scores. The original yearless/undated On3 scoreboard source URL is not a producer receipt.

Include the next three targets ordered by retained start_date/game_id, excluding all prior54 reviewed IDs, exactly matching the latest queued task. No outcome, EV, probability or tier selection. Preserve retained labels/provider IDs/division provenance; do not newly certify provider crosswalks or classification.

## Method, comparator and results

Manually read official school recaps, game centers and box scores for opponent/orientation, final and explicit event date. Compare recorded observations against saved finals and retained starts converted with America/Chicago. The comparator is the saved source record, not another predictive model.

| ID / away at home | Saved and official final | Official event date | Retained Central date | State |
|---|---:|---|---|---|
| 401866474 Central Michigan at Ball State | 17–10 | 2026-11-28 | 2026-11-28, non-TBD | Date concordant |
| 401866475 Massachusetts at Bowling Green | 16–13 | 2026-11-28 | 2026-11-28, non-TBD | Date concordant; clock unresolved |
| 401870804 Kennesaw State at Western Kentucky | 35–31 | 2026-11-28 | 2026-11-28, non-TBD | Date concordant |

Original starts are17:00UTC for Central Michigan and Massachusetts and18:00UTC for Kennesaw State, all November28 and non-TBD. Date concordance does not certify clock concordance or pregame capture. Preserve originals.

Official evidence:
- Central Michigan: [Ball State recap](https://ballstatesports.com/news/2026/11/28/football-cardinals-drop-season-finale-versus-the-chippewas) and [box score](https://ballstatesports.com/sports/football/stats/2026/central-michigan/boxscore/14500) establish visitor17/home10 on November28 at Scheumann Stadium. Recap identifies Muncie; box-score city field is blank. The [Ball State preview dated November24](https://ballstatesports.com/news/2026/11/24/football-gameday-ball-state-plays-1-000th-football-game-on-fan-appreciation-day-vs-chippewas) explicitly schedules noonET, converting to17:00UTC and agreeing with retained scheduled UTC. Actual12:02PM display lacks an explicit timezone; no actual UTC inferred. Abbreviated Central Mich./Ball St. labels preserve the same institutions.
- Massachusetts: [Bowling Green game center](https://bgsufalcons.com/game-center/25019) and [box score](https://bgsufalcons.com/sports/football/stats/2026/massachusetts/boxscore/25019) establish visitor16/home13 on November28 at Doyt L. Perry Stadium, Bowling Green, Ohio. Source schedule3:30PM and actual03:32PM lack explicit zones; the [UMass preview dated November23](https://umassathletics.com/news/2026/11/23/football-heads-back-to-bowling-green-for-the-first-time-since-2015-on-saturday) also says3:30PM without an explicit zone in the selected text. Preserve all displays and original17:00UTC separately; do not call the exact clock concordant, infer a zoned actual kickoff or silently change the roster. Massachusetts/UMass is the same institution. The narrow review does not certify internal play-by-play chronology.
- Kennesaw State: [WKU recap](https://wkusports.com/news/2026/11/28/football-hilltoppers-fall-to-kennesaw-state-in-season-finale) and [box score](https://wkusports.com/sports/football/stats/2026/kennesaw-state/boxscore/13435) establish visitor35/home31 on November28 at Houchens Industries-L.T. Smith Stadium, Bowling Green, Kentucky. The [WKU preview dated November25](https://wkusports.com/news/2026/11/25/football-hilltoppers-close-regular-season-on-saturday-against-kennesaw-state) explicitly schedules noonCT, converting to18:00UTC and agreeing with retained scheduled UTC. Actual12:02PM display lacks an explicit zone; no actual UTC inferred.

Earlier-dated preview metadata is not independently authenticated historical capture. Other season records, statistics, conference labels and venue renamings are outside this review. Source division labels and provider IDs remain provenance rather than newly certified crosswalk/classification authority.

| Supplement coverage | Before | After | Batch19 |
|---|---:|---:|---:|
| Reviewed / target games | 54/69 | 57/69 (82.6%) | 3 |
| Official final pairs matching saved scores | 54 | 57 | 3 |
| Source-score conflicts | 0 | 0 | 0 |
| Retained CT dates concordant | 14 | 17 | 3 |
| Retained CT dates conflicting | 40 | 40 | 0 |
| Not yet reviewed in supplements | 15 | 12 | -3 |
| New timing-qualified / performance / prospective games | 0/0/0 | 0/0/0 | 0/0/0 |

## Frozen models, chronology and uncertainty

Unchanged model references: Champion V2; Challenger1/Continuous `FROZEN-CONTINUOUS-v1-20261023`; Shadow `NCAAFB-KEYAWARE-COHERENT-SLOPE-MLE-SHADOW-v3-20261119`; PFPA fixed prior-four average/equal weights/no fit. Distinct Challenger2 identity remains unsupported.

R13 declares feature cutoff November24 00:00UTC (November23 6PM Central), observed November27 03:50UTC (November26 9:50PM Central), and retrospective status. Independent feature observation, historical training, quote capture and build/execution chronology remain unverified. Quote-as-of and verified actual UTC kickoff remain null for all three new rows; declared cutoff is not an independently verified cutoff.

No new probabilities, paired model performance sample, Brier/log loss, calibration/error estimate, ROI, Kelly result or actual cash P&L is available from this review. Counts are descriptive source diagnostics on a deterministic retained population. No inferred population error rate, model superiority, independent out-of-sample or prospective evidence follows. The earlier-dated school previews clear no forecast-timing gate.

Missing probabilities remain explicit unsupported states, not 0.5 estimates or losses. Separate P(win), P(push), P(loss), eligibility, prices/EV gates, tiers and authorization under [PROBABILITY_OUTPUT_CONTRACT](PROBABILITY_OUTPUT_CONTRACT.md). No forecast, model, sizing, operational betsheet or wagering authority changes.

## Validation and changes

[Append-only evidence](evidence/20261217_week13_primary_batch19/review.json) records all57 cumulative IDs and 18 prior review hashes. Local validation passed original/archive-member hashes; existing prior-reference hashes; 69-outcome/765-roster uniqueness; valid final-score fields; ordered queued selection excluding54; exact names/orientation/scores; Central-date conversions; cumulative IDs/counts; Ball State ET/WKU CT scheduled conversions and equality to retained scheduled UTC; next-three queue. Automated checks validate recorded observations and do not authenticate websites.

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

No new authority is needed for batch20: 401871063 Liberty at Missouri State; 401871082 Sam Houston at Florida International; 401871083 New Mexico State at Middle Tennessee. Exclude prior57 and preserve original clocks/classifications. Advance multiweek supported-model validation only when its independent inputs qualify.
