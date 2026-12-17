# Week 13 primary outcome review — batch 15

Recorded December 17, 2026 (America/Chicago). Source checkpoint: `5a560d807ff36fcb8cc0cc93549e5d590bd2a0ea` on `research/ncaafb-plan-b-20261129`; PR #26 remains the research context. This is retrospective source corroboration, not forecast validation.

## Objective and hypothesis

Test whether the next three queued retained Week 13 identities, away/home finals and event dates agree with official school evidence. Agreement can strengthen outcome-source coverage; it cannot establish when probabilities, features or quotes existed. Historical training/feature/quote chronology remains the priority and blocked on independent original timing evidence. The latest PLAN_B and VERIFICATION_LEDGER_EVALUATOR were read first; completed Week 12 finals and evaluator integration were not repeated.

## Sources, population and selection

The unchanged saved `Sports-Betting/week13_finals.csv` (Library ID `libfile_a0e96d2368088191a47050e93e1d7679`) contains 69 unique Week 13 target IDs with valid integer final pairs stored as decimals. Its undated, yearless On3 scoreboard URL is not a producer receipt. SHA-256: `a3d0d31574f4df54d8024b9b016f2f53e2f56e799248f17cf7c16c9d4d8fc9b3`.

The unchanged `Sports-Betting/NCAAFB_RESEARCH_AUTHORITY_R13.zip` (Library ID `libfile_d47bc04203d88191b521455ffa796894`) has SHA-256 `5f93116453d6a00c736a375c593bb85c03256424ba68908ab8b51b5f1be9437e`. Its `data/feature_audit/cfb_retrospective_schedule.csv` member has SHA-256 `70bf24aa20bba17e95c1821f0af1a04943374a1e13588d70a47e333d697c0f4d`, 765 unique schedule IDs and all 69 targets. Retained target starts span November 24 05:00UTC–November 29 04:00UTC (November 23–28 Central); 41 starts are TBD. The earlier snapshot remains 0/69 completed-with-scores and is not overwritten.

Include the next three targets ordered by retained `start_date, game_id`, excluding all 42 previously reviewed IDs, exactly as queued in PLAN_B. Do not select by result, probability, EV, tier or eligibility. Preserve provider IDs and source division labels without claiming independent provider/classification certification. Four separate LOCAL_REVIEW identities still require provider crosswalk evidence.

## Method and new observations

Manually read two official school pages per matchup, checking opponent/orientation, full final and explicit event date. Compare to saved final fields and retained UTC starts converted with America/Chicago. This compares source records, not models. A postgame schedule is not authenticated pregame capture.

| Retained ID / away at home | Saved and official final | Official event date | Retained CT date, TBD | Date comparison |
|---|---:|---|---|---|
| 401861969 UConn at Wyoming | 17–10 | 2026-11-28 | 2026-11-27, true | Conflict |
| 401862840 Tulsa at UTSA | 22–28 | 2026-11-27 | 2026-11-27, true | Concordant |
| 401862841 Army at Rice | 35–17 | 2026-11-28 | 2026-11-27, true | Conflict |

All three retained starts are `2026-11-28T05:00:00.000Z`. The date-only comparison neither endorses that placeholder clock nor repairs it.

