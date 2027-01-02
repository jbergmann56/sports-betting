# NHL Plan A research roadmap and log

[Current plan and next steps](decisions/nhl-plan-a-current-progress.md)

- [x] NHL Plan A recovered the pinned V14 archive and reproduced the original checkpoint and four season-forward benchmark scores. The fresh output digest and remaining registry gate are recorded in [the research package](decisions/nhl-plan-a-research-package-v2.md#v14-source-recovery-and-fresh-executable-replay).
- [x] NHL Grand Salami retrospective forecast comparison across eight direct regular-season lines and five methods/benchmarks, with prior-season cutoffs and source-linked rows. See the [forecast ledger](reproduction/nhl-2026-12-04/gs_direct_forecast_comparison.csv).
- [x] Trace the failed NHL segment workbook export to its originating message and distinguish the linked prospective registry using both original archive member hashes. See the [registry recovery record](decisions/nhl-plan-a-research-package-v2.md#december-18-2026-2051-utc--original-registry-export-and-successor-identity).
- [x] Verify final scores for all 1,009 pre-2023 market-gap games against pinned NHL club schedules. [Per-game evidence](reproduction/nhl-2026-12-04/pre2023_official_result_audit.csv).
- [x] Trace the single-sided 2020–21 totals export to its upstream conversion and map 941 secondary-source counterpart prices with explicit provenance limits. [Research evidence](reproduction/nhl-2026-12-04/season_end_2021_secondary_totals.csv).
- [x] Recover both SBRO publisher workbooks and pin the original Excel cells for the 1,009 pre-2023 gap games. [Publisher row map](reproduction/nhl-2026-12-04/sbro_publisher_gap.csv).
- [x] Locate Bovada rendered price boards in 30 Common Crawl indexes and screen 603 coupon observations against nominal event time. [Timing ledger](reproduction/nhl-2026-12-04/cc_nhl_rendered_coupon_timing.csv).
- [x] Match archived rendered Bovada game coupons to league starts and audit side identifiers. [400-observation audit](reproduction/nhl-2026-12-04/cc_nhl_schedule_audit.csv).
- [x] Verify all 63 archived companion requests and check the Bovada event index on all 54 rendered-board dates. [Same-day evidence](reproduction/nhl-2026-12-04/cc_nhl_bovada_companion_index.json).
- [x] Reconcile the 78-date manual NHL Grand Salami research handoff to exact game IDs, final goals, V14 inputs and independently captured direct lines. [Date-level comparison](reproduction/nhl-2026-12-04/gs_manual_handoff_audit.csv).
- [x] Reproduce all four historical Grand Salami handoff outputs from both original workbooks and the pinned V13/V14 inputs. [Source replay manifest](reproduction/nhl-2026-12-04/gs_manual_source_replay.json).
- [x] Stratify 728 existing season-forward NHL Grand Salami evaluations by provenance of constituent totals, with season-level results and paired calendar-week intervals. [Scores](reproduction/nhl-2026-12-04/gs_provenance_performance.csv).
- [x] Fingerprint private NHL HTML snapshots and audit capture/side metadata and selected companion evidence. [392-file inventory](reproduction/nhl-2026-12-04/private_nhl_html_inventory.csv).
- [x] Compare the private Bovada pages with both historical workbooks at the individual market-field level, preserving ambiguous rows and source versions. [Comparison ledger](reproduction/nhl-2026-12-04/private_nhl_workbook_comparison.csv).
- [x] Consolidate verified NHL historical coverage, model results and remaining research gates in the [Plan A package](decisions/nhl-plan-a-research-package-v2.md).
- [x] Compare signed Day-0 and PuckCast home-win calibration on three matched December slates. [Research report](decisions/2026-12-18-2133-nhl-day0-puckcast-home-calibration.md).
- [x] Score the three matched Day-0 puck-line and totals slates with explicit push outcomes. [Results](decisions/2026-12-18-2236-nhl-day0-pl-ou.md).
- [x] Test the direction of the December Day-0 puck-line finding on a later archived board. [Second-week comparison](decisions/2026-12-18-2331-nhl-day0-pl-second-week.md).
- [x] Compare V15 and Day-0 totals on 15 matched December games and decompose the log-loss difference. [Dated report](decisions/2026-12-19-0036-nhl-v15-december-totals.md).
- [x] Evaluate Day-0 and V15 push forecasts across two archived weeks, separating integer and half-goal totals. [Paired audit](decisions/2026-12-19-0137-nhl-push-calibration.md).
- [x] Evaluate full three-outcome totals forecasts across 43 matched December games. [Two-week comparison](decisions/2026-12-19-nhl-two-week-totals.md).
- [x] Verify Week 8 home ML output identity and compare 43 games with Day-0. [Research report](decisions/2026-12-19-nhl-week8-paired-ml.md).
- [x] Verify Week 8 PL and OU sides, push handling and paired outcome scores on 43 games. [Results](decisions/2026-12-19-nhl-week8-pl-ou.md).
- [x] Verify pregame availability of three PuckCast ML forecasts against GitHub artifact creation and NHL starts. [Report](decisions/2026-12-19-nhl-puckcast-dec01-ci.md).
- [x] Check native SQLite forecasts for the three December 1 PuckCast games and identify the private snapshot registry. [Source audit](decisions/2026-12-19-nhl-dec01-sqlite-forecast-coverage.md).
- [x] Trace the SQLite registry citation and independently reconcile 25 November external-benchmark game outcomes. [Source report](decisions/2026-12-19-nhl-migration-chat-november-baselines.md).
- [x] Recover both November four-model packages and independently reproduce the 25 paired external moneyline comparisons. [Report](decisions/2026-12-19-nhl-november-external-paired-ml.md).
- [x] Reconstruct November 14 external totals from the archived goal means and evaluate the paired Day-0/V15 outcomes. [Report](decisions/2026-12-19-nhl-nov14-derived-totals.md).
- [x] Verify publication chronology and 13 printed pregame probabilities on the November 17 NHL slate. [Evidence](decisions/2026-12-19-nhl-nov17-forecast-clock.md).
- [x] Check public November PuckCast capture availability and target-season historical odds provenance. [Source eligibility](decisions/2026-12-19-nhl-public-archive-eligibility.md).
- [x] Check the November 6.5-goal calibration hypothesis on later paired December forecasts. [Results](decisions/2026-12-19-nhl-65-goal-followup.md).
- [x] Predeclare an eight-week 6.5-goal calibration study and record a separate pre-start totals snapshot. [Prospective protocol](decisions/2026-12-19-nhl-prospective-totals-cohort.md).
- [x] Quantify complete historical NHL slates and first-start capture coverage across 678 league dates. [Date-level audit](decisions/2026-12-19-nhl-v4-slate-coverage.md).
- [x] Find complete alternate Bovada boards captured before the first game on each league date. [Provenance audit](decisions/2026-12-19-nhl-first-start-alternates.md).
- [x] Measure calendar-block and season-phase coverage of the three-season NHL quote cohort. [Coverage limits](decisions/2026-12-19-nhl-weekly-quote-coverage.md).
- [x] Identify the recovered November comparator and quantify physical-game overlap with its archived training controls. [Release and overlap audit](decisions/2026-12-19-nhl-november-rollout-training-overlap.md).
- [x] Verify membership and market coverage of the retrospective 2025 Day-0 research fold against the historical Bovada cohort. [Fold audit](decisions/2026-12-19-nhl-day0-2025-fold-coverage.md).
- [x] Publish the consolidated three-season historical NHL market-side reconstruction with individual quote provenance. [Ledger](reproduction/nhl-2026-12-04/wayback_v4_selected_sides.csv).
- [x] Reconcile all 1,218 selected historical NHL side records to the 33 retained bookmaker response bodies. [Offline parity audit](decisions/2026-12-19-nhl-v4-raw-body-parity.md).
- [x] Verify raw NHL main-period/open flags and team orientation for the selected three-season quote ledger. [Evidence](decisions/2026-12-19-nhl-raw-market-eligibility.md).
- [x] Verify all earlier NHL quote sides against retained responses, both team schedules and the pre-2023 gap evidence. [Audit](decisions/2026-12-19-nhl-pre2023-raw-schedule-parity.md).
- [x] Reconcile the [Plan A package summary](decisions/nhl-plan-a-research-package-v2.md) with verified quote coverage, training overlap and paired model results through ba5470f.
- [x] Attribute the December paired moneyline Brier difference to favorite agreement. [Analysis](decisions/2026-12-19-nhl-ml-favorite-agreement.md).
- [x] Check date and week sensitivity of paired NHL moneyline Brier scores. [Results](decisions/2026-12-19-nhl-ml-date-sensitivity.md).
- [x] Decompose integer-line totals log loss into push and conditional direction. [Run report](decisions/2026-12-19-nhl-integer-total-log-loss.md).
- [x] Verify remote pre-start timestamp and grade NYI–VGK 6.0 against the official final. [Report](decisions/2026-12-19-nhl-nyi-vgk-pregame-grade.md).
- [x] Compare Grand Salami integer split and Poisson using paired ordered totals scores across four seasons. [Run report](decisions/2026-12-19-nhl-gs-ordered-totals.md).
- [x] Audit Grand Salami push calibration across four season-forward integer-line cohorts. [Run report](decisions/2026-12-19-nhl-gs-integer-push.md).
- [x] Quantify the V14 push-mass log-loss cost on direct half-goal Grand Salami totals. [Run report](decisions/2026-12-19-nhl-gs-direct-push-cost.md).
- [x] Compare frozen December puck-line forecasts with earlier-window cover rates by signed line. [Run report](decisions/2026-12-19-nhl-pl-earlier-cover-baseline.md).
- [x] Test prior-season scoring-rate carryover on Grand Salami Poisson totals. [Run report](decisions/2026-12-19-nhl-gs-prior-season-rate.md).
- [x] Check season-forward Grand Salami scoring-rate shifts within constituent source classes. [Run report](decisions/2026-12-19-nhl-gs-rate-source-composition.md).
- [x] Test expanding current-season weekly rates against the Grand Salami Poisson benchmark. [Run report](decisions/2026-12-19-nhl-gs-current-season-weekly-rate.md).
- [x] Attribute weekly Grand Salami scoring-rate errors to opening and later weeks. [Run report](decisions/2026-12-19-nhl-gs-weekly-opening-loss.md).
- [x] Enroll all nine December 19 PuckCast moneyline forecasts before first start. [Run report](decisions/2026-12-19-nhl-puckcast-nine-pregame.md).
- [x] Enroll paired MomentumNHL forecasts for the nine December 19 PuckCast games. [Run report](decisions/2026-12-19-nhl-momentum-pregame-paired.md).
- [x] Freeze December 19 paired external total-goal projections before first puck drop. [Run report](decisions/2026-12-19-nhl-external-goal-projections.md).
- [x] Verify final-only grading and missing projection handling for the prospective December 19 cohort. [Report](decisions/2026-12-19-nhl-external-grading-check.md).
- [x] Enroll nine day-ahead PuckCast forecasts for the December 20 horizon comparison. [Report](decisions/2026-12-19-nhl-dec20-preliminary-ml.md).
- [x] Grade the first final from the paired December 19 publisher cohort. [Report](decisions/2026-12-19-nhl-external-first-final.md).
- [x] Grade the Florida final and reconcile the two completed paired publisher games. [Report](decisions/2026-12-19-nhl-external-second-final.md).
- [x] Bound the paired nine-game publisher score differences conditional on the first two finals. [Report](decisions/2026-12-19-nhl-external-unresolved-score-range.md).
- [x] Verify ML/PL probability nesting on 43 paired Day-0 and Week 8 games. [Report](decisions/2026-12-19-nhl-ml-pl-nesting.md).
- [x] Grade the Edmonton final against frozen publisher forecasts. [Report](decisions/2026-12-20-nhl-external-third-final.md).
- [x] Score the three-outcome winning margin implied by paired frozen ML and PL forecasts. [Report](decisions/2026-12-20-nhl-three-margin-scores.md).
- [x] Verify common publisher totals samples across all partial completion orders by subset. [Report](decisions/2026-12-20-nhl-external-paired-denominators.md).
- [x] Grade five new December 19 finals and verify the nine-game ML ranking under either remaining winner. [Report](decisions/2026-12-20-nhl-external-eight-finals.md).
- [x] Compare pregame publisher moneylines to their projected goals under independent Poisson scoring. [Report](decisions/2026-12-20-nhl-publisher-goals-ml-consistency.md).
- [x] Score the aggregate home-away SRS challenger at fixed spread thresholds across four seasons. [Run report](decisions/2026-12-20-nhl-gs-aggregate-spread-srs.md).
- [x] Complete the prospective December 19 external ML and total-goal comparison. [Report](decisions/2026-12-20-nhl-dec19-external-final.md).
- [x] Compare aggregate spread model probabilities at eight directly archived bookmaker handicaps. [Report](decisions/2026-12-20-nhl-gs-direct-spread-probabilities.md).
- [x] Freeze the full December 20 game-day PuckCast and MomentumNHL forecasts before the first start. [Report](decisions/2026-12-20-nhl-pregame-horizon-pair.md).
- [x] Enroll December 20 publisher goal projections and a prior-slate benchmark before first start. [Report](decisions/2026-12-20-nhl-dec20-external-goal-enrollment.md).
- [x] Compare conditional aggregate moneyline probabilities on eight direct pregame boards. [Report](decisions/2026-12-20-nhl-gs-direct-conditional-ml.md).
- [x] Match historical Bovada glossary and hockey rules to eight archived aggregate boards. [Report](decisions/2026-12-20-nhl-gs-historical-settlement-sources.md).
- [x] Publish the first NHL regulation-completion audit for 84 aggregate slate members (56 verified, 28 pending). [Report](decisions/2026-12-20-nhl-gs-member-completion.md).
- [x] Complete the official-time audit for all 84 members of the eight regular-season Grand Salami boards. [Report](decisions/2026-12-20-nhl-gs-member-completion-final.md).
- [x] Measure within-slate cross-game errors in aggregate home-away margins across four seasons. [Report](decisions/2026-12-20-nhl-gs-margin-residual-dependence.md).
- [x] Check season-forward coverage and width of aggregate margin prediction intervals. [Report](decisions/2026-12-20-nhl-gs-margin-interval-coverage.md).
- [x] Grade the first December 20 game against both PuckCast horizons and the fixed external benchmarks. [Report](decisions/2026-12-20-nhl-ott-chi-prospective-grade.md).
- [x] Verify 609 historical two-sided NHL market pairs for market-relative calibration inputs. [Report](decisions/2026-12-20-nhl-historical-paired-price-readiness.md).
- [x] Confirm both native totals forecasts for all four remaining December 21 games against official pregame status. [Report](decisions/2026-12-21-nhl-four-pregame-pairs.md).
- [x] Reconcile the recovered Washington–Toronto totals pair to official actual start. [Report](decisions/2026-12-21-nhl-wsh-tor-start.md).
- [x] Measure December 21 moneyline probability agreement across both native models and both publishers. [Report](decisions/2026-12-21-nhl-ml-pregame-agreement.md).
- [x] Quantify home-win calibration on two matched native and external moneyline slates. [Report](decisions/2026-12-21-nhl-matched-home-ml-calibration.md).
- [x] Reconcile the first December 21 final and grade paired moneyline and puck-line forecasts. [Report](decisions/2026-12-21-nhl-first-final-ml-pl.md).
- [x] Test single-game sensitivity of the December 20 paired puck-line comparison. [Report](decisions/2026-12-21-nhl-dec20-puck-line-sensitivity.md).
- [x] Compare paired NHL puck-line Brier scores across the December 19 and 20 slates. [Report](decisions/2026-12-21-nhl-two-date-puck-line.md).
- [x] Grade the two archived publisher goal projections against the first December 21 final and registered benchmark. [Report](decisions/2026-12-21-nhl-first-final-publisher-goals.md).
- [x] Check nested moneyline and puck-line events for both native models across five December 21 games. [Report](decisions/2026-12-21-nhl-native-margin-consistency.md).
- [x] Reconcile both December 21 eastern evening starts against the frozen NHL totals pairs. [Report](decisions/2026-12-22-nhl-eastern-starts.md).
- [x] Quantify push eligibility in the 203 verified historical NHL total-price pairs. [Report](decisions/2026-12-22-nhl-historical-totals-push-coverage.md).
- [x] Audit historical NHL price capture horizons relative to scheduled league starts. [Report](decisions/2026-12-22-nhl-historical-price-horizons.md).
- [x] Measure capture-date concentration in the 203-game historical NHL quote sample. [Report](decisions/2026-12-22-nhl-historical-capture-date-coverage.md).
- [x] Verify Utah–Vancouver puck drop against the frozen native totals pair using the official venue offset. [Report](decisions/2026-12-22-nhl-utah-vancouver-start.md).
- [x] Verify Columbus–Philadelphia overtime settlement and grade paired ML and PL forecasts. [Report](decisions/2026-12-22-nhl-columbus-philadelphia-final.md).
- [x] Confirm the fifth native pregame start and grade St. Louis–Florida. [Report](decisions/2026-12-22-nhl-vegas-start-stl-final.md).
- [x] Grade publisher goal projections against three December 21 finals and the registered benchmark. [Report](decisions/2026-12-22-nhl-three-final-publisher-goals.md).
- [x] Reconcile bookmaker and league scheduled starts against historical capture times for 203 NHL games. [Report](decisions/2026-12-22-nhl-historical-dual-clock.md).
- [x] Verify the recovered challenger registry rows and their chronology against the historical v0.1 target. [Report](decisions/2026-12-22-nhl-registry-candidate-chronology.md).
- [x] Pin the six original quote sides per game across 27 complete historical NHL dates. [Manifest and reproduction](decisions/2026-12-22-nhl-complete-slate-manifest.md).
- [x] Identify missing game boards and exact UTC capture deadlines on all 18 partially recovered NHL dates. [Recovery targets](decisions/2026-12-22-nhl-partial-slate-targets.md).
- [x] Check the October 21, 2022 recovery targets against the dated Bovada event-path index and full pregame coupon. [Evidence](decisions/2026-12-22-nhl-oct21-targeted-recovery.md).
- [x] Recover the complete April 14, 2025 six-game Bovada slate, including two previously missing game boards. [Evidence and supplement](decisions/2026-12-22-nhl-april14-complete-recovery.md).
- [x] Recover and verify full January 10 and November 14, 2024 Bovada NHL slates from the hockey-wide endpoint. [Report](decisions/2026-12-22-nhl-hockey-wide-season-recovery.md).
- [x] Reconcile 16 archived hockey URL variants to exact verified capture identities and record unresolved query windows. [Report](decisions/2026-12-22-nhl-hockey-prefix-audit.md).
- [x] Resolve the May–June 2024 Bovada hockey-path archive query gap and reconcile both eligible bodies. [Report](decisions/2026-12-22-nhl-may-june-index-resolution.md).
- [x] Reconcile all verified historical NHL quote supplements by season and first-start eligibility in the authoritative research package. [December 22 checkpoint](decisions/nhl-plan-a-research-package-v2.md#december-22-historical-market-recovery-checkpoint).
- [x] Reconcile the fourth December 21 official NHL settlement and grade the frozen Utah–Vancouver ML and PL forecasts. [Report](decisions/2026-12-22-nhl-utah-vancouver-final.md).
- [x] Search known multisport pregame URLs across target seasons and preserve unverified archive leads. [Report](decisions/2026-12-22-nhl-multisport-cross-season.md).
- [x] Recover two earlier Bovada editions for four October 2024 games and reconcile all five previously unresolved multisport requests. [Report](decisions/2026-12-22-nhl-early-multisport-editions.md).
- [x] Inspect Drive revision availability and current model-tab headers for the older NHL database workbooks. [Evidence](decisions/2026-12-22-nhl-drive-revision-leads.md).
- [x] Screen retrievable dated NHL workbook revisions for original registry markers and record rate-limited checks. [Audit](decisions/2026-12-22-nhl-workbook-revision-markers.md).
- [x] Complete all 17 listed historical workbook CSV revision marker checks after retrying the six unavailable exports. [Results](decisions/2026-12-22-nhl-workbook-revision-markers.md#six-outstanding-csv-marker-checks-completed).
- [x] Check the legacy v2 NHL and all-sports event paths across three seasons and reconcile the only pregame NHL coupon. [Report](decisions/2026-12-22-nhl-legacy-v2-endpoint.md).
- [x] Reconcile early and later price editions, contract changes and bookmaker event IDs on four historical opening games. [Report](decisions/2026-12-22-nhl-opening-price-contract-changes.md).
- [x] Replay the entire selected historical NHL quote cohort and its verified supplements against the original bookmaker responses. [Reproduction](decisions/2026-12-22-nhl-combined-quote-raw-replay.md).
- [x] Check all recovered historical book event IDs against observed SQLite NHL score records and identify the embedded registry revision. [Report](decisions/2026-12-22-nhl-sqlite-cohort-linkage.md).
- [x] Check dated NHL betsheet SQLite copies for distinct historical forecast snapshots and observation timestamps. [Inventory](decisions/2026-12-22-nhl-betsheet-sqlite-linkage.md).
- [x] Compare the first four official December 21 finals on a matched ML/PL panel. [Interim research](decisions/2026-12-22-nhl-four-final-paired-loss.md).
- [x] Materialize paired market references and push eligibility for all 696 recovered market editions. [Ledger and method](decisions/2026-12-22-nhl-all-edition-market-references.md).
- [x] Freeze the 28-date prospective totals schedule and its unplayed denominator. [Schedule and provenance](decisions/2026-12-22-nhl-prospective-window-schedule.md).
- [x] Reconcile all five December 21 official finals and score the full paired ML/PL slate. [Research report](decisions/2026-12-22-nhl-full-slate-paired-loss.md).
- [x] Screen the existing timestamped coupon cache against 119 partial-slate targets and identify in-play-only matches. [Report](decisions/2026-12-22-nhl-partial-slate-cache-hits.md).
- [x] Check seven-day pre-cutoff archive windows for every partial historical NHL slate. [Receipts and results](decisions/2026-12-22-nhl-seven-day-partial-index.md).
- [x] Verify the project settings export and trace both NHL registry entries to their source conversation. [Provenance audit](decisions/2026-12-22-nhl-settings-export-provenance.md).
- [x] Recover the November 17 and 18 comparison packages and replay all 11 official finals with a separate forecast timing gate. [Report](decisions/2026-12-22-nhl-nov17-recovered-replay.md).
- [x] Match November 17 pregame probability displays to recovered ledger values and document publisher timing gaps. [Evidence](decisions/2026-12-22-nhl-nov17-pregame-displays.md).
- [x] Identify the structural champion registry and match its historical replay population against the recovered 218-game quote cohort. [Audit](decisions/2026-12-22-nhl-structural-registry-overlap.md).
- [x] Reconcile the 28 overlapping historical structural price tracks against all retained Bovada editions. [Price and contract parity](decisions/2026-12-22-nhl-structural-price-parity.md).
- [x] Trace ten exact historical totals through the structural ledger to raw workbook cells and verify the missing time fields. [Source evidence](decisions/2026-12-22-nhl-ten-total-source-rows.md).
- [x] Cross-check all pre-2023 missing moneylines against direct V3 observation and repair records. [Targets and findings](decisions/2026-12-22-nhl-pre2023-ml-repair-overlap.md).
- [x] Check seven-day pregame Bovada API windows for each missing pre-2023 moneyline. [Query and body audit](decisions/2026-12-22-nhl-ten-ml-window-recovery.md).
- [x] Verify archived public NHL pages for ten missing moneylines and distinguish the January Seattle listing from the February rescheduled game. [Report](decisions/2026-12-22-nhl-public-page-postponement.md).
- [x] Verify the November 14 MomentumNHL and native benchmark against all 14 official finals. [Outcome replay](decisions/2026-12-22-nhl-nov14-official-replay.md).
- [x] Match 16 November 14 pregame displays and trace the slate-level V15 forecast to the recovered game means. [Evidence](decisions/2026-12-22-nhl-nov14-pregame-displays.md).
- [x] Reconcile the V14 illustrative direct lines and archive-backed Bovada direct-line cohort by date and push eligibility. [Findings](decisions/2026-12-22-nhl-grand-salami-direct-cohorts.md).
- [x] Reproduce the November 14 aggregate margin forecast and spread displays from original V13 training rows. [Numerical replay](decisions/2026-12-22-nhl-nov14-margin-replay.md).
- [x] Preserve the 11 early December 22 PuckCast ML forecasts before the first start. [Enrollment](decisions/2026-12-22-nhl-dec22-early-puckcast.md).
- [x] Verify MomentumNHL final-page probability revisions against the five frozen December 21 pregame observations. [Edition audit](decisions/2026-12-22-nhl-momentum-final-page-edition.md).
- [x] Audit Downloads and recursively screen NHL archive contents for original v0.1 composite and router references. [Report](decisions/2026-12-22-nhl-downloads-registry-scan.md).
- [x] Freeze the prior-slate and seven-day goal forecasts for all 11 December 22 matchups. [Inputs and protocol](decisions/2026-12-22-nhl-dec22-pregame-goal-baselines.md).
- [x] Verify ten V14 Grand Salami example outcomes against 75 distinct official finals. [Source reconciliation](decisions/2026-12-22-nhl-v14-direct-official-finals.md).
- [x] Check the intact local members of the damaged November 7 multisport snapshot for original registry evidence. [Source audit](decisions/2026-12-22-nhl-nov7-damaged-archive.md).
- [x] Verify same-capture constituent moneyline coverage and V13 training chronology on ten archived Grand Salami boards. [Input audit](decisions/2026-12-22-nhl-gs-v13-market-inputs.md).
- [x] Replay reconstructed V13 at the four post-training archived Grand Salami spread lines. [Probability comparison](decisions/2026-12-22-nhl-v13-archived-spread-replay.md).
- [x] Bound the effect of post-regulation scoring conventions on the four historical V13 spread boards. [Source replay](decisions/2026-12-22-nhl-gs-post-regulation-scope.md).
- [x] Trace opening and closing publisher cells for all ten original missing-moneyline games. [Source reconciliation](decisions/2026-12-22-nhl-ten-gap-publisher-ml.md).
- [x] Reconcile all twelve pre-2023 puck-line gaps to the archived publisher cells and flag invalid prices. [Source audit](decisions/2026-12-22-nhl-gap-pl-publisher.md).
- [x] Classify the original sources for 1,005 missing Over prices and check six Workbook pointers through raw cells. [Source audit](decisions/2026-12-22-nhl-gap-workbook-ou-cells.md).
- [x] Compare opening and closing publisher snapshots for all 990 archive-labeled missing Over prices. [Reproduction and counts](decisions/2026-12-22-nhl-gap-publisher-open-close.md).
- [x] Consolidate pre-2023 source evidence and verify the original publisher worksheet header layout. [Research package](decisions/nhl-plan-a-research-package-v2.md).
- [x] Identify display-complete historical NHL dates and cross-check the 119 partial-slate targets against archived HTML. [Recovery screen](decisions/2026-12-22-nhl-rendered-slate-screen.md).
- [x] Probe archived event-service responses on all four display-complete dates with ten or more games. [Source receipts](decisions/2026-12-22-nhl-large-rendered-cdx.md).
- [x] Screen event-service windows for the remaining 40 display-complete dates and distinguish failed queries from valid results. [Archive audit](decisions/2026-12-22-nhl-rendered-40-cdx.md).
- [x] Resolve all sixteen failed rendered-date CDX windows using six verified residual intervals. [Coverage reconciliation](decisions/2026-12-22-nhl-rendered-window-retry.md).
- [x] Determine raw quote and structural price-track overlap for all 162 games on display-complete dates. [Cohort cross-check](decisions/2026-12-22-nhl-rendered-structural-overlap.md).
- [x] Verify the manifest and evidence-gate origin of the twelve-row structural challenger registry. [Lineage audit](decisions/2026-12-22-nhl-registry-generator-lineage.md).
- [x] Pin the two original chat proposals to their turn timestamps, stated branch conditions and surfaced attachment. [Source record](decisions/2026-12-22-nhl-original-chat-rule-evidence.md).
- [x] Publish one source disposition per original missing NHL field and reconcile before/after counts. [Field-level ledger and replay](decisions/2026-12-22-nhl-original-field-disposition.md).
- [x] Verify alternate-host March 2023 bookmaker responses and separate NHL navigation from game prices. [Archive receipts](decisions/2026-12-22-nhl-alternate-host-march25.md).
- [x] Verify alternate sports-event host index coverage and NHL navigation payloads across all three target seasons. [Three-season audit](decisions/2026-12-22-nhl-services-event-coverage.md).
- [x] Replay all nineteen pregame-filtered bookmaker requests found by hockey path ID across the target seasons. [Archive audit](decisions/2026-12-22-nhl-league-id-coupon-replay.md).
- [x] Resolve pre-2023 path-ID archive hits against the original gap ledger and document two schedule conflicts. [Source audit](decisions/2026-12-22-nhl-pre2023-path-id-replay.md).
- [x] Inspect repository issue/PR descriptions and comments for recoverable original NHL registry attachments. [GitHub source audit](decisions/2026-12-22-nhl-github-registry-discussions.md).
- [x] Assemble all 30 complete historical NHL slates into a verified two-sided three-market price ledger. [Prices and replay](decisions/2026-12-22-nhl-30-complete-market-slates.md).
- [x] Re-fetch all 26 archive bodies backing the complete historical slate ledger with independent per-request receipts. [Full retrieval audit](decisions/2026-12-22-nhl-complete-slate-retrieval-receipts.md).
- [x] Re-fetch the remaining twelve bookmaker responses and verify all 1,392 sides against freshly retrieved bodies. [All-edition replay](decisions/2026-12-22-nhl-all-edition-fresh-replay.md).
- [x] Verify previous-game completion at capture time for both clubs on all 232 archived NHL game editions. [Timing audit](decisions/2026-12-22-nhl-all-edition-team-history-clock.md).
- [x] Match archived structural forecast history dates to the 464 historical quote-side clocks. [Forecast eligibility findings](decisions/2026-12-22-nhl-structural-history-at-quote.md).
- [x] Audit archived issuance evidence for the 220 NHL quote editions passing the history check. [Forecast timestamp coverage](decisions/2026-12-22-nhl-forecast-issuance.md).
- [x] Compare dated historical forecast delivery candidates with the NHL quote cohort. [Workbook revision and delivery coverage](decisions/2026-12-22-nhl-historical-delivery-overlap.md).
- [x] Verify structural history coverage across complete historical NHL market dates and finish the 17-revision issuance check. [Complete-slate audit](decisions/2026-12-22-nhl-complete-slate-history-coverage.md).
- [x] Match structural outcome targets to exact archived sides and lines across the 25 history-eligible complete dates. [Contract coverage](decisions/2026-12-22-nhl-structural-contract-coverage.md).
- [x] Trace archived price-specific NHL forecasts across 135 different-line contracts. [Two exact price leads and source rows](decisions/2026-12-22-nhl-price-track-contract-recovery.md).
- [x] Inspect original Excel cells, workbook links and dated staging inputs for the two price-specific NHL totals leads. [Source findings](decisions/2026-12-22-nhl-two-original-excel-totals.md).
- [x] Reconcile the overnight NHL coverage counts and workstream decisions into the [Plan A research package](decisions/nhl-plan-a-research-package-v2.md#december-22-overnight-evidence-and-decisions-by-workstream).
- [x] Trace the original NHL model conversation attachment and named ZIP to actual bytes. [Source identity audit](decisions/2026-12-22-nhl-original-thread-attachment.md).
- [x] Quantify Grand Salami totals agreement with direct prices by season and with each slate omitted. [Season sensitivity](decisions/2026-12-22-nhl-gs-season-market-distance.md).
- [x] Compare historical team and postseason coverage by market against full league schedules. [Coverage ledger and replay](decisions/2026-12-22-nhl-team-phase-coverage.md).
- [x] Trace every archived playoff total to its structural and price-specific forecast tracks, including partial slates. [All-edition audit](decisions/2026-12-22-nhl-all-playoff-total-contracts.md).
- [x] Record the remaining original-release and forecast evidence needed for NHL frozen replay in the [research package](decisions/nhl-plan-a-research-package-v2.md#december-22-follow-up-on-the-frozen-replay).
- [x] Check which December 21 ML and PL comparisons survive omitting each physical game. [Paired Brier sensitivity](decisions/2026-12-22-nhl-five-game-influence.md).
- [x] Reconcile the December 22–26 prospective NHL totals schedule and record verified forecast enrollment before the December 26 slate. [Enrollment audit](decisions/2026-12-26-nhl-prospective-enrollment.md).
- [x] Verify the mounted shared-exchange SQLite snapshot and check NHL run, quote and forecast coverage. [Snapshot audit](decisions/2026-12-26-nhl-shared-exchange-coverage.md).
- [x] Reconcile live local NHL score and run tables with the shared snapshot. [Seven historical V11 registrations](decisions/2026-12-26-nhl-local-run-registrations.md).
- [x] Publish the [current NHL Plan A progress view](decisions/nhl-plan-a-current-progress.md) with the December 26 enrollment and release gates.
- [x] Recover native V11 run receipt timestamps and distinguish superseded editions. [Attempt-level chronology](decisions/2026-12-26-nhl-v11-native-receipt-chronology.md).
- [x] Reconcile the December 22 morning delivery and verify the registry inventory referenced by the other NHL research PR. [Evidence](decisions/2026-12-26-nhl-morning-delivery-evidence.md).
- [x] Verify archived V11 forecast bytes and measure changes between delivered-labeled and superseded editions. [Forecast identity audit](decisions/2026-12-26-nhl-v11-output-identities.md).
- [x] Evaluate the verified V11 totals forecasts across five additional December dates with paired game scores and calendar-date sensitivity. [Retrospective results](decisions/2026-12-26-nhl-v11-retrospective-totals.md).
- [x] Measure Day-0/V15 score sensitivity to forecast refreshes on identical December 16–17 contracts. [Paired edition results](decisions/2026-12-26-nhl-v11-same-line-revisions.md).
- [x] Reconcile the two disjoint totals fixtures and assess weighting and temporal sensitivity across nine consecutive dates. [Nine-date replay](decisions/2026-12-26-nhl-nine-date-totals.md).
- [x] Compare Week 8 and Day-0 across 105 matched game-market pairs on December 14–18. [Five-date scorer evaluation](decisions/2026-12-26-nhl-week8-three-market-loss.md).
- [x] Hash-verify and search the expanded local NHL source catalog for the original segment identifiers. [Source coverage](decisions/2026-12-26-nhl-live-catalog-registry-search.md).
- [x] Check push support and calibration on 35 archived native NHL totals. [Whole-line analysis](decisions/2026-12-26-nhl-native-push-calibration.md).
- [x] Enroll all eleven December 26 PuckCast moneyline forecasts before puck drop. [Source receipts and ledger](decisions/2026-12-26-nhl-puckcast-pregame-enrollment.md).
- [x] Reconcile four native and external ML forecasts on 22 games and check December 26 MomentumNHL enrollment. [Three-date comparison](decisions/2026-12-26-nhl-three-date-external-ml.md).
- [x] Resolve the remaining two NHL SQLite source identities against the original archive and finish the bounded registry marker search. [Catalog reconciliation](decisions/2026-12-26-nhl-complete-catalog-marker-scope.md).
- [x] Grade 11 frozen Dec 26 PuckCast ML forecasts and audit native enrollment. [Analysis](decisions/2026-12-28-nhl-dec26-forecast-review.md).
- [x] Resume the prospective NHL watch through the January 17 slate and report the previous night after each run. [December 28 pregame check](decisions/2026-12-28-nhl-prospective-watch.md).
- [x] Reconcile December 28 pregame scoring delivery with the live NHL run catalog. [Run evidence](decisions/2026-12-28-nhl-prospective-watch.md).
- [x] Check December 28 NHL delivery references and refresh the seven pregame dispositions. [Checkpoint](decisions/2026-12-28-nhl-prospective-watch.md).
- [x] Check native source registrations for the December 28 NHL watch. [Coverage and ledger](decisions/2026-12-28-nhl-prospective-watch.md).
- [x] Freeze the complete December 28 PuckCast moneyline slate before play. [Run evidence](decisions/2026-12-28-nhl-prospective-watch.md).
- [x] Pair seven MomentumNHL and PuckCast forecasts before December 28 play. [Analysis](decisions/2026-12-28-nhl-prospective-watch.md).
- [x] Verify all seven NHL enrollment cutoffs ahead of the December 28 afternoon start. [Latest check](decisions/2026-12-28-nhl-prospective-watch.md).
- [x] Check original NHL forecast delivery immediately ahead of the Vegas–Minnesota scheduled start. [Pregame evidence](decisions/2026-12-28-nhl-prospective-watch.md).
- [x] Record the Vegas–Minnesota native totals cutoff and six remaining December 28 enrollment windows. [Cutoff analysis](decisions/2026-12-28-nhl-prospective-watch.md).
- [x] Confirm six evening NHL enrollment windows and preserve the afternoon cutoff. [Coverage ledger](decisions/2026-12-28-nhl-prospective-watch.md).
- [x] Recheck the six open NHL totals windows at the December 28 afternoon checkpoint. [Run analysis](decisions/2026-12-28-nhl-prospective-watch.md).
- [x] Refresh NHL evening pregame source coverage at the 20:53 UTC checkpoint. [Run record](decisions/2026-12-28-nhl-prospective-watch.md).
- [x] Check recently modified NHL native export and receipt filenames independent of date naming. [Run evidence](decisions/2026-12-28-nhl-prospective-watch.md).
- [x] Verify December 28 evening NHL enrollment status at the 21:53 UTC check. [Evidence](decisions/2026-12-28-nhl-prospective-watch.md).
- [x] Check the six remaining NHL forecast windows at 22:23 UTC. [December 28 evidence](decisions/2026-12-28-nhl-prospective-watch.md).
- [x] Verify the six NHL evening forecast windows at the 22:53 UTC checkpoint. [Run evidence](decisions/2026-12-28-nhl-prospective-watch.md).
- [x] Verify the five 6 p.m. NHL starts and late game at the 23:23 UTC checkpoint. [Run evidence](decisions/2026-12-28-nhl-prospective-watch.md).
- [x] Record the final scheduled pregame check before five December 28 evening starts. [Run evidence](decisions/2026-12-28-nhl-prospective-watch.md).
- [x] Record the five confirmed evening NHL cutoffs and the remaining Los Angeles–Vancouver enrollment window. [Run evidence](decisions/2026-12-28-nhl-prospective-watch.md).
- [x] Recheck the late NHL enrollment window at 00:53 UTC and preserve the six earlier cutoffs. [Run evidence](decisions/2026-12-28-nhl-prospective-watch.md).
- [x] Recheck Los Angeles–Vancouver before its December 28 evening start. [01:23 UTC run evidence](decisions/2026-12-28-nhl-prospective-watch.md).
- [x] Recheck the late NHL forecast delivery ahead of the final scheduled pregame check. [December 28 run evidence](decisions/2026-12-28-nhl-prospective-watch.md).
- [x] Record the final scheduled pregame check for Los Angeles–Vancouver. [December 28 run evidence](decisions/2026-12-28-nhl-prospective-watch.md).
- [x] Close December 28 prospective NHL enrollment and verify the opening December 29 slate. [Run evidence](decisions/2026-12-28-nhl-prospective-watch.md).
- [x] Freeze the 11 December 29 pregame PuckCast moneyline forecasts and refresh the native enrollment watch. [Run evidence](decisions/2026-12-29-nhl-prospective-watch.md).
- [x] Check December 29 MomentumNHL availability and refresh native enrollment for all eleven games. [Run evidence](decisions/2026-12-29-nhl-prospective-watch.md).
- [x] Reconcile 1,008 historical NHL side observations to full receipt identities across editions. [Audit](decisions/2026-12-29-nhl-historical-quote-identity.md).
- [x] Verify same-edition ML/PL/OU capture timing for 50 games on 17 incomplete NHL dates. [Timing audit](decisions/2026-12-29-nhl-partial-date-quote-timing.md).
- [x] Match structural forecast contracts to 50 partial-date NHL games and verify both team history clocks. [Audit](decisions/2026-12-29-nhl-partial-date-forecast-contracts.md).
- [x] Audit all 56 partial-date structural line mismatches for price-specific NHL forecasts and original timing evidence. [Results](decisions/2026-12-29-nhl-partial-date-price-tracks.md).
- [x] Complete structural contract and history-clock coverage for all 218 recovered NHL games. [Reconciliation](decisions/2026-12-29-nhl-five-excluded-date-contracts.md).
- [x] Reconcile all 28 price-specific forecasts to selected historical NHL quotes and isolate four time-evidence leads. [Audit](decisions/2026-12-29-nhl-all-price-track-reconciliation.md).
- [x] Verify original Excel cells and search for dated delivery evidence for the four historical NHL totals leads. [Audit](decisions/2026-12-29-nhl-four-workbook-delivery-leads.md).
- [x] Recompute prior-season goal rates and verify strength input selection for four historical NHL totals candidates. [Audit](decisions/2026-12-29-nhl-four-total-initialization.md).
- [x] Reconstruct the full league's 2024–25 early-season SRS inputs from prior-season results. [Independent replay](decisions/2026-12-29-nhl-early-season-srs-replay.md).
- [x] Trace the October 6 challenger registry delivery and distinguish it from the October 7 composite proposal. [Chronology](decisions/2026-12-29-nhl-october-registry-delivery.md).
- [x] Consolidate and raw-verify the selected six-side bookmaker boards for all 218 recovered NHL games. [Ledger](decisions/2026-12-29-nhl-selected-game-boards.md).
- [x] Reconcile both discrepant secondary publisher finals with official club scores and ending periods. [Audit](decisions/2026-12-29-nhl-pre2023-final-discrepancies.md).
- [x] Consolidate the current NHL evidence and replay gates in [research package v3](decisions/nhl-plan-a-research-package-v3.md) with pinned ledger identities.

NHL historical market calibration, December 28 overnight: [two-sided market margin and integer-total audit](decisions/nhl-plan-a-current-progress.md).

NHL training provenance: [Gambling project sources and historical cohort overlap](decisions/2026-12-29-nhl-original-training-sources.md).

## Grand Salami recovery

The [November 14 pregame reconstructed margin forecast](decisions/2026-12-22-nhl-nov14-margin-replay.md) now has an original-training-data replay across three winner outcomes and five spread displays. All agree at printed precision. The quoted original spread-contract gate remains open.

## League strength timing

[Reproduce historical ratings and test input availability at each quote](decisions/2026-12-29-nhl-league-srs-clock.md).

[Replay all 4,198 historical structural totals and distinguish market-specific timing from common challenger coverage](decisions/2026-12-29-nhl-structural-totals-replay.md).

[Verify price-specific totals, push handling and two-sided training provenance across the original and V3 archives](decisions/2026-12-29-nhl-price-totals-replay.md).

[Replay ML/PL forecasts and reconcile six-book selections and training populations](decisions/2026-12-29-nhl-ml-pl-editions-replay.md).

[Trace all selected workbook markets to original cells and document moneyline-derived puck lines](decisions/2026-12-29-nhl-workbook-market-origins.md).

[Check the October 14, 15 and 23 market evidence and test inferred handicaps on 218 verified boards](decisions/2026-12-29-nhl-october-market-checks.md).

[Reproduce the October 7 V3 moneyline hierarchy and verify all seven market comparisons on the forward season](decisions/2026-12-29-nhl-v3-ml-validation.md).

[Recover the exact V3 schedule and replay BaseStructural, OffsetLinear and both market calibrators](decisions/2026-12-29-nhl-v3-offset-replay.md).

[Verify all eight V3 moneyline paths and screen all 232 historical ML price captures against V3](decisions/2026-12-29-nhl-v3-full-replay.md).

[Rebuild pregame form and strength across 6,551 games and verify the October 6 shadow label](decisions/2026-12-29-nhl-v3-history-inputs.md).

[Measure the sensitivity of four V3 models to the training calendar, schedule groups and a flagged source row](decisions/2026-12-29-nhl-v3-training-sensitivity.md).

[Compare V3 moneyline calibration by season phase and check how books, weeks and playoff series affect the conclusions](decisions/2026-12-29-nhl-v3-phase-calibration.md).

[Test two transitions from prior to current ratings and audit league input timing for early Bovada boards](decisions/2026-12-29-nhl-v3-strength-transition.md).

[Verify alternative Bovada snapshots, price versions and exact original totals matches without changing frozen selection](decisions/2026-12-29-nhl-alternate-bovada-editions.md).

[Rebuild 12 historical totals without test-season scores and audit eight additional games for dated delivery](decisions/2026-12-29-nhl-totals-receipt-replay.md).

[Reconcile Day-0 controls with the three masters](decisions/2026-12-29-nhl-day0-price-lineage.md) and [predeclare the historical season-forward comparison](decisions/2026-12-29-nhl-day0-forward-protocol.md).

[Evaluate archived Day-0 season-forward forecasts](decisions/2026-12-29-nhl-day0-forward-results.md) and [predeclare the comparison of shorter and expanded histories](decisions/2026-12-29-nhl-day0-training-window-protocol.md).

[Compare two archived Day-0 training histories](decisions/2026-12-29-nhl-day0-training-window-results.md) and [predeclare a Day-0 versus V3 regular-season ML comparison](decisions/2026-12-29-nhl-common-ml-protocol.md).

[Match V3 and Day-0 on the same regular-season moneylines](decisions/2026-12-29-nhl-common-ml-results.md) and [predeclare a separate 2024-25 historical replication](decisions/2026-12-29-nhl-ml-replication-protocol.md).

[Check the 2024-25 historical ML phase reversal](decisions/2026-12-29-nhl-ml-replication-results.md) and [define the two-season source selection audit](decisions/2026-12-29-nhl-ml-source-mix-protocol.md).

[Verify 2,622 ML source selections and standardize book shares](decisions/2026-12-29-nhl-ml-source-mix-results.md) and [predeclare V13 Grand Salami margin validation](decisions/2026-12-29-nhl-gs-margin-protocol.md).

[Evaluate reconstructed V13 Grand Salami margin distributions over 178 dates](decisions/2026-12-29-nhl-gs-margin-results.md) and [predeclare the residual dependence audit](decisions/2026-12-29-nhl-gs-dependence-protocol.md).

[Check V13 home margin bias and shared errors](decisions/2026-12-29-nhl-gs-dependence-results.md), [verify 678 official dates against captured ML, PL and totals](decisions/2026-12-29-nhl-club-clock.md) and [specify the 13-date input comparison](decisions/2026-12-29-nhl-gs-bovada-protocol.md).

[Compare V13 inputs on the 13 verified Bovada dates](decisions/2026-12-29-nhl-gs-bovada-results.md) and [trace October 27 Day-0, V15 and sizing evidence](decisions/2026-12-29-nhl-oct27-authority.md).

[Trace October 27 Day-0 and V15 forecast communication and the October 29 posterior experiment](decisions/2026-12-29-nhl-oct27-delivery.md). [Freeze 11 MomentumNHL forecasts with version and full precision](decisions/2026-12-29-nhl-prospective-watch.md).

[Compare five MomentumNHL pregame editions to PuckCast and identify the December 28 market inputs](decisions/2026-12-29-nhl-momentum-editions.md). Keep the five later December 21 revisions out of grading.

[Correct PuckCast forecast horizons, freeze the second December 29 edition and separate the embedded and visible goal samples](decisions/2026-12-29-nhl-puckcast-editions.md).

[Reproduce the October 27-28 Day-0 and challenger comparisons and isolate the 14 games used to fit the experimental posterior](decisions/2026-12-29-nhl-october-kelly-cohort.md).

[Reproduce the October 28 seasonal forecasts and V15 baseline against 198 verified prior games](decisions/2026-12-29-nhl-oct28-seasonal.md).

[Reproduce V15 Count V6 training, isolate the inspected seasonal sample](decisions/2026-12-29-nhl-v15-count-training.md) and [freeze the season-forward structural comparison](decisions/2026-12-29-nhl-count-forward-protocol.md).

[Compare two structural totals training windows at verified Bovada lines](decisions/2026-12-29-nhl-count-forward-results.md) and [fix the full-schedule count calibration checks](decisions/2026-12-29-nhl-count-distribution-protocol.md).

[Verify 4,198 historical count forecasts per model](decisions/2026-12-29-nhl-count-distribution-results.md) and [fix the tie adjustment comparison](decisions/2026-12-29-nhl-count-tie-protocol.md).

[Check the final total distribution after regulation ties](decisions/2026-12-29-nhl-count-tie-results.md) and [fix the comparison at verified Bovada thresholds](decisions/2026-12-29-nhl-count-tie-market-protocol.md).

[Reconcile all 654 selected market pairs to their receipts and replay gates](decisions/2026-12-29-nhl-selected-market-provenance.md) and [compare both tie variants at archived totals](decisions/2026-12-29-nhl-count-tie-market-results.md).

[Verify paired market coverage at individual archive captures](decisions/2026-12-29-nhl-edition-market-provenance.md) and [fix three seasonal recalibration comparisons](decisions/2026-12-29-nhl-count-recency-protocol.md).

[Evaluate three recalibration methods and audit their archive cutoffs](decisions/2026-12-29-nhl-count-recency-results.md) and [fix the market comparison](decisions/2026-12-29-nhl-count-recency-market-protocol.md).

[Compare seasonal forecasts with archived Bovada totals and verify nine Grand Salami captures](decisions/2026-12-29-nhl-count-recency-market-results.md). [Predeclare complete slate distribution tests](decisions/2026-12-29-nhl-gs-count-protocol.md).

[Compare full Grand Salami distributions and audit 456 date cutoffs](decisions/2026-12-29-nhl-gs-count-results.md). [Fix the slate error decomposition](decisions/2026-12-29-nhl-gs-count-dependence-protocol.md).

[Separate game-level and cross-game slate errors](decisions/2026-12-29-nhl-gs-count-dependence-results.md). [Audit 24-hour timing and formula-derived handicaps](decisions/2026-12-29-nhl-edition-24h-workbook.md). [Fix the empirical comparison](decisions/2026-12-29-nhl-gs-empirical-mean-protocol.md).

[Trace ambiguous markets and check the full forecast chronology](decisions/2026-12-29-nhl-workbook-formula-chronology.md). [Test mean-matched empirical goal distributions](decisions/2026-12-29-nhl-gs-empirical-mean-results.md). [Predeclare post-selection structural calibration](decisions/2026-12-29-nhl-structural-calibration-protocol.md).

[Compare the historical structural model with 326 original Bovada markets and check registered releases](decisions/2026-12-29-nhl-structural-calibration-results.md). [Predeclare the comparison with both archived baselines](decisions/2026-12-29-nhl-structural-anchor-protocol.md).

[Reproduce five NHL training folds and compare the structural adjustment against both original baselines](decisions/2026-12-29-nhl-structural-anchor-results.md). [Check totals and finals across all 2,353 pre-2023 games](decisions/2026-12-29-nhl-publisher-orientation.md). [Fix the seasonal calibration comparison](decisions/2026-12-29-nhl-anchor-season-protocol.md).

[Compare prior-only and seven-day-lagged NHL recalibration](decisions/2026-12-29-nhl-anchor-season-results.md). [Audit shared archive responses and the input clocks](decisions/2026-12-29-nhl-edition-blocks.md). [Fix the historical market comparison](decisions/2026-12-29-nhl-anchor-market-protocol.md).

[Compare three historical forecasts with the original Bovada markets](decisions/2026-12-29-nhl-anchor-market-results.md). [Verify the six-track historical champion registry](decisions/2026-12-29-nhl-champion-registry-lineage.md). [Fix the capture sensitivity study](decisions/2026-12-29-nhl-capture-sensitivity-protocol.md).

[Verify 326 contracts against the Gambling master and compare 45 earlier Bovada prices](decisions/2026-12-29-nhl-capture-sensitivity-results.md).

[Check Day-0 exposure across 218 games and reconstruct three more seasonal feature summaries](decisions/2026-12-29-nhl-day0-overlap.md).

[Verify November 12 NHL delivery and test source identity across 264 historical moneyline observations](decisions/2026-12-29-nhl-book-identity.md).

[Verify November 6-11 NHL history across SQLite, archived captures and Gambling messages](decisions/2026-12-29-nhl-november-linkage.md).

[Reproduce November Day-0 scores and test integer totals against archived Bovada quotes](decisions/2026-12-29-nhl-integer-totals-results.md).

[Verify November 6 V15 replay discrepancies, 372 staging results and the November 22 contract sources](decisions/2026-12-29-nhl-nov22-parity.md).

[Verify the November 19 derived boards, original November 6 parity inputs and retrospective V15 replay](decisions/2026-12-29-nhl-nov19-recovery.md).

[Verify November archived moneylines and Week 8 feature dates](decisions/2026-12-29-nhl-november-benchmark.md) under the [three-date audit protocol](decisions/2026-12-29-nhl-november-benchmark-protocol.md).

[Recover V15 exports from verified November receipts](decisions/2026-12-29-nhl-direct-v15.md) under the [direct totals protocol](decisions/2026-12-29-nhl-direct-v15-protocol.md) and [fix the matched Day-0 comparison](decisions/2026-12-29-nhl-direct-day0-protocol.md).

[Compare Day-0 with V15 on 20 verified historical boards](decisions/2026-12-29-nhl-direct-day0.md), verify the cumulative November evidence manifest and [define earlier November checks](decisions/2026-12-29-nhl-earlier-november-protocol.md).

[Verify 138 archived Day-0 probabilities on 23 games](decisions/2026-12-29-nhl-earlier-november.md) and compare reconstructed V15 against the same totals. Two dates split. No promotion.

[Reconcile 1,635 totals controls against the original workbook and V2 validation roles](decisions/2026-12-29-nhl-day0-totals-attribution.md). Trace push and conditional adjustments separately. No new issued forecasts.

[Verify the prior-season champion, push field and four original V2 challenger rules](decisions/2026-12-29-nhl-original-v2-totals.md). Three matching prices share one historical response. No verified forecast time or promotion.

[Recover adaptive totals weights from the V1 specification](decisions/2026-12-29-nhl-adaptive-v2.md), verify all V2 historical probabilities and [define the earlier-season comparison](decisions/2026-12-29-nhl-adaptive-earlier-protocol.md).

[Compare four seasons of adaptive totals against the prior and historical market](decisions/2026-12-29-nhl-adaptive-earlier.md) and audit all 218 selected boards. Preserve timing exclusions and existing authority.

[Preserve the first 11 December 29 native totals pairs before puck drop](decisions/2026-12-29-nhl-native-freeze.md). Outcomes remain sealed.

[Verified the December 29 pregame file on GitHub and traced 149 conflicting games to the original workbook](decisions/2026-12-29-nhl-week-source.md). Preserve the original phase definitions.

[Mapped historical week choices to five annual fits](decisions/2026-12-29-nhl-week-inputs.md) and [fixed a separate elapsed-week comparison](decisions/2026-12-29-nhl-elapsed-phase-protocol.md).

[Compared the recorded and elapsed weeks with season-forward refits](decisions/2026-12-29-nhl-elapsed-phase-results.md). Retain the original phase definitions.

[Cross-checked 339 missing Over prices](decisions/2026-12-29-nhl-elapsed-phase-results.md#separate-gap-check-after-the-historical-comparison) with both publisher ledgers and the timed archive. No authorized repairs.

[Reconciled every original pre-2023 NHL gap through V3 and V13](decisions/2026-12-29-nhl-gap-editions.md). Distinguish 57 later additions from original prices. Exclude the mismatched Under contract and preserve the separate Seattle board.

[Verified V13 registry identity and checked V15 sensitivity to market weights](decisions/2026-12-29-nhl-count-input-results.md) under the [separate research design](decisions/2026-12-29-nhl-count-input-protocol.md). No original price, model or tier changed.

[Reconciled V13 validation counts and all 296 observed selections](decisions/2026-12-29-nhl-v13-selections.md). Only four belong to later seasons. Preserved conflicting source rows and separate capture clocks. No replay or change to authority.

[Verified V13 historical rolling inputs and checked prior-season sensitivity](decisions/2026-12-29-nhl-v13-window-results.md). None of ten value matches had two nonempty and timely team histories. Four later selections still lack authenticated price receipts.

[Checked V2 and V15 opener behavior and tested excluding openers from training](decisions/2026-12-29-nhl-opener-results.md) under the [fixed design](decisions/2026-12-29-nhl-opener-protocol.md). The 46 earlier quotes did not resolve any team-history gap. No model change.

[Tested prior-season carryover in 288 early games and reconciled archived net scoring and price records](decisions/2026-12-29-nhl-short-history-results.md). No promotion or v0.1 substitution. [Fixed comparison](decisions/2026-12-29-nhl-short-history-protocol.md).

[Recovered the original expected-total gap and verified 2,958 historical inputs](decisions/2026-12-29-nhl-october-expected.md). [Calibrated regulation ties across 2,798 games](decisions/2026-12-29-nhl-tie-offset-results.md) under the [fixed design](decisions/2026-12-29-nhl-tie-offset-protocol.md). No promotion or v0.1 replay.

[Verified early rest and rolling history on 3,936 team records](decisions/2026-12-29-nhl-october-rest.md). [Tested prior-season regulation scoring frequencies](decisions/2026-12-29-nhl-regulation-shape-results.md) using the [fixed design](decisions/2026-12-29-nhl-regulation-shape-protocol.md). No reliable improvement. Keep v0.1 blocked and Day-0 unchanged.

[Verified 20 earlier games and separate receipts for 120 Bovada sides](decisions/2026-12-29-nhl-early-boards.md). [Tested prior-season mean calibration](decisions/2026-12-29-nhl-mean-ratio-results.md) using the [fixed design](decisions/2026-12-29-nhl-mean-ratio-protocol.md). No promotion or v0.1 replay.

[Checked league-wide inputs for 20 earlier archived games](decisions/2026-12-29-nhl-earlier-league.md). [Separated sample and line changes in the 2,798-game scoring comparison](decisions/2026-12-29-nhl-mean-attribution-results.md) under a [fixed attribution design](decisions/2026-12-29-nhl-mean-attribution-protocol.md). No v0.1 replay or promotion.

[Rechecked the earlier October workbook fields](decisions/2026-12-29-nhl-october-drive-fields.md). [Verified 390 market pairs on 23 complete dates](decisions/2026-12-29-nhl-complete-lines-results.md) under a [fixed calendar and calibration protocol](decisions/2026-12-29-nhl-complete-lines-protocol.md). No reliable totals improvement. Keep v0.1 blocked.

[Compared earlier complete boards](decisions/2026-12-29-nhl-whole-board-protocol.md) and [36 historical timing scenarios](decisions/2026-12-29-nhl-capture-range-protocol.md). [The reference model changes places with the market](decisions/2026-12-29-nhl-whole-board-results.md). No probability changes. Fixed the [V13 four-handicap study](decisions/2026-12-29-nhl-gs-handicap-protocol.md). Keep v0.1 blocked.

[Verified 2,353 historical results, derived seven missing market pairs and screened 452 source files](decisions/2026-12-29-nhl-early-normalization.md). [Measured Grand Salami spread calibration and seasonal stability](decisions/2026-12-29-nhl-gs-handicap-results.md) under the [one-year design](decisions/2026-12-29-nhl-gs-one-year-protocol.md). Next [earlier-season replication](decisions/2026-12-29-nhl-gs-earlier-protocol.md). Keep v0.1 blocked.

[Checked three older Drive revisions, 2,178 early market mappings and 366 dates of Grand Salami predictions](decisions/2026-12-29-nhl-gs-earlier-results.md). Next [isolate the training window](decisions/2026-12-29-nhl-gs-window-protocol.md). No release changes. Registry replay and discovery remain blocked.

[One-year versus two-year training across 536 historical dates](decisions/2026-12-29-nhl-gs-window-results.md) produced no adjusted advantage. [Checked 630 individual scores and 24 aggregate rows](decisions/2026-12-29-nhl-v11-selection.md). Next [verify contract and game identity on four earlier GS boards](decisions/2026-12-29-nhl-v11-gs-contract-protocol.md). No authority change. Keep v0.1 blocked.

[Reproduced four V11 aggregate boards and verified 27 more historical source files](decisions/2026-12-29-nhl-v11-boards.md). Keep the partial December 18 slate separate. Next [check V15 feature and edition history](decisions/2026-12-29-nhl-v11-feature-protocol.md). Keep v0.1 and dependent discovery blocked.

[Verified V15 features, 558 earlier results and three more workbook revisions](decisions/2026-12-29-nhl-v11-features.md). Next [match the original 12 source imports and market receipts](decisions/2026-12-29-nhl-v11-history-protocol.md). No change to frozen authority or the blocked v0.1 replay.

[Matched all 12 result imports and 210 historical market sides](decisions/2026-12-29-nhl-v11-history.md). No new verified bookmaker quotes. Next [check the three-season schedule for coverage differences](decisions/2026-12-29-nhl-slate-composition-protocol.md). Keep v0.1 blocked.

[Reconciled 4,198 games and recovered eight earlier Bovada observations](decisions/2026-12-29-nhl-slate-composition.md). All 218 selections preserved. Next [audit forecast timing and workbook matches](decisions/2026-12-29-nhl-early-quote-protocol.md). No release change.

[Verified historical quote timing and reopened pre-2023 evidence](decisions/2026-12-29-nhl-early-quotes.md). Two exact totals games inside 24 hours, neither with verified issuance. Next [reconcile exclusions by market](decisions/2026-12-29-nhl-market-coverage-protocol.md). No promotion or v0.1 replay.

[Reconciled all 12,594 market combinations](decisions/2026-12-29-nhl-market-coverage.md). Zero paired forecasts with verified issue times. Next [test Day-0 coverage bias](decisions/2026-12-29-nhl-day0-coverage-protocol.md). Keep v0.1 and dependent discovery blocked.

[Historical Day-0 coverage comparison](decisions/2026-12-29-nhl-day0-coverage-results.md) found opposite directions in the two evaluation seasons. Keep current authority unchanged. Next [test the existing pair normalization on archived forecasts](decisions/2026-12-29-nhl-day0-pair-protocol.md).

[Day-0 normalization](decisions/2026-12-29-nhl-day0-pair-results.md) preserved all team rankings with no statistically reliable improvement. Next [compare two chronological seasonal calibration rules](decisions/2026-12-29-nhl-day0-seasonal-protocol.md). No production change.

[Seasonal Day-0 calibration](decisions/2026-12-29-nhl-day0-seasonal-results.md) found no reliable improvement in five tests. Next [match the calibration history for the market](decisions/2026-12-29-nhl-day0-market-control-protocol.md). No app or probability change.

[Weekly market calibration matched Day-0 within .000030 log loss](decisions/2026-12-29-nhl-day0-market-control-results.md). No reliable advantage. Reconciled the five-year URL inventory. Next [unify the Week 8 scoring definitions](decisions/2026-12-29-nhl-week8-editions-protocol.md) for retrospective comparison only.

[Week 8 comparison](decisions/2026-12-29-nhl-week8-editions-results.md) reconciled 63 games across two weeks. No promotion. Next [compare three matched totals forecasts](decisions/2026-12-29-nhl-december-three-model-protocol.md).

[Compared Day-0, Week 8 and V15 on 65 matched totals](decisions/2026-12-29-nhl-december-three-model-results.md). No promotion. Checked seven Git histories and the registered source packages. Next [verify single-response historical slate availability](decisions/2026-12-29-nhl-slate-receipt-protocol.md).

[Verified single-response NHL slates](decisions/2026-12-29-nhl-slate-receipt-results.md). Thirty complete dates, 17 within 24 hours of every reported start with historical inputs available. Next [evaluate complete-slate totals sensitivity](decisions/2026-12-29-nhl-complete-clock-totals-protocol.md).

[Compared four count forecasts on 117 games from 16 complete slates](decisions/2026-12-29-nhl-complete-clock-totals-results.md). No reliable improvement over market. Next [reconcile the October 29 model and quote evidence](decisions/2026-12-29-nhl-oct29-forecast-protocol.md).

[Reconciled October 29 displays against two price editions and verified 202 prior games](decisions/2026-12-29-nhl-oct29-forecast-results.md). No new eligible rows. Next [audit subsequent feature revisions](decisions/2026-12-29-nhl-feature-vintage-protocol.md).

[Recovered four history files and October 27 V15 inputs and checked 716 team records](decisions/2026-12-29-nhl-feature-vintage-results.md). Next [test how the stale Kings input affects the original comparisons](decisions/2026-12-29-nhl-oct27-influence-protocol.md).

[Checked 168 October omission comparisons](decisions/2026-12-29-nhl-oct27-influence-results.md) and [verified 156 groups directly in the stored binary](decisions/2026-12-29-nhl-champion-binary.md). Next [check training-year cutoffs](decisions/2026-12-29-nhl-base-training-protocol.md).

[Verified five annual base fits and the November 19 Week 8 training cutoff](decisions/2026-12-29-nhl-base-training-results.md). Next [isolate the influence of playoff training games](decisions/2026-12-29-nhl-postseason-training-protocol.md).

[Compared regular-only and original structural fits across 2,624 regular games](decisions/2026-12-29-nhl-postseason-training-results.md). Next [compare with verified Bovada contracts](decisions/2026-12-29-nhl-postseason-market-protocol.md).

[Reverified 1,308 Bovada sides and compared both training samples at 298 matched markets](decisions/2026-12-29-nhl-postseason-market-results.md). Next [reconcile entries outside the historical URL filter](decisions/2026-12-29-nhl-archive-residual-protocol.md).

[Reconciled five years of event indexes and recovered 636 NHL schedule IDs](decisions/2026-12-29-nhl-archive-residual-results.md). Next [check the 522 unlinked IDs against independent retained sources](decisions/2026-12-29-nhl-schedule-id-protocol.md).

[Matched all 114 control IDs and identified 15 additional live games](decisions/2026-12-29-nhl-schedule-id-results.md). No new pregame prices. Next [check remaining archived live feeds for fixture identity only](decisions/2026-12-29-nhl-live-identity-protocol.md).

[Verified eight more live fixture IDs and reconciled the original puck-line sample](decisions/2026-12-29-nhl-live-identity-results.md). Next [check how many original puck-line selections could have used retained quotes](decisions/2026-12-29-nhl-pl-cohort-protocol.md).

[Bounded V2/V3 puck-line coverage and checked all 272 pregame observations](decisions/2026-12-29-nhl-pl-selection-results.md). Next [trace V1 training evidence and exact home handicap coverage](decisions/2026-12-29-nhl-pl-v1-protocol.md).

[Reconciled PL V1 training and the full 1,398-game file](decisions/2026-12-29-nhl-pl-v1-results.md). Next [compare the fixed PL challenger forecasts against Anchor and co-observed markets](decisions/2026-12-29-nhl-pl-v1-validation-protocol.md).

[Compared the PL V1 challengers on 2,798 games and 95 verified market pairs](decisions/2026-12-29-nhl-pl-v1-validation-results.md). No reliable advantage. Next [isolate sample composition from price movement](decisions/2026-12-29-nhl-pl-v1-timing-protocol.md).

[Eight games explain the PL comparison reversal](decisions/2026-12-29-nhl-pl-v1-timing-results.md). [Traced the 1,086 original blanks to market-specific training support](decisions/2026-12-29-nhl-gap-training-support.md). Next [audit the 2022–23 schema selection inputs](decisions/2026-12-29-nhl-schema-market-protocol.md).

[Verified the 2022–23 price sample, 22 workbook versions and two complete pregame workbooks](decisions/2026-12-29-nhl-schema-market-results.md). Next [trace the original forecast fields for 19 games](decisions/2026-12-29-nhl-workbook-forecast-protocol.md).

[Reproduced 19 archived estimates and traced two lookup differences](decisions/2026-12-29-nhl-workbook-forecast-results.md). Next [audit the 301 workbook games and downstream dependencies](decisions/2026-12-29-nhl-workbook-lookup-protocol.md).

[Reconciled 301 original games with 602 Day-0 market controls](decisions/2026-12-29-nhl-workbook-lookup-results.md). Next [check eight conflicting workbook price pairs](decisions/2026-12-29-nhl-workbook-conflict-protocol.md).

[Verified the 301 original ML choices and eight unresolved disputes](decisions/2026-12-29-nhl-workbook-conflict-results.md). Next [check duplicate prices across seasons and markets](decisions/2026-12-29-nhl-workbook-duplicate-protocol.md).

[Reproduced all 19,653 October 6 market choices and documented eight cross-game matches](decisions/2026-12-29-nhl-workbook-duplicate-results.md). Next [test sensitivity of original price group counts](decisions/2026-12-29-nhl-price-support-protocol.md).

[Verified 94 price groups under source and calendar exclusions](decisions/2026-12-29-nhl-price-support-results.md). Next [check independent source support](decisions/2026-12-29-nhl-price-origin-protocol.md).

[Reconciled 714 contracts to the original price sources](decisions/2026-12-29-nhl-price-origin-results.md). Next [test market comparisons under three margin adjustments](decisions/2026-12-29-nhl-anchor-margin-protocol.md).

[Compared three margin methods on 326 original contracts and verified nine starts](decisions/2026-12-29-nhl-anchor-margin-results.md). Next [check single-club influence](decisions/2026-12-29-nhl-anchor-club-protocol.md).

[Checked 1,656 single-club exclusions and two upcoming slates](decisions/2026-12-29-nhl-anchor-club-results.md). Next [test selection of archived games](decisions/2026-12-29-nhl-anchor-coverage-protocol.md).

[Verified 11 pregame starts and compared 326 market matches to full seasons](decisions/2026-12-29-nhl-anchor-coverage-results.md). Next [attribute same-day gaps to eligibility reasons](decisions/2026-12-29-nhl-anchor-eligibility-protocol.md).

[Classified all 264 same-date exclusions](decisions/2026-12-29-nhl-anchor-eligibility-results.md). Next [decompose full-season probability errors](decisions/2026-12-29-nhl-anchor-brier-protocol.md).

[Reproduced all 18 Brier scores and 675 week exclusions](decisions/2026-12-29-nhl-anchor-brier-results.md). Next [separate within-date and between-date performance](decisions/2026-12-29-nhl-anchor-dates-protocol.md).

[Verified date-level contributions to all 18 Brier scores](decisions/2026-12-29-nhl-anchor-dates-results.md). Next [check same-day ranking against identical outcomes](decisions/2026-12-29-nhl-anchor-ranking-protocol.md).

[Verified same-day ranking on full schedules and matching Bovada contracts](decisions/2026-12-29-nhl-anchor-ranking-results.md). Next [compare fixed count variants](decisions/2026-12-29-nhl-count-ranking-protocol.md).

[Compared four goal-count variants with the historical Over 6.5 forecast](decisions/2026-12-29-nhl-count-ranking-results.md). Next [test the preceding season’s Over 6.5 rate](decisions/2026-12-29-nhl-count-frequency-protocol.md).

[Checked four NHL Over 6.5 models against the prior season’s rate](decisions/2026-12-30-nhl-count-frequency-results.md). No reliable improvement. Next [separate regular-season and playoff contributions](decisions/2026-12-30-nhl-count-phase-protocol.md).

[Preserved five more NHL forecast pairs](decisions/2026-12-29-nhl-prospective-watch.md) and [separated playoff effects on Over 6.5](decisions/2026-12-30-nhl-count-phase-results.md). Next [check archived Bovada coverage against full schedules](decisions/2026-12-30-nhl-count-market-protocol.md).

[Checked archived NHL Over 6.5 coverage against 2,798 games](decisions/2026-12-30-nhl-count-market-results.md). Reverified five pregame pairs. Next [compare December 30 external editions](decisions/2026-12-30-nhl-external-editions-protocol.md).

[Verified December 30 Day-0 and Week 8 against two pregame PuckCast editions](decisions/2026-12-30-nhl-external-editions-results.md). Next [compare external goal projections and recheck MomentumNHL](decisions/2026-12-30-nhl-external-goals-protocol.md).

[Verified the first December 30 MomentumNHL edition and checked five totals](decisions/2026-12-30-nhl-external-goals-results.md). Next [measure the effect of missing score displays on six slates](decisions/2026-12-30-nhl-goal-display-protocol.md).

[Measured the effect of missing PuckCast scores on six dates](decisions/2026-12-30-nhl-goal-display-results.md). Next [audit full slates for Grand Salami aggregate comparisons](decisions/2026-12-30-nhl-goal-slate-protocol.md).

[Verified six complete pregame external slates and their aggregate goal and margin differences](decisions/2026-12-30-nhl-goal-slate-results.md). Next [audit the original V15 expected-goals inputs](decisions/2026-12-30-nhl-goal-v15-protocol.md).

[Verified two full slates of issued V15 goals and compared the same 16 games across three forecasts](decisions/2026-12-30-nhl-goal-v15-results.md). Next [compare ordering within total lines](decisions/2026-12-30-nhl-goal-order-protocol.md).

[Compared three forecasts across 65 game pairs and repeated the analysis omitting each game](decisions/2026-12-30-nhl-goal-order-results.md). Next [measure daily and game-level historical errors against the market](decisions/2026-12-30-nhl-count-market-dates-protocol.md).

[Separated daily and within-date Brier errors for 68 historical Over 6.5 contracts](decisions/2026-12-30-nhl-count-market-dates-results.md). Next [identify the contributions of forecast dispersion and alignment](decisions/2026-12-30-nhl-count-market-variance-protocol.md).

[Attributed the historical within-date error gap to forecast variation and alignment with outcomes](decisions/2026-12-30-nhl-count-market-variance-results.md). Next [compare with other games and dates](decisions/2026-12-30-nhl-count-market-coverage-protocol.md).

[Compared within-date performance on 68 verified games, 134 other games on shared dates and 2,596 on other dates](decisions/2026-12-30-nhl-count-market-coverage-results.md). Next [calculate simultaneous intervals across 24 comparisons](decisions/2026-12-30-nhl-count-coverage-intervals-protocol.md).

[Computed weekly clustered intervals for 24 comparisons with multiplicity control](decisions/2026-12-30-nhl-count-coverage-intervals-results.md). Next [trace Adjusted Kelly inputs and approval evidence](decisions/2026-12-30-nhl-kelly-inputs-protocol.md).

[Verified V13 and the NHL net return convention. The joint inputs and approval remain missing](decisions/2026-12-30-nhl-kelly-inputs-results.md). Next [audit same-game market dependence](decisions/2026-12-30-nhl-kelly-dependence-protocol.md).

[December 30 afternoon watch](decisions/2026-12-29-nhl-prospective-watch.md#december-30-afternoon-watch) confirmed the first start and documented a missed near-start check. All 21 pairs remain sealed, four starts pending.

[December 30, 4:31 p.m. Central](decisions/2026-12-29-nhl-prospective-watch.md#december-30-evening-recheck) rechecked the four late starts. A failed daily history refresh produced no forecast. All 21 pairs remain sealed.

[December 30 at 4:46 p.m. Central](decisions/2026-12-29-nhl-prospective-watch.md#december-30-later-forecasts) preserved four later native forecasts and eight timestamped quote sides separately. No change to the 21 sealed pairs.

[December 30, 5:15 p.m. Central](decisions/2026-12-29-nhl-prospective-watch.md#december-30-before-buffalo-at-florida) rechecked all four evening games and verified the later run against SQLite. No additional eligible pair or missed cutoff.

[December 30, 5:45 p.m. Central](decisions/2026-12-29-nhl-prospective-watch.md#december-30-buffalo-pregame) confirmed Buffalo at Florida was still pregame with 14 minutes remaining and checked the other three upcoming starts. No additional eligible pair or missed cutoff.

[December 30 at 6:15 p.m. Central](decisions/2026-12-29-nhl-prospective-watch.md#december-30-buffalo-start) confirmed Buffalo at Florida started at 6:08 and verified the three remaining pairs before puck drop. All 21 outcomes remain sealed.

[December 30 at 6:45 p.m. Central](decisions/2026-12-29-nhl-prospective-watch.md#december-30-edmonton-start) verified Edmonton at Boston started at 6:45. Rechecked Seattle and Toronto. All 21 forecast pairs remain sealed, with two starts pending.

[December 30, 7:16 p.m. Central](decisions/2026-12-29-nhl-prospective-watch.md#december-30-western-games-and-december-31-first-check) rechecked the two late games and both delivery chats. Opened December 31 tracking for eight games including four 1 p.m. starts. No new enrollment.

[December 30, 7:46 p.m. Central](decisions/2026-12-29-nhl-prospective-watch.md#december-30-late-pregame-review) verified the two late pairs and rechecked all eight December 31 games. No new enrollment or missed cutoff.

[December 30, 8:16 p.m. Central](decisions/2026-12-29-nhl-prospective-watch.md#december-30-seattle-pregame) verified Seattle pregame status 14 minutes before the scheduled start and rechecked nine other games. No new enrollment or missed cutoff.

[December 30 at 8:46 p.m. Central](decisions/2026-12-29-nhl-prospective-watch.md#december-30-seattle-start) verified the Vancouver report clock, confirmed the 8:38 p.m. start and rechecked Toronto and the eight December 31 games. All 21 pairs remain sealed.

[December 30, 9:16 p.m. Central](decisions/2026-12-29-nhl-prospective-watch.md#december-30-toronto-start) confirmed all 21 enrolled starts. Rechecked the eight December 31 games and identified 119 historical games with multiple matching markets for the dependence study. No sizing change.

[December 30 at 9:46 p.m. Central](decisions/2026-12-29-nhl-prospective-watch.md#december-30-historical-contract-replay) reproduced all 326 historical contracts and verified their outcomes, with no logical violations among 95 matched home win and home −1.5 pairs. Eight December 31 games await forecasts.

[December 30 at 10:15 p.m. Central](decisions/2026-12-29-nhl-prospective-watch.md#december-30-first-overnight-run) checked all eight December 31 games. [Historical same-game results](decisions/2026-12-30-nhl-kelly-dependence-results.md) show that removing one week reversed the 2024–25 home win and Over 6.5 association. Next verify probabilities on 95 paired home win and home −1.5 contracts. Adjusted sizing remains blocked.

[December 30 at 10:45 p.m. Central](decisions/2026-12-29-nhl-prospective-watch.md#december-30-home-margin-check) confirmed no new forecast pair. [Four probability sources](decisions/2026-12-30-nhl-kelly-margin-results.md) passed the home winning margin check in 95 paired games. Next compare one-goal calibration in the full historical archive.

[December 30 at 11:15 p.m. Central](decisions/2026-12-29-nhl-prospective-watch.md#december-30-margin-coverage) verified all eight December 31 games still await pairs. [Coverage across 2,798 games](decisions/2026-12-30-nhl-margin-coverage-results.md) shows the one-goal shortfall extends beyond paired quotes. Next score the full distribution.

[December 30 at 11:45 p.m. Central](decisions/2026-12-29-nhl-prospective-watch.md#december-30-joint-margin-scores) confirmed all five December 30 games finished with outcomes sealed. [Joint margin scores](decisions/2026-12-30-nhl-margin-joint-results.md) showed small gains with uncertain differences. Next compare with the paired Bovada markets.

[December 31 at 12:15 a.m. Central](decisions/2026-12-29-nhl-prospective-watch.md#december-31-paired-market-comparison) rechecked all eight December 31 games with no verified pair. [Bovada joint margin scores](decisions/2026-12-31-nhl-margin-bovada-results.md) led on both measures in both seasons for all three comparisons. Next separate winner and conditional margin errors.

[December 31 at 12:45 a.m. Central](decisions/2026-12-29-nhl-prospective-watch.md#december-31-winner-and-margin-errors) rechecked eight games with no new pair. [Winner and conditional margin results](decisions/2026-12-31-nhl-margin-parts-results.md) showed the winner deficit persisted in 46 of 48 omissions. Next reconcile moneyline coverage across subsets.

[December 31 at 1:15 a.m. Central](decisions/2026-12-29-nhl-prospective-watch.md#december-31-moneyline-coverage) rechecked all eight games with no new pair. [Moneyline coverage](decisions/2026-12-31-nhl-ml-pair-coverage-results.md) explains the 2024–25 reversal across 90 games. Next audit the archived puck lines and price overlap.

[December 31 at 1:45 a.m. Central](decisions/2026-12-29-nhl-prospective-watch.md#december-31-puck-line-orientation) rechecked all eight games with no new pair. [The 163 archived moneylines](decisions/2026-12-31-nhl-ml-line-orientation-results.md) split between 95 home −1.5 and 68 home +1.5 quotes. Next compare calibration within those fixed groups.

[December 31 at 2:15 a.m. Central](decisions/2026-12-29-nhl-prospective-watch.md#december-31-moneyline-brier-components) rechecked eight games with no new pair. [Brier components](decisions/2026-12-31-nhl-ml-brier-parts-results.md) identified a 2024–25 home +1.5 covariance advantage absent the prior season. Next check within-date and between-date contributions.

[December 31 at 2:45 a.m. Central](decisions/2026-12-29-nhl-prospective-watch.md#december-31-moneyline-date-components) found no new pair in eight games. The [same-date comparison](decisions/2026-12-31-nhl-ml-brier-dates-results.md) reversed across seasons on home +1.5 moneylines. Next compare ranking of winners and losers within dates.

[December 31 at 3:15 a.m. Central](decisions/2026-12-29-nhl-prospective-watch.md#december-31-moneyline-ranking) found no new pair in eight games. Bovada led the [same-date ranking comparison](decisions/2026-12-31-nhl-ml-date-ranking-results.md) overall in each season. Next compare archive coverage with both full seasons.

[December 31 at 3:45 a.m. Central](decisions/2026-12-29-nhl-prospective-watch.md#december-31-moneyline-coverage) found no new pair in eight games. [Moneyline coverage](decisions/2026-12-31-nhl-ml-rank-coverage-results.md) limited the ranking comparison to 30 of 456 game dates. Next check calibration against prior-season rates.

[December 31 at 4:15 a.m. Central](decisions/2026-12-29-nhl-prospective-watch.md#december-31-moneyline-calibration) found no new pair in eight games. [Anchor improved on prior-season rates](decisions/2026-12-31-nhl-ml-rate-coverage-results.md) in both seasons. Check how the direction of average error varies with slate size.

[December 31 at 4:45 a.m. Central](decisions/2026-12-29-nhl-prospective-watch.md#december-31-slate-size) found no new pair in eight games. [Slate size and missing prices](decisions/2026-12-31-nhl-ml-slate-size-results.md) influenced the calibration comparison. Next separate V13 Grand Salami tie and winner errors.

[December 31 at 5:15 a.m. Central](decisions/2026-12-29-nhl-prospective-watch.md#december-31-grand-salami-ties) found no new pair in eight games. [Grand Salami V13](decisions/2026-12-31-nhl-gs-v13-tie-results.md) showed lower overall log loss driven by winner forecasts. Next compare three seasons.

[December 31 at 5:45 a.m. Central](decisions/2026-12-29-nhl-prospective-watch.md#december-31-grand-salami-seasons) found no new pair in eight games. [Grand Salami winner forecasts](decisions/2026-12-31-nhl-gs-tie-seasons-results.md) improved on the pooled benchmark across three seasons. Next check 507 decisive dates.

[December 31 at 6:15 a.m. Central](decisions/2026-12-29-nhl-prospective-watch.md#december-31-morning-handoff) verified [16 overnight reports and 128 game checks](reproduction/nhl-2026-12-04/overnight_20261230_31.csv). Eight games still await verified pairs. First four starts at 1 p.m. Central.

[December 31 at 6:45 a.m. Central](decisions/2026-12-29-nhl-prospective-watch.md#december-31-early-morning-recheck) confirmed 134 future starts through January 17. All eight December 31 games await verified pairs. First four starts at 1 p.m. Central.

[December 31 morning freeze](decisions/2026-12-29-nhl-prospective-watch.md#december-31-morning-native-run) added eight pregame pairs. Check remote receipt and confirm actual starts from 1 p.m. Central. Keep all 29 sealed.

[December 31 at 7:46 a.m. Central](decisions/2026-12-29-nhl-prospective-watch.md#december-31-first-check-after-the-freeze) verified all eight frozen pairs and four successful GitHub checks. No schedule change through January 17. Next starts at 1 p.m. Central.

[December 31 at 8:15 a.m. Central](decisions/2026-12-29-nhl-prospective-watch.md#december-31-january-forecast-check) verified the eight December 31 pairs and logged 126 early January checks. No January pairs found yet. Recheck before the four 1 p.m. Central starts.

[December 31 at 8:45 a.m. Central](decisions/2026-12-29-nhl-prospective-watch.md#december-31-morning-schedule-and-delivery-recheck) confirmed unchanged schedules for all 134 upcoming games. Eight pairs frozen today, no early January pairs found. Recheck before 1 p.m. Central.

[December 31 at 9:15 a.m. Central](decisions/2026-12-29-nhl-prospective-watch.md#december-31-nine-fifteen-forecast-check) confirmed unchanged schedules for all 134 upcoming games. Eight pairs frozen today, no early January pairs found. Recheck before 1 p.m. Central.

[December 31 at 9:45 a.m. Central](decisions/2026-12-29-nhl-prospective-watch.md#december-31-daytime-opener-verification) confirmed unchanged schedules for all 134 upcoming games. Eight pairs frozen today, no early January pairs found. Recheck before 1 p.m. Central.

[December 31 at 10:16 a.m. Central](decisions/2026-12-29-nhl-prospective-watch.md#december-31-aggregate-delivery-review) confirmed unchanged schedules for all 134 upcoming games. Eight pairs frozen today, no early January pairs found. Recheck before 1 p.m. Central.

[December 31 at 10:45 a.m. Central](decisions/2026-12-29-nhl-prospective-watch.md#december-31-pregame-check-intervals) confirmed unchanged schedules for all 134 upcoming games. Eight pairs frozen today, no early January pairs found. Recheck before 1 p.m. Central.

[December 31 at 11:15 a.m. Central](decisions/2026-12-29-nhl-prospective-watch.md#december-31-venue-time-audit) confirmed unchanged schedules for all 134 upcoming games. Eight pairs frozen today, no early January pairs found. Recheck before 1 p.m. Central.

[December 31 at 11:45 a.m. Central](decisions/2026-12-29-nhl-prospective-watch.md#december-31-opener-time-confirmation) confirmed unchanged schedules for all 134 upcoming games. Eight pairs frozen today, no early January pairs found. Recheck before 1 p.m. Central.

[December 31 at 12:15 p.m. Central](decisions/2026-12-29-nhl-prospective-watch.md#december-31-midday-archive-check) confirmed unchanged schedules for all 134 upcoming games. Eight pairs frozen today, no early January pairs found. Recheck before 1 p.m. Central.

[December 31 at 12:45 p.m. Central](decisions/2026-12-29-nhl-prospective-watch.md#december-31-four-games-in-pregame) confirmed unchanged schedules for all 134 upcoming games. Eight pairs frozen today, no early January pairs found. Four games entered pregame. Confirm their starts and recheck before 2 p.m. Central.

[December 31 at 1:15 p.m. Central](decisions/2026-12-29-nhl-prospective-watch.md#december-31-opening-puck-drops) verified four actual starts, bringing the count to 25 of 29 sealed pairs. Next check before St. Louis at Vegas at 2 p.m. Central.

[December 31 at 1:45 p.m. Central](decisions/2026-12-29-nhl-prospective-watch.md#december-31-vegas-pregame) verified the St. Louis at Vegas pair 14m 19s before scheduled puck drop. Confirm the actual start after 2 p.m. Central.

[December 31 at 2:15 p.m. Central](decisions/2026-12-29-nhl-prospective-watch.md#december-31-vegas-start) confirmed the 2:08 p.m. Vegas start. Verified starts increased to 26 of 29. Next deadline is Colorado at Utah at 5 p.m. Central.

[December 31 at 2:45 p.m. Central](decisions/2026-12-29-nhl-prospective-watch.md#december-31-afternoon-recheck-at-1445) rechecked the three remaining pairs. Colorado at Utah is next at 5 p.m. Central.

[December 31 at 3:15 p.m. Central](decisions/2026-12-29-nhl-prospective-watch.md#december-31-afternoon-recheck-at-1515) rechecked the three remaining pairs. Colorado at Utah is next at 5 p.m. Central.

[December 31 at 3:45 p.m. Central](decisions/2026-12-29-nhl-prospective-watch.md#december-31-afternoon-recheck-at-1545) rechecked the three remaining pairs. Colorado at Utah is next at 5 p.m. Central.

[December 31 at 4:15 p.m. Central](decisions/2026-12-29-nhl-prospective-watch.md#december-31-afternoon-recheck-at-1615) rechecked the three remaining pairs. Colorado at Utah is next at 5 p.m. Central.

[December 31 at 9:19 p.m. Central](decisions/2026-12-29-nhl-prospective-watch.md#december-31-evening-coverage-gap) confirmed 29 of 29 starts, documented three missed follow-ups and excluded three later forecasts. January 1 opens at 1 p.m. Central.

[December 31 at 9:24 p.m. Central](decisions/2026-12-29-nhl-prospective-watch.md#december-31-january-opening-checks) recorded five January 1 games awaiting forecasts. Florida at Nashville starts at 1 p.m. Central.

[December 31 at 9:53 p.m. Central](decisions/2026-12-31-nhl-gs-winner-calibration.md) checked 507 decisive dates. Grouping improved Brier error in all seasons, but the direction of average bias reversed. No promotion. [Monitoring report](decisions/2026-12-29-nhl-prospective-watch.md#december-31-decisive-date-calibration).

[December 31, 10:23 p.m. Central](decisions/2026-12-31-nhl-gs-prior-rate.md) compared grouped and pooled forecasts against the prior two seasons’ decisive home-win rate. Grouping reduced Brier error by 7.02% across 507 dates. Next check staggered starts. [Run report](decisions/2026-12-29-nhl-prospective-watch.md#december-31-prior-season-winner-benchmark).

[December 31, 10:53 p.m. Central](decisions/2026-12-31-nhl-gs-scheduled-starts.md) attributed 97.19% of the grouped Brier gain to staggered dates. Next test sensitivity to later-game inputs. [Run report](decisions/2026-12-29-nhl-prospective-watch.md#december-31-staggered-starts-audit).

[December 31, 11:25 p.m. Central](decisions/2026-12-31-nhl-gs-first-start.md) found 12.9% of the historical Brier improvement survived pooling later games. Next isolate the contribution of those games. [Run report](decisions/2026-12-29-nhl-prospective-watch.md#december-31-first-start-sensitivity).

[December 31, 11:53 p.m. Central](decisions/2026-12-31-nhl-gs-later-only.md) attributed 95.9% of the Brier improvement over pooling to later starts. Next compare individual moneylines by start group. [Run report](decisions/2026-12-29-nhl-prospective-watch.md#december-31-later-game-contributions).

[January 1, 12:23 a.m. Central](decisions/2027-01-01-nhl-ml-start-groups.md) found the earliest-start moneyline advantage in only one of two seasons. Next hold dates fixed. [Run report](decisions/2026-12-29-nhl-prospective-watch.md#january-1-moneyline-start-groups).

[January 1, 12:53 a.m. Central](decisions/2027-01-01-nhl-ml-matched-starts.md) verified 19 matched dates and a reversal between seasons. Next isolate playoff influence. [Run report](decisions/2026-12-29-nhl-prospective-watch.md#january-1-matched-moneyline-dates).

[January 1, 1:23 a.m. Central](decisions/2027-01-01-nhl-ml-playoff-influence.md) measured playoff contributions on 19 matched dates. Next audit quote timing. [Run report](decisions/2026-12-29-nhl-prospective-watch.md#january-1-playoff-influence).

[January 1, 1:53 a.m. Central](decisions/2027-01-01-nhl-ml-capture-timing.md) verified 133 Bovada capture times. Next account for shared responses across dates. [Run report](decisions/2026-12-29-nhl-prospective-watch.md#january-1-moneyline-capture-timing).

[January 1, 2:23 a.m. Central](decisions/2027-01-01-nhl-ml-shared-responses.md) grouped dates sharing historical Bovada responses. Next check cross-game dependence. [Run report](decisions/2026-12-29-nhl-prospective-watch.md#january-1-shared-moneyline-responses).

[January 1, 2:53 a.m. Central](decisions/2027-01-01-nhl-kelly-cross-game.md) found a reversal across seasons in 539 paired moneyline errors. Next check sensitivity to date and pair weights. [Run report](decisions/2026-12-29-nhl-prospective-watch.md#january-1-cross-game-moneyline-errors).

[January 1, 3:23 a.m. Central](decisions/2027-01-01-nhl-kelly-pair-weights.md) found that four playoff dates amplified the cross-game reversal. Next isolate forecast differences. [Run report](decisions/2026-12-29-nhl-prospective-watch.md#january-1-cross-game-pair-weights).

[January 1, 3:53 a.m. Central](decisions/2027-01-01-nhl-kelly-ml-difference.md) traced the reversal to a pattern already present in normalized Bovada forecasts. Next compare external disagreement within and across dates. [Run report](decisions/2026-12-29-nhl-prospective-watch.md#january-1-anchor-and-market-differences).

[January 1, 4:23 a.m. Central](decisions/2027-01-01-nhl-publisher-by-date.md) attributed 93.55% of squared publisher disagreement to differences among games on the same date. Next compare game rankings. [Run report](decisions/2026-12-29-nhl-prospective-watch.md#january-1-publisher-disagreement-by-date).

[January 1, 4:53 a.m. Central](decisions/2027-01-01-nhl-publisher-ranks.md) found that ordering accounted for 44.84% of squared within-date publisher disagreement. Next compare Brier components on the previously graded 22 games. [Run report](decisions/2026-12-29-nhl-prospective-watch.md#january-1-external-home-probability-rankings).

[January 1, 5:23 a.m. Central](decisions/2027-01-01-nhl-historical-brier.md) reproduced four historical moneyline scores and separated daily from within-date differences. Next isolate forecast variance and covariance with outcomes. [Run report](decisions/2026-12-29-nhl-prospective-watch.md#january-1-historical-brier-components).

[January 1, 5:53 a.m. Central](decisions/2027-01-01-nhl-historical-covariance.md) separated forecast variance and covariance in 22 historical moneylines. Next compare both Day-0 training windows with the historical benchmark. [Run report](decisions/2026-12-29-nhl-prospective-watch.md#january-1-historical-forecast-covariance).

[January 1, 6:23 a.m. Central](decisions/2027-01-01-nhl-window-variance.md) verified both Day-0 training windows on 2,622 moneylines and 111 weekly omissions. [Morning check and 16 overnight reports](decisions/2026-12-29-nhl-prospective-watch.md#january-1-morning-handoff-and-training-windows).

[January 1, 6:53 a.m. Central](decisions/2027-01-01-nhl-slate-error.md) measured daily home-win rate errors across 360 dates, including 15 with one eligible game. [Forecast check and commands](decisions/2026-12-29-nhl-prospective-watch.md#january-1-daily-errors-by-slate-size).

[January 1 morning freeze](decisions/2026-12-29-nhl-prospective-watch.md#january-1-morning-forecast-freeze) verified five new Day-0 and V15 pairs before play. All 34 remain sealed pending closeout.

[January 1, 7:54 a.m. Central](decisions/2027-01-01-nhl-opening-effect.md) separated daily error changes from weighting changes across 15 dates with opening prices. [Forecast check and commands](decisions/2026-12-29-nhl-prospective-watch.md#january-1-opening-price-sensitivity).

[January 1, 8:23 a.m. Central](decisions/2027-01-01-nhl-opening-brier.md) measured individual moneyline Brier error by historical price availability and omitted affected weeks. [Forecast check and commands](decisions/2026-12-29-nhl-prospective-watch.md#january-1-individual-moneyline-errors).

[January 1, 8:53 a.m. Central](decisions/2027-01-01-nhl-market-adjustment.md) compared the size of Day-0 adjustments with their alignment with market errors in 2,622 games. [Forecast checks, receipt correction and commands](decisions/2026-12-29-nhl-prospective-watch.md#january-1-adjustments-to-market-forecasts).

[January 1, 9:23 a.m. Central](decisions/2027-01-01-nhl-joint-direction.md) traced the direction of Day-0 adjustments to original fitted groups across 2,622 games. [Forecast checks and commands](decisions/2026-12-29-nhl-prospective-watch.md#january-1-direction-of-moneyline-adjustments).

[January 1, 9:53 a.m. Central](decisions/2027-01-01-nhl-home-offsets.md) compared the four original Day-0 home moneyline adjustments with observed home wins and normalized market estimates. [Forecast checks and commands](decisions/2026-12-29-nhl-prospective-watch.md#january-1-home-moneyline-calibration-by-training-group).

[January 1, 10:23 a.m. Central](decisions/2027-01-01-nhl-paired-sides.md) compared both archived moneyline sides on the same 2,622 physical games. [Forecast checks and commands](decisions/2026-12-29-nhl-prospective-watch.md#january-1-paired-home-and-away-moneyline-errors).

[January 1, 10:53 a.m. Central](decisions/2027-01-01-nhl-paired-loss.md) measured the contribution of probability sum errors to paired Brier scores across 2,622 games. [Forecast checks and commands](decisions/2026-12-29-nhl-prospective-watch.md#january-1-probability-sum-error-and-paired-brier-scores).

[January 1, 11:23 a.m. Central](decisions/2027-01-01-nhl-side-audit.md) traced 88 historical away forecasts and reproduced four moneyline comparisons. [Forecast checks and commands](decisions/2026-12-29-nhl-prospective-watch.md#january-1-historical-forecast-side-audit).

[January 1, 11:53 a.m. Central](decisions/2027-01-01-nhl-ml-omissions.md) tested game and team omissions on 22 December games and verified five new external forecast pairs. [Forecast checks and commands](decisions/2026-12-29-nhl-prospective-watch.md#january-1-game-and-team-sensitivity).

[January 1, 12:23 p.m. Central](decisions/2027-01-01-nhl-jan01-moneylines.md) verified 20 native moneyline selections across five games against pregame delivery and publisher evidence. [Forecast checks and commands](decisions/2026-12-29-nhl-prospective-watch.md#january-1-pregame-moneyline-comparison).

[January 1, 12:53 p.m. Central](decisions/2026-12-29-nhl-prospective-watch.md#january-1-florida-at-nashville-pregame-check) verified all five totals pairs, recorded Florida at Nashville in pregame status and confirmed both moneyline archives on GitHub before the first scheduled start.

[January 1, 1:23 p.m. Central](decisions/2026-12-29-nhl-prospective-watch.md#january-1-nashville-start-confirmed) confirmed the 1:09 p.m. Nashville start, preserved the 12:53 p.m. pregame check and verified the four later pairs.

[January 1, 1:53 p.m. Central](decisions/2026-12-29-nhl-prospective-watch.md#january-1-chicago-pregame-check) verified Boston at Chicago in pregame status and the three later pairs. The Nashville start and last pregame check were unchanged.

[January 1, 2:23 p.m. Central](decisions/2026-12-29-nhl-prospective-watch.md#january-1-chicago-start-confirmed) confirmed Chicago’s 2:08 p.m. start against the prior ledger and remote timestamp, preserved Nashville’s cutoff and rechecked all three later pairs.

[January 1, 2:53 p.m. Central](decisions/2026-12-29-nhl-prospective-watch.md#january-1-anaheim-and-san-jose-pregame-checks) verified Anaheim and San Jose in pregame status, rechecked Pittsburgh and preserved the first two games’ pregame timestamps.

[January 1, 3:23 p.m. Central](decisions/2026-12-29-nhl-prospective-watch.md#january-1-anaheim-and-san-jose-starts-confirmed) confirmed both 3:08 p.m. starts against the prior ledger and GitHub timestamps, preserved the earlier checks and verified the 5 p.m. forecast pair.

[January 1, 3:53 p.m. Central](decisions/2026-12-29-nhl-prospective-watch.md#january-1-pittsburgh-forecast-recheck) verified the Pittsburgh pair across a database snapshot change and recorded the 14 January 2 games with first and latest checks.

[January 1, 4:23 p.m. Central](decisions/2026-12-29-nhl-prospective-watch.md#january-1-pittsburgh-and-january-2-schedule-check) rechecked Pittsburgh and matched all 14 January 2 games to the dated NHL status feed. Montreal at Florida starts first at noon Central.

[January 1, 4:53 p.m. Central](decisions/2026-12-29-nhl-prospective-watch.md#january-1-pittsburgh-pregame-check) preserved a second Pittsburgh forecast separately before the scheduled start and rechecked all 14 January 2 games.

[January 1, 5:23 p.m. Central](decisions/2026-12-29-nhl-prospective-watch.md#january-1-all-five-starts-confirmed) confirmed all five January 1 starts, excluded the second Pittsburgh pair and checked the 14 January 2 games.

[January 1, 5:53 p.m. Central](decisions/2026-12-29-nhl-prospective-watch.md#january-1-remaining-puck-drop-times) verified 68 remaining start times across 121 games and identified the two dates where the lowest NHL ID starts later than the earliest game.

[January 1, 6:23 p.m. Central](decisions/2026-12-29-nhl-prospective-watch.md#january-1-evening-source-comparison) verified unchanged NHL forecast files and 68 scheduled start times after changes in the database and January 2 status feed.

[January 1, 6:53 p.m. Central](decisions/2026-12-29-nhl-prospective-watch.md#january-1-nhl-catalog-baseline) established a reproducible baseline for five NHL tables and reconfirmed 121 remaining games.

[January 1, 7:23 p.m. Central](decisions/2026-12-29-nhl-prospective-watch.md#january-1-first-nhl-catalog-comparison) confirmed all five monitored NHL tables still matched the baseline after a database change and verified the January 2 schedule.

[January 1, 7:53 p.m. Central](decisions/2026-12-29-nhl-prospective-watch.md#january-1-slate-complete) confirmed the last January 1 game finished with the original pair preserved and verified all 14 January 2 starts.

[January 1, 8:23 p.m. Central](decisions/2026-12-29-nhl-prospective-watch.md#january-1-official-status-check) verified official status for all five January 1 games and unchanged start times for the 14 January 2 games.

[January 1, 8:53 p.m. Central](decisions/2026-12-29-nhl-prospective-watch.md#january-1-pre-overnight-check) verified the January 2 forecast check and 68 remaining start times.

[January 2, 8:50 a.m. Central](decisions/2026-12-29-nhl-prospective-watch.md#january-2-morning-forecast-failure-and-team-sensitivity) recorded the morning issuance failure and [96 comparisons without repeated teams](decisions/2027-01-02-nhl-ml-disjoint.md).

[January 2, 8:59 a.m. Central](decisions/2026-12-29-nhl-prospective-watch.md#january-2-equal-team-weights) confirmed the missing forecast rerun and [tested equal team weights](decisions/2027-01-02-nhl-ml-team-weights.md).

[January 2, 9:28 a.m. Central](decisions/2026-12-29-nhl-prospective-watch.md#january-2-moneyline-timing-sensitivity) found no new forecast run and [tested moneyline timing sensitivity](decisions/2027-01-02-nhl-ml-timing-weights.md).

[January 2, 9:59 a.m. Central](decisions/2026-12-29-nhl-prospective-watch.md#january-2-native-pair-freeze) froze all 14 January 2 totals pairs and [audited 13 December price pairs](decisions/2027-01-02-nhl-ml-paste-coverage.md).

[January 2, 10:28 a.m. Central](decisions/2026-12-29-nhl-prospective-watch.md#january-2-pregame-moneyline-coverage) reverified all 14 frozen pairs and [matched the four moneyline sources](decisions/2027-01-02-nhl-ml-coverage.md).