Official evidence:
- UConn/Wyoming: [Wyoming recap](https://gowyo.com/news/2026/11/28/football-cowboys-fall-to-huskies-17-10-in-regular-season-finale) and [Wyoming box score](https://gowyo.com/sports/football/stats/2026/uconn/boxscore/6932). Recap scheduled 10AM and box-score actual 10:03AM displays have no explicit timezone; no actual UTC kickoff inferred.
- Tulsa/UTSA: [UTSA recap](https://goutsa.com/news/2026/11/27/roadrunners-secure-right-to-host-american-championship-game-with-28-22-victory-over-tulsa) and [UTSA schedule](https://goutsa.com/sports/football/schedule?path=football). Both identify Friday November 27 and 28–22. Target kickoff time is not established. The recap's 7PM December 5 reference belongs to the subsequent championship, not this game. The original roster note says “Will be played Nov. 27 or Nov. 28”; retain that ambiguity.
- Army/Rice: [Rice box score](https://riceowls.com/sports/football/stats/2026/army/boxscore/28824) and [Army game center](https://goarmywestpoint.com/game-center/20777). Rice lists actual 01:03PM without zone. Army explicitly schedules 2:00PM ET on November 28, converting to 19:00UTC/1PM Central. This scheduled conversion does not authenticate actual kickoff or original capture. Army/Army West Point labels refer to the same institution; source labels remain intact.

| Supplement measure | Before | After | New batch |
|---|---:|---:|---:|
| Reviewed / target games | 42/69 | 45/69 (65.2%) | 3 |
| Saved final pairs matching official sources | 42 | 45 | 3 |
| Source score conflicts | 0 | 0 | 0 |
| Retained CT dates concordant | 12 | 13 | 1 |
| Retained CT dates conflicting | 30 | 32 | 2 |
| Not yet reviewed in supplements | 27 | 24 | -3 |
| New timing-qualified / performance / prospective games | 0/0/0 | 0/0/0 | 0/0/0 |

## Model identity, clocks and evidence limits

Frozen references remain Champion V2; Challenger 1/Continuous `FROZEN-CONTINUOUS-v1-20261023`; Shadow `NCAAFB-KEYAWARE-COHERENT-SLOPE-MLE-SHADOW-v3-20261119`; PFPA fixed prior-four average, equal weights, no fit. No distinct Challenger 2 identity has been established.

The R13 receipt declares feature cutoff November 24 00:00UTC (November 23 6PM Central), observed November 27 03:50UTC (November 26 9:50PM Central), and explicit retrospective status. Independent per-feature observation, training, execution/build and quote-capture timing remains unverified. The declared feature cutoff is not a verified timestamp. Exact quote-as-of and verified actual UTC kickoff remain null for these three records. An explicit current scheduled clock supplies event information only.

No new Brier score, log loss, calibration/error estimate, ROI, Kelly result or actual cash P&L is available from this source review. There is no new paired model sample or out-of-sample/prospective evidence. Coverage counts describe the retained population, not predictive superiority or an inferred population conflict rate. Source labels/date discrepancies remain visible; no eligibility is inferred. Missing probabilities remain unsupported, not 0.5 or losing bets. Preserve separate P(win), P(push), P(loss), policy, tier and authorization per [the probability contract](PROBABILITY_OUTPUT_CONTRACT.md).

## Validation, changes and decision impact

The [append-only review supplement](evidence/20261217_week13_primary_batch15/review.json) references all 14 prior review text hashes and cumulative 45 IDs. Original/archive-member hashes, existing prior-reference hashes, 69-outcome/765-roster uniqueness, finite nonnegative integer finals, queued ordered selection/exclusions, exact identities/orientation/scores, Central-date conversions, cumulative IDs/counts, Army explicit ET conversion and next-three queue checks passed locally. This validates recorded observations; it does not automatically authenticate websites. The temporary validation script was adjusted to accept batch 1's legacy absence of prior_reviews; final validation passed.

Only this report, its JSON evidence, PLAN_B and ROADMAP are added/updated. No production/research evaluator code or frozen artifact is modified; no unit-suite or fixed61 replay is repeated. GitHub branch readback and check inspection follow the commit; zero checks would not mean CI passed. The standing all-model per-run reporting instructions remain present at [MODEL_ANALYSIS_REPORTING.md](../../handoff/MODEL_ANALYSIS_REPORTING.md).

These three reviews are a completed source subtask only. They do not repair source clocks, replace the evaluator ledger, import modeldata, change a model/probability/tier/eligibility/sizing rule, authorize bets or infer account results.

## Full current plan and blockers

| Workstream | Current status |
|---|---|
| B1 segmentation | Six tasks Partial |
| B2 spread | Six Partial; model-specific tiers Pending |
| B3 moneyline | Evaluation, SRS calibration, favorite/underdog Partial; odds optimization, coherence and tiers Pending |
| B4 totals | PFPA evaluation and offense/defense Partial; four tasks Pending |
| B5 validation | Ten tasks Partial; independent chronology/multiweek validation open |
| B6 portfolio/sizing | Five tasks Pending |
| B7 promotion/release | Pending: independent validation, Champion comparison, prospective evaluation, criteria and approval |
| B8 comprehensive probabilities / separate eligibility | Eight tasks Partial |

Precise unresolved evidence: independent older training/feature and Week13 quote/build/execution clocks; the original outcome producer receipt not recovered in the completed bounded saved-artifact search; four LOCAL_REVIEW provider crosswalks; distinct Challenger2 identity; exact R47 native 90-row ledger SHA-256 `8fb519760acbe3a471fca99bc4c465b60a99e77475fd4da9be13337b036fcf40` plus original matching inputs/run receipt. Prior bounded searches are not repeated without new artifacts, and are not a global claim of unavailability.

No new user authority is needed for the next safe review. New original timestamped evidence would unblock chronology; neither retrospective reconstruction nor a current download is a substitute.

Next task: batch16, excluding prior45: 401862842 Navy at Charlotte; 401862843 UAB at North Texas; 401864550 UTEP at Northern Illinois. Continue official event-date/orientation/final corroboration while preserving clocks/classifications and all independent forecast-timing gates. Revisit chronology only when new original evidence appears; advance supported multiweek comparisons only after their inputs qualify.
