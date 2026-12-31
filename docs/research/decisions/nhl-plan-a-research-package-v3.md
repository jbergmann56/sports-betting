# NHL Plan A research package v3

The original eight-ledger inventory is pinned at commit ce9570989a2697b5986028535cf0e6eb415a9ed7 on PR #80. Dated supplements below extend that baseline. The [seasonal evidence manifest](../results/2026-12-29-nhl-package-v3-seasonal-pins.json) adds the model, calibration and receipt ledgers for the December 29, 4:41 a.m. Central update. Existing probability and sizing authorizations stand. The [v2 package](nhl-plan-a-research-package-v2.md) preserves the earlier analyses and registered validation sequence. The [live progress page](nhl-plan-a-current-progress.md) records subsequent runs.

## Historical data ready for research

[All five annual winner fits, four calibration maps and ten goal regressions](2026-12-29-nhl-base-training-results.md) match within numerical precision. November 19 Week 8 used the 2025 estimator trained through June 2024. [Removing playoff games](2026-12-29-nhl-postseason-training-results.md) reduced totals error and increased side errors slightly across 2,624 regular games. The revised 2024–25 Over 6.5 forecast still averaged 4.05 percentage points high. [Across 298 matched markets](2026-12-29-nhl-postseason-market-results.md), removing playoff games improved only 2024–25 totals. The market still had lower error in that comparison. No test had the 12 required groups. [The extended archive check](2026-12-29-nhl-archive-residual-results.md) identified 522 unlinked schedule IDs and no new market sides. [The first identity check](2026-12-29-nhl-schedule-id-results.md) resolved 15 using live responses. [Eight more live matches](2026-12-29-nhl-live-identity-results.md) leave 499 unresolved. The same report reconciles the NHL Model claim of 4,195 historical puck-line forecasts to 312 retained pairs and 3,883 games with moneylines only, by season count. [The selection check](2026-12-29-nhl-pl-selection-results.md) found no complete match on signed puck line and both prices. The published counts would require at least 108 moneyline-only games across 192 distinct selections. [All 1,398 PL V1 Anchor probabilities](2026-12-29-nhl-pl-v1-results.md) match the earlier structural archive. 54 selected games cleared signed-line and input checks. None has verified issuance. [Neither challenger consistently improved on Anchor or Bovada](2026-12-29-nhl-pl-v1-validation-results.md). All four comparisons included zero within their 95% intervals. [Eight games account for the reversal](2026-12-29-nhl-pl-v1-timing-results.md). Only ten had comparable repeated prices in 2024–25. The [original development-season audit](2026-12-29-nhl-gap-training-support.md) traces all 1,086 gaps to the October 6 base. [Confirmed two complete 2022 workbook slates and reconciled all 888 price selection rows](2026-12-29-nhl-schema-market-results.md). No new authenticated Bovada pairs. [All 19 later estimates reproduced](2026-12-29-nhl-workbook-forecast-results.md). No verified pregame win estimates. [Reconciled 602 Day-0 market controls and located 83 spreadsheet lookup differences](2026-12-29-nhl-workbook-lookup-results.md). [Zero of eight disputes have unique pregame support](2026-12-29-nhl-workbook-conflict-results.md). [Reproduced 19,653 market choices and found five exact game pairs with identical selected prices](2026-12-29-nhl-workbook-duplicate-results.md). [Three historical records depended on 2020–21 to reach 50 games](2026-12-29-nhl-price-support-results.md). [Only 15 training and 20 test contracts matched original terms](2026-12-29-nhl-price-origin-results.md). [No 2024–25 sign changed under three margin methods](2026-12-29-nhl-anchor-margin-results.md). [Four of 32 single-club exclusions reversed the 2024–25 moneyline anchor result](2026-12-29-nhl-anchor-club-results.md). [The 2024–25 home-win bias differed by 8.81 points between groups](2026-12-29-nhl-anchor-coverage-results.md). [Different lines account for 155 of 264 same-date exclusions](2026-12-29-nhl-anchor-eligibility-results.md). [Prior-only totals had lower 2024–25 Brier error than rolling](2026-12-29-nhl-anchor-brier-results.md). [Season bias correction explained 97.7% of the prior-only totals improvement](2026-12-29-nhl-anchor-dates-results.md). [Neither seasonal adjustment changed same-day ranking](2026-12-29-nhl-anchor-ranking-results.md). [Four goal-count models reduced error on Over 6.5](2026-12-29-nhl-count-ranking-results.md). Same-day ranking remained weak in 2024–25. [No count model reliably beat the prior season’s Over 6.5 rate](2026-12-30-nhl-count-frequency-results.md). [The expected playoff scoring decline reversed in 2024–25](2026-12-30-nhl-count-phase-results.md). [Archived 6.5 lines cover only 68 games and the market comparison changes across weeks](2026-12-30-nhl-count-market-results.md). [Both PuckCast editions agreed with all five Day-0 favorites](2026-12-30-nhl-external-editions-results.md). [Verified five MomentumNHL projections and compared goal directions](2026-12-30-nhl-external-goals-results.md). [The 37 visible score pairs understated the average margin and moneyline gaps across 46 games](2026-12-30-nhl-goal-display-results.md). [Six complete slates qualified for external aggregate comparison](2026-12-30-nhl-goal-slate-results.md). [V15 means fell between the two publisher sums on both eligible dates](2026-12-30-nhl-goal-v15-results.md). [V15 ordering varied by date at equal lines](2026-12-30-nhl-goal-order-results.md). [Lower within-date error offset higher daily error in 2024–25 on 27 matched totals](2026-12-30-nhl-count-market-dates-results.md). [Alignment differences explained 92–99% of the lower within-date error](2026-12-30-nhl-count-market-variance-results.md). [Game-specific gains weakened on other dates in 2024–25](2026-12-30-nhl-count-market-coverage-results.md). [All 24 simultaneous intervals included zero](2026-12-30-nhl-count-coverage-intervals-results.md). [Verified intended net returns and documented the missing Kelly inputs](2026-12-30-nhl-kelly-inputs-results.md). [Reproduced 326 historical contracts and verified 95 nested moneyline and puck-line pairs](2026-12-29-nhl-prospective-watch.md#december-30-historical-contract-replay). [Six joint comparisons and 41 weekly omissions](2026-12-30-nhl-kelly-dependence-results.md) show the 2024–25 home win and Over 6.5 association changes sign without one week. [The 95 matched margins](2026-12-30-nhl-kelly-margin-results.md) were coherent for all four sources. The original anchor underestimated one-goal home wins by 6.72 pp in 2024–25. [Full-season checks](2026-12-30-nhl-margin-coverage-results.md) confirmed a 3.90 and 3.83 pp one-goal shortfall in the two seasons. [Joint scores](2026-12-30-nhl-margin-joint-results.md) improved slightly with both recalibrations, with all 12 intervals including zero. [Normalized Bovada prices](2026-12-31-nhl-margin-bovada-results.md) had lower joint errors in all 12 comparisons on the 95 paired games. [Winner errors](2026-12-31-nhl-margin-parts-results.md) favored Bovada across six paired comparisons and 46 of 48 group omissions. Next reconcile the all-moneyline and paired samples. [Five December 30 pairs](../reproduction/nhl-2026-12-04/dec30_export_pairs.csv) bring sealed coverage to 21 games, [all 21 starts confirmed](2026-12-29-nhl-prospective-watch.md#december-30-toronto-start). [Four subsequent pairs](2026-12-29-nhl-prospective-watch.md#december-30-later-forecasts) are excluded by the earliest-capture rule.

[Stale-input sensitivity](2026-12-29-nhl-oct27-influence-results.md). No single game changed the six pooled rankings, but 17 of 84 equal-date omissions did. [The archived binary](2026-12-29-nhl-champion-binary.md) matches all 156 earlier research groups. No October 7 dispatch was recovered.

[Verified October histories and November features](2026-12-29-nhl-feature-vintage-results.md). The original October 27 V15 ten-game run used results through October 25. Flag Kings at Chicago as stale in any independent analysis. No future result entered the 716 November rebuild team records tested. The recovered 202-game file is history only. The October 29 forecast ledger remains missing.

[October 29 forecast delivery and prior games](2026-12-29-nhl-oct29-forecast-results.md). All 57 printed selections with prices matched the corresponding user message. Of those, 37 fail against the other edition. No original receipts or forecast ledger recovered. The 25-game totals summary is consistent with earlier scores within rounding.

[Whole-slate historical count comparison](2026-12-29-nhl-complete-clock-totals-results.md). Across 16 dates, EXP minus market conditional log loss was −.002806 with a clustered 95% interval from −.023103 to +.017490. None of four fixed variants justified a change. Historical forecast issuance remains unverified.

[Thirty complete dates in a single response per slate](2026-12-29-nhl-slate-receipt-results.md). [Reconstructed ML, PL and OU ledger](../reproduction/nhl-2026-12-04/slate_receipt_latest_sides.csv) contains 1,008 sides across 168 games. Within 24 hours of every reported start, 17 dates passed the full input checks. Neither of the two matching totals has verified forecast issuance and the two prices were observed in separate captures.

[Three-way December totals comparison](2026-12-29-nhl-december-three-model-results.md). Matched 65 of 66 games across nine dates. The ranking changed by week. On the 13 native totals at six, Day-0 had the lowest push error and V15 had the lowest conditional direction error on 12 decisions. No change to the champion.

[Week 8 and Day-0, 63 unique games](2026-12-29-nhl-week8-editions-results.md). All 15 overlapping games matched by official ID. The four December 16 games had revised inputs. The second week's puck-line ranking changed and one total became a push. No promotion.

[Market calibration control and five-year URL audit](2026-12-29-nhl-day0-market-control-results.md). Weekly Day-0 loss was .657366 against .657336 for the weekly market control. Neither seasonal approach showed reliable incremental accuracy. Matched all 64 response records and accounted for 1,221 URL exclusions.

[Seasonal calibration of Day-0 moneylines](2026-12-29-nhl-day0-seasonal-results.md). In 2,622 historical games, weekly updates reduced loss by .000467 versus prior-only calibration (Holm p = .478) and .000105 versus the historical market (Holm p = 1). No reliable improvement. No promotion.

[Historical Day-0 moneyline normalization](2026-12-29-nhl-day0-pair-results.md). Across 2,622 games, normalized loss was .657519 versus .657828 for the original home forecast and .657470 for the no-vig market. Neither contrast cleared Holm adjustment. Home wins were understated by 2.06 points. No release change.

[Day-0 comparison by archive coverage](2026-12-29-nhl-day0-coverage-results.md). For 2023-24 and 2024-25, Day-0 minus market log loss was -0.001401 on 184 games with archived quotes and +0.000490 on the other 2,438. The gap reversed between seasons. The 95% interval of -0.005690 to +0.001907 allows either direction. All scores use the original historical V13 reference.

[Coverage of all 12,594 game and market combinations](2026-12-29-nhl-market-coverage.md). Of 1,010 original price forecasts, 28 coincide with a paired Bovada observation. Four selected totals and 12 across all editions passed the input and price checks, all within the week of October 7, 2024. No issuance evidence. Ten V3 moneyline prices matched both sides numerically at other books. No substitution.

[Forecast timing and original quote evidence](2026-12-29-nhl-early-quotes.md). Of 272 observations, 219 cleared the historical input screen. Of those, 22 matched totals prices and lines on 12 games. Only two games matched within 24 hours and neither has a verified forecast receipt. An expanded pre-2023 search reproduced all 120 previous sides and excluded 54 conflicting sides. No change to original data or authorization.

[Added eight August observations](2026-12-29-nhl-slate-composition.md) for four existing games. Combined inventory of 272 snapshots from 41 qualifying responses, 816 markets and 1,632 sides. Only six weekend games fall on complete dates. All early-season complete dates are in 2024-25. Use the original 218 boards for existing comparisons. Keep the [48 new sides](../reproduction/nhl-2026-12-04/summer_coupons_sides.csv) separate per the [forecast timing protocol](2026-12-29-nhl-early-quote-protocol.md).

[Three June 2022 workbook projections](../reproduction/nhl-2026-12-04/june_revisions.csv) matched the same 461 mapped rows and yielded zero fills. Ten listed revisions have no retained projection.

[Earlier ML normalization and updated registry search](2026-12-29-nhl-early-normalization.md). All 2,353 official results verified. Seven research-only normalized pairs in a separate ledger, zero new quotes. No exact name hits among 452 registered sources.

[Complete slate and input checks](2026-12-29-nhl-complete-lines-results.md) narrow the coverage below to 23 dates and 130 games with 390 [archived two-sided markets](../reproduction/nhl-2026-12-04/complete_lines_pairs.csv). Only 126 games fall outside the first training season. No reliable advantage on 121 totals decisions under the [fixed protocol](2026-12-29-nhl-complete-lines-protocol.md). [October 2022 revisions](2026-12-29-nhl-october-drive-fields.md) left all 1,086 missing market fields unresolved.

[Earlier 2021-22 audit](2026-12-29-nhl-early-boards.md) verifies 20 games across six dates. [Strength and team history checks](2026-12-29-nhl-earlier-league.md) clear 15 games, including nine on three complete dates. Only seven of those nine clear the broader screen for every prior league result. One complete board matches every original price. Workbook clock and forecast issuance remain unverified. Keep this cohort separate from the three target seasons below.

| Season | Games with a six-sided board | Games on complete dates | Games on partial dates |
|---|---:|---:|---:|
| 2022–23 | 21 | 4 | 17 |
| 2023–24 | 93 | 73 | 20 |
| 2024–25 | 104 | 91 | 13 |
| Total | 218 | 168 | 50 |

The selected boards contain 1,308 bookmaker sides covering 654 ML/PL/OU markets. They reconcile to 35 retained responses. Thirty of 678 league dates are complete. On those dates every selected board predates the first scheduled start. The other 17 dates use individual-game deadlines. Combining populations requires retaining each game’s selection rule. [Ledger and raw replay](2026-12-29-nhl-selected-game-boards.md)

All 1,009 pre-2023 gap-game finals match the official club schedules. The original workbook still has 1,086 missing market fields. The secondary publisher’s two incorrect finals and its source limitations are recorded separately. [Result audit](2026-12-29-nhl-pre2023-final-discrepancies.md) · [Field-level disposition](2026-12-22-nhl-original-field-disposition.md)

The prior [expanded snapshot inventory](2026-12-29-nhl-alternate-bovada-editions.md) supplements this selection. Across 39 original responses, it contains 264 snapshots of the same 218 games, including 32 newly indexed alternatives. Twenty games have an exact original workbook total and price pair somewhere in the archive. Twelve clear timing checks. All twelve lack verified forecast issuance. Preserve the original ten selected matches and four selected timing passes separately. No eligible replay games were added.

[Official schedule and capture audit](2026-12-29-nhl-club-clock.md) reconciled 4,198 games and 678 dates. A separate same-response cohort contains 168 games across the same 30 dates. It differs from the original selection on Colorado at Utah, December 27, 2024. Use the documented edition for each analysis. No new games or eligible segment forecasts.

## Frozen replay and segments

[Historical champion registry identity](2026-12-29-nhl-champion-registry-lineage.md) confirms the 156-row hierarchy and 51 fallback records across six tracks. Neither that hierarchy nor the 12-row prospective list establishes the dated v0.1 composite dispatch.

[Across all editions](2026-12-29-nhl-edition-market-provenance.md), 360 unique structural matches span 189 games, with all three at a single capture for 40. Of 12 timing-qualified price-specific totals, six match the structural contract at the same capture. Keep the 357 original matches separate. No v0.1 issuance recovered.

[Selected market evidence](2026-12-29-nhl-selected-market-provenance.md) joins 654 paired markets to their original archive receipts, side identities, contracts and timing. The 357 structural matches cover 189 games. Only 38 games have all three structural markets. One of four price-specific matches also matches structural totals. No dated issuance verified.

The [moneyline and puck-line comparison](2026-12-29-nhl-ml-pl-editions-replay.md) reproduced 8,396 structural and 650 price-specific forecasts from the original archive. The V3 dataset changed 317 existing ML price pairs. Reproduce its archived book selections with the original floating-point rule. Exact tie resolution changes 818 selections. No V3 addition closes the original 2023–24 price-forecast gap.

The [original workbook audit](2026-12-29-nhl-workbook-market-origins.md) traced 5,799 selected market entries. Eleven of the twelve archived 2024–25 price-specific puck-line handicaps were calculated from moneylines. One also used copied moneyline prices. All twelve require independent evidence before market-relative validation. The [October preview comparison](2026-12-29-nhl-october-market-checks.md) confirms agreement on direction but no exact two-sided puck-line price matches.

Of 654 historical game-market targets, 436 match the structural forecast side and line. Of these, 409 pass the two-team history clock rule, including season-opening cases subject to initialization checks. A subsequent [league-wide rating audit](2026-12-29-nhl-league-srs-clock.md) excludes 66 matches from the common comparison with strength-dependent challengers. At most 343 remain in that comparison, including 256 on 23 complete dates clearing both screens for every game. The [independent structural totals replay](2026-12-29-nhl-structural-totals-replay.md) recovers 14 additional timing candidates for structural totals alone, raising the structural-only count to 357. The [price-specific replay](2026-12-29-nhl-price-totals-replay.md) reproduced all 360 archived totals probabilities and isolated a mixed-source repair in the later master. Of 28 available price-specific forecasts on selected boards, ten totals match both line and prices. Four also pass the clock rule. Their source workbook confirms the prices; all four lack a dated forecast delivery at the selected quote. The four are a separate price-track comparison and must not be added to the structural count. [Structural reconciliation](2026-12-29-nhl-five-excluded-date-contracts.md) · [Price tracks](2026-12-29-nhl-all-price-track-reconciliation.md) · [Workbook evidence](2026-12-29-nhl-four-workbook-delivery-leads.md)

The October 6 release covers a different challenger registry. October 7 chat text documents two prospective composites, but the full dated definitions, endpoint and missing-input conventions, and dispatch order remain unavailable. No original v0.1 replay has been verified. After recovery, replay unchanged first. Only then apply the predeclared Champion-independent discovery protocol, chronological holdout, market-relative calibration, physical-game and calendar-block clustering, multiple-testing controls and A/B+/B/Lean/Pass research tiers. Historical quote availability alone authorizes none of those tiers. [Registry delivery chronology](2026-12-29-nhl-october-registry-delivery.md) · [Validation design](2026-11-28-nhl-history-and-segment-readiness.md)

## Independent modeling evidence and next decisions

- **December result and quote receipts.** [Matched all 12 original imports and 210 individual market sides](2026-12-29-nhl-v11-history.md). Separate local receipts cover 16 of 79 supplied results. The remaining 63 and all 384 staged results have only import times. Zero new timed quotes. Next [assess schedule coverage](2026-12-29-nhl-slate-composition-protocol.md).

- **V15 frozen inputs.** [Replayed eight December files and matched 558 previous results](2026-12-29-nhl-v11-features.md). User-supplied prior results enter all 35 selected games. The 12 edition comparisons isolate the contribution of market inputs and rolling history. [Original result and market receipt protocol](2026-12-29-nhl-v11-history-protocol.md).

- **Grand Salami reproduction.** [Verified the archived editions and reproduced four boards](2026-12-29-nhl-v11-boards.md). All 125 margin cells agree with the two-season reconstruction. No authenticated quote clock or original empirical total distribution. The registry search now covers 479 files. [V15 feature protocol](2026-12-29-nhl-v11-feature-protocol.md).

- **Training duration.** [Three seasonal window tests across 536 dates and 3,911 games](2026-12-29-nhl-gs-window-results.md). The two-year fit reproduces V13. No adjusted advantage for either duration. [V11 snapshot audit](2026-12-29-nhl-v11-selection.md) verifies the earlier 35-game comparison against full exports and four aggregate boards. [Contract verification design](2026-12-29-nhl-v11-gs-contract-protocol.md).

- **Grand Salami historical comparison.** [Earlier test, cutoff review and three workbook revisions](2026-12-29-nhl-gs-earlier-results.md). Grouping beat pooled in two of four seasons after adjustment within each study. No reliable improvement over V13. [Training window design](2026-12-29-nhl-gs-window-protocol.md).

- **Grand Salami calibration.** [V13 spreads on 178 dates and the prior-season challenger across 359 dates](2026-12-29-nhl-gs-handicap-results.md). Only 2023-24 beat pooled after nine-test adjustment. No change to V13. [One-year protocol](2026-12-29-nhl-gs-one-year-protocol.md) and [older-season design](2026-12-29-nhl-gs-earlier-protocol.md).

- **Complete-board timing.** [Results and source audit](2026-12-29-nhl-whole-board-results.md) under the [movement design](2026-12-29-nhl-whole-board-protocol.md) and [36-scenario comparison](2026-12-29-nhl-capture-range-protocol.md). The reference model changes places with the market. The 27 scenarios ordered by date have the same bounds. [Grand Salami spread protocol](2026-12-29-nhl-gs-handicap-protocol.md).

- **Market coverage.** [Why the prior-season adjustment scored worse at archived totals](2026-12-29-nhl-mean-attribution-results.md). Sample restriction accounts for 76% of the log-loss difference in this comparison order. [Design](2026-12-29-nhl-mean-attribution-protocol.md). Historical sample only.

- **Season calibration.** [Prior-season ratio](2026-12-29-nhl-mean-ratio-results.md) reduced pooled mean error but performed worse at the selected quotes. [Design](2026-12-29-nhl-mean-ratio-protocol.md). No promotion.

- **Early PL evidence.** [October 6-7 definition history and 3,936 team records](2026-12-29-nhl-october-rest.md). The older default on 159 openers does not authorize a v0.1 fallback.
- **Goal distribution.** [Season-forward regulation count results](2026-12-29-nhl-regulation-shape-results.md) and [design](2026-12-29-nhl-regulation-shape-protocol.md). No reliable gain at 163 posted totals. Check mean bias separately.

- **Dated gap calculation.** [October 6-7 source messages and 2,958-game verification](2026-12-29-nhl-october-expected.md). The gap uses ten-game GF and GA. No registry replay or assumption about the third condition.
- **Regulation ties.** [Season-forward calibration](2026-12-29-nhl-tie-offset-results.md) improved tie Brier, with no reliable gain for posted totals. [Fixed design](2026-12-29-nhl-tie-offset-protocol.md). No promotion.

- **Early-season team inputs.** [Checked 288 short-history games and 251 historical price snapshots](2026-12-29-nhl-short-history-results.md). Both prior-season variants reversed direction by season. [Design](2026-12-29-nhl-short-history-protocol.md). The October 6 form field uses the prior regular season in weeks 1-7. It cannot supply the missing October 7 definition.

- **Opener treatment.** [V2 and V15 dependencies and training comparison](2026-12-29-nhl-opener-results.md) under the [fixed design](2026-12-29-nhl-opener-protocol.md). Verified all 264 snapshots. The 147 eligible games had full histories. Excluding opener training rows showed no advantage. No change to authority.

- **Season boundaries.** [Reproduced V13 history inputs](2026-12-29-nhl-v13-window-results.md) under the [window design](2026-12-29-nhl-v13-window-protocol.md). Prior-season carryover changed combined five-game goals allowed by 1.81 goals on average on two short-window selections. No forecast or tier change.

- **V13 totals selection history.** [Reconciled all 16 validation rows](2026-12-29-nhl-v13-selections.md). The 292 workbook selections belong to development. Four later observed selections include one push. None establishes timed issuance.

- **Count V6 input sensitivity.** [Compared four historical variants](2026-12-29-nhl-count-input-results.md) under the [fixed design](2026-12-29-nhl-count-input-protocol.md). Equal weights reproduce the frozen binary. The 53 hybrids lack observed Over prices. Verify V13 selections separately.

- **Pre-2023 gap reconciliation.** [Compared all 1,086 fields across the original, V3 and V13](2026-12-29-nhl-gap-editions.md). The 57 later entries include a 5.0 price attached to 5.5 and one mixed-source control. No original or timed market additions.

- **Elapsed weeks.** [Historical base comparison across ML, PL and OU](2026-12-29-nhl-elapsed-phase-results.md). In 2024–25 all three weekly intervals include zero. Retain original weeks.

- **Historical inputs.** [Traced 740 team records to original season-forward samples](2026-12-29-nhl-week-inputs.md). The [elapsed-week diagnostic](2026-12-29-nhl-elapsed-phase-protocol.md) is frozen for retrospective comparison only.

- **Original weeks.** [Traced the 149 inputs and verified remote pregame receipt](2026-12-29-nhl-week-source.md). Retain the original weeks and the 344 chronology exclusions. Replacing all week labels would alter 370 structural inputs.

- **Second native date.** [All 11 December 29 pregame pairs captured](2026-12-29-nhl-native-freeze.md) with public-feed identifiers and native forecast hashes. Preserve pending actual starts and disposition. Do not grade the holdout.

- **Earlier adaptive totals.** [Compared four seasons and reviewed 218 historical boards](2026-12-29-nhl-adaptive-earlier.md). The fixed comparison favored adaptation after Week 7. The market comparison did not support promotion. [Seven evidence tables](../reproduction/nhl-2026-12-04/test_adaptive_earlier.py) track 344 excluded targets and 82 matching 6.5 totals.

- **Adaptive league distribution.** [Recovered the V1 weight and reproduced V2](2026-12-29-nhl-adaptive-v2.md). Late regular-season calibration improved, playoff loss worsened and market coverage after activation was 13 games. [Four tables checked](../reproduction/nhl-2026-12-04/test_adaptive_v2.py). No authorized changes.

- **October 7 V2 historical authority.** [Matched the previous-season calculation across 1,398 games](2026-12-29-nhl-original-v2-totals.md) and reproduced all eight historical challenger comparisons. Separate empirical champion and price-model push fields. Four new [ledger checks](../reproduction/nhl-2026-12-04/test_original_v2_totals.py). No prospective admissions.

- **Training and original holdout.** [All 59 priced 2025 V2 games entered later Day-0 training](2026-12-29-nhl-day0-totals-attribution.md). Three share the original champion target and both prices with the selected archive. Timing unverified. Five supplemental tables with [reproduction checks](../reproduction/nhl-2026-12-04/test_day0_totals_attribution.py).

- **Earlier November evidence.** [Two pregame captures and 23 games](2026-12-29-nhl-earlier-november.md). Conditional totals loss differed by .00021. The five new tables have separate [hash and calculation checks](../reproduction/nhl-2026-12-04/test_earlier_november.py). No new issued pair or authority change.

- **Matched Day-0 reconstruction.** [Day-0 had lower loss on each market in 20 November games](2026-12-29-nhl-direct-day0.md). Three dates and known results limit interpretation. Nineteen games overlap the 26-game archived benchmark. The [November manifest](../results/2026-12-29-nhl-package-v3-november-pins.json) extends the earlier 22 checks to 75 distinct CSVs. No change to authority or prospective counts.

- **Direct V15 evidence.** [Verified complete responses, three workbooks and 40 V15 side probabilities](2026-12-29-nhl-direct-v15.md). The market outperformed V15 on 20 historical games. They cover only three dates and have no proven paired model issue times. [Matched Day-0 protocol](2026-12-29-nhl-direct-day0-protocol.md).

- **Archived moneyline comparison.** [Reproduced the original 26 games and verified the Week 8 feature cutoff](2026-12-29-nhl-november-benchmark.md). PuckCast's saved receipt hashes cover the fixture boards. On the separate 19-game market comparison, Day-0 leads by game and Bovada by date. No change to probabilities or enrollment.

- **November 19 recovery.** [Verified two saved copies and all 72 derived sides](2026-12-29-nhl-nov19-recovery.md). The original V15 rows are unscored and the later replay reproduces 24 sides. The failed November 6 archive used the later prices in all three games. No new eligible pair or model decision.

- **V15 reconstruction.** [Matched the November 6 morning forecast displays, November 22 V15 distributions and 372 prior games](2026-12-29-nhl-nov22-parity.md). Using only the later prices as a separate control reproduces the earlier 0.20-0.94 point discrepancies. Keep the morning feed and unrounded generation unverified. No native pairs added.

- **Day-0 totals and push risk.** [Verified November score files and compared 163 prior-season refits at archived thresholds](2026-12-29-nhl-integer-totals-results.md). The new NHL-DAY0-OU-PRIOR-SEASONS-v1 comparison is retrospective. Recovered November 11 score contents, with no new issued pairs. All seven tests were inconclusive. Keep Day-0 unchanged.

- **November 6-11 history.** [Matched 494 original links, identified 64 unique candidates and verified the November 7 retry response](2026-12-29-nhl-november-linkage.md). The morning probabilities carried to later prices and the unscored V15 rows add no historical pairs. Keep all 37 games out of prospective enrollment.

- **Gambling quote delivery.** [Verified a complete November 12 board and traced historical price matches across six other books](2026-12-29-nhl-book-identity.md). All 22 November 12 V15 fixture entries are unscored. Six of ten historical V3 moneyline price matches also matched other books. Preserve zero new enrollments.

- **Day-0 training exposure.** [Compared 792 two-sided observations to the original controls](2026-12-29-nhl-day0-overlap.md). The October 26 rollout used 204 of 218 games. The 14 others are unsuitable as a prospective test. Verified three more seasonal input summaries and excluded the Day-0 structural forecast as a replacement for the original game means.

- **Capture time and original training data.** [Reconciled all 326 contracts across 174 games with the Gambling master and compared 45 repeated contracts](2026-12-29-nhl-capture-sensitivity-results.md). The 2024-25 moneyline result on 21 games reversed with capture time. All three linked-group omissions eliminated the reversal. Keep the original price selection and forecast authority.

- **Original Bovada comparison.** [Three variants on 326 matched contracts](2026-12-29-nhl-anchor-market-results.md) produced no reliable gain over market. The holdout had already been inspected and only 6-8 linked groups per market qualified. See the [earlier capture protocol](2026-12-29-nhl-capture-sensitivity-protocol.md).

- **Seasonal calibration.** [Neither adjustment produced a reliable improvement](2026-12-29-nhl-anchor-season-results.md). [Shared captures](2026-12-29-nhl-edition-blocks.md) connect 27 historical game weeks into 24 groups across the full archive. All 326 comparisons cleared the additional timing screen. See the [fixed market comparison protocol](2026-12-29-nhl-anchor-market-protocol.md).

- **Original model build.** [Five annual fits and 18 archived summaries](2026-12-29-nhl-structural-anchor-results.md) reproduced. No reliable adjustment gain over the game forecasts. [All 2,353 original pre-2023 results](2026-12-29-nhl-publisher-orientation.md) agree with both clubs. The publisher's totals layout cannot establish missing prices. See the [seasonal intercept protocol](2026-12-29-nhl-anchor-season-protocol.md).

- **Post-selection calibration.** [326 matches against original Bovada prices](2026-12-29-nhl-structural-calibration-results.md) yielded no consistent gain. Confirmed the three Day-0 scoring registrations. Next [compare with the two archived baselines](2026-12-29-nhl-structural-anchor-protocol.md).

- **Forecast history.** [22 ambiguous rows and 13,604 forecast records](2026-12-29-nhl-workbook-formula-chronology.md) establish which records represent schema selection. [Mean-matched empirical distributions](2026-12-29-nhl-gs-empirical-mean-results.md) did not reliably improve on structural baselines. Next [compare the 326 post-selection contracts](2026-12-29-nhl-structural-calibration-protocol.md).

- **Distribution and market checks.** [Game-level variance accounted for most of the slate discrepancy](2026-12-29-nhl-gs-count-dependence-results.md). [An expanded 24-hour timing audit and 12 original workbook rows](2026-12-29-nhl-edition-24h-workbook.md) verified no additional forecast issuance. Compare [mean-matched empirical forecasts](2026-12-29-nhl-gs-empirical-mean-protocol.md) next.

- **Full Grand Salami distributions.** [Scored 456 dates without market lines](2026-12-29-nhl-gs-count-results.md). The tie adjustment slightly improved on Poisson. Empirical led on average with uncertain differences. Next [assess cross-game errors](2026-12-29-nhl-gs-count-dependence-protocol.md).

- **Matched seasonal totals and Grand Salami.** [163 eligible games and nine complete aggregate boards](2026-12-29-nhl-count-recency-market-results.md). All seasonal adjustments trailed the parent on game-level loss. Next compare [whole-slate distributions](2026-12-29-nhl-gs-count-protocol.md).

- **Seasonal results.** [The 60-day adjustment reduced mean bias](2026-12-29-nhl-count-recency-results.md) without a reliable gain in exact goal count log loss. Nine early observations would require future results. The [matched market protocol](2026-12-29-nhl-count-recency-market-protocol.md) retains all 163 previously eligible selected boards.

- **Seasonal calibration.** [Recency protocol](2026-12-29-nhl-count-recency-protocol.md) freezes three rate adjustments using past forecast errors before any new results.

- **Tie variants at Bovada lines.** [Matched comparison](2026-12-29-nhl-count-tie-market-results.md) found no reliable advantage on 156 decisive games across 19 calendar weeks. The original 2024-25 source split is 91 complete-date and 13 partial-date boards. The 90 eligible games remain unchanged.

- **Regulation ties.** [Two adjusted distributions](2026-12-29-nhl-count-tie-results.md) reduced exact goal count log loss by 0.06086 on the primary sample but underestimated regulation ties. The [Bovada comparison](2026-12-29-nhl-count-tie-market-protocol.md) will test whether the improvement carries over to actual posted lines.

- **Full-schedule goal counts.** [Reproduced 4,198 forecasts per method](2026-12-29-nhl-count-distribution-results.md) and checked 175 overlap games. Both methods overpredict six goals and underpredict seven in 2024 and 2025. The [tie adjustment protocol](2026-12-29-nhl-count-tie-protocol.md) preserves the mean and tests final-count calibration separately.

- **Structural totals.** [Season-forward results](2026-12-29-nhl-count-forward-results.md) on 156 decisive games in 19 calendar weeks give log loss of 0.69526 for market, 0.69601 expanding and 0.69791 prior-season. No reliable gain. [Full-schedule follow-up](2026-12-29-nhl-count-distribution-protocol.md) fixed before comparison.

- **V15 Count V6 training.** [All slopes and intercept reproduced](2026-12-29-nhl-v15-count-training.md) from season ends 2022 through 2025. Do not count 2025 as independent for this final binary. The 2,621-game seasonal candidate matches nine checks but fails to recover the archived forecast mean and variation. [Forward comparison protocol](2026-12-29-nhl-count-forward-protocol.md).

- **Seasonal totals.** [October 28 replay](2026-12-29-nhl-oct28-seasonal.md) matched all 40 forecasts and the original V15 Count vector. The prior 198 games matched the NHL records. Day-0 had lower Brier and log loss than T0, T1 and T4 through T6 on one slate. The trend input is seven training standard deviations above center. No promotion.

- **October training cohort.** [All three reported Brier differences reproduced](2026-12-29-nhl-october-kelly-cohort.md) from 42 paired game-market observations. Each ranking changes by date. Exclude all 14 games from independent validation of the posterior fitted to them. The V13 Kelly specification is verified but its approved implementation is missing.

- **PuckCast horizon correction.** [Separate the original preliminary December 29 forecasts from the newly frozen game-day edition](2026-12-29-nhl-puckcast-editions.md). All 11 changed. Comparing game-day forecasts on all 41 games gives 3.82 points mean absolute difference against MomentumNHL. Seven projected scores were missing from the visible cards despite having embedded values. Keep display-only grading separate.

- **External forecasts.** [December 19, 20, 21, 28 and 29](2026-12-29-nhl-momentum-editions.md) have 41 matched pregame games. All MomentumNHL editions report nhl-poisson-v2.2. The seven December 28 games carry publisher market inputs. Preserve the original display for grading and distinguish that date in any interpretation of market independence.

- **October delivery update.** [The pregame chat](2026-12-29-nhl-oct27-delivery.md) dates both the ten-game BetUS summary and a separate eleven-game comparison. All 66 displayed selections matched the preceding user message. No independent bookmaker receipt or new prospective admission. The October 29 posterior was described as experimental.

- **December 29 external forecasts.** [Both publishers now cover 11/11 games](2026-12-29-nhl-prospective-watch.md). MomentumNHL reports nhl-poisson-v2.2. Keep its original display and higher precision source values separate.

- **V13 input comparison.** [Thirteen historical dates](2026-12-29-nhl-gs-bovada-results.md) showed lower average loss for the pooled comparator than either input edition. Eight of 86 games changed bins. Only seven weeks represented.

- **Original model and Kelly evidence.** [Ten October 27, 2026 archived pairs](2026-12-29-nhl-oct27-authority.md) match the merged board and separate model outputs. The quoted source was BetUS with no independent timestamp. Zero new prospective records. Adjusted Kelly remains uncertified.

- **V13 margin errors.** [Checked 5,563 game pairs on 178 dates](2026-12-29-nhl-gs-dependence-results.md). All three intervals included zero. No bias or dependence adjustment. [Price-source sensitivity protocol](2026-12-29-nhl-gs-bovada-protocol.md)

- **V13 Grand Salami.** [Reconstructed the margin distribution on 178 dates](2026-12-29-nhl-gs-margin-results.md) and verified both clubs for every training and evaluation game. Ranked loss was 3.570 versus 3.621 pooled. All three adjusted p-values exceeded .40. Market timing remains unverified. [Bias and dependence protocol](2026-12-29-nhl-gs-dependence-protocol.md)

- **Moneyline source audit.** [Reproduced 2,622 choices](2026-12-29-nhl-ml-source-mix-results.md). Holding bookmaker shares fixed across both seasons did not restore the week 8 reversal in 2024-25. Only 33 choices were uniquely closest to the median. Next, [test V13 Grand Salami margins](2026-12-29-nhl-gs-margin-protocol.md) across the season.

- **2024-25 ML replication.** None of four pairings reproduced the week 8 reversal across 1,312 games. OffsetLinear recorded the lowest average loss in both phases. All eight paired intervals included zero. [Replication results](2026-12-29-nhl-ml-replication-results.md) · [Source selection audit protocol](2026-12-29-nhl-ml-source-mix-protocol.md)

- **Moneylines on identical games.** The no-vig market had the lowest full-season loss on 1,310 regular games in 2023-24. No reliable V3 versus Day-0 difference. [Results and book sensitivity](2026-12-29-nhl-common-ml-results.md) · [Historical replication protocol](2026-12-29-nhl-ml-replication-protocol.md)

- **Day-0 training history.** The expanded fit slightly lowered loss across all three markets. All three paired intervals included zero and the totals comparison changed direction without one disputed line. [Matched histories](2026-12-29-nhl-day0-training-window-results.md) · [Day-0 versus V3 protocol](2026-12-29-nhl-common-ml-protocol.md)

- **Day-0 season-forward results.** No reliable advantage in 2,622 ML, 12 PL or 67 decisive OU games across the two comparison seasons. The historical forecasts had ML sum errors and half-line push errors. [Replay and market-relative calibration](2026-12-29-nhl-day0-forward-results.md) · [Training window protocol](2026-12-29-nhl-day0-training-window-protocol.md)

- **Day-0 historical controls.** Matched 6,111 ML, 2,489 PL and 1,635 OU pairs. The 2025 master holdout overlaps full-fit training. Only the separate historical rolling folds support prior-season comparisons. [Source reconciliation](2026-12-29-nhl-day0-price-lineage.md) · [Evaluation protocol](2026-12-29-nhl-day0-forward-protocol.md)

- **Historical totals.** All 12 qualifying games matched the two archived forecasts without using test-season goals. Maximum absolute conditional Over error was 4.83e-11. Dated issuance remains unverified for all 12. [Replay and receipt search](2026-12-29-nhl-totals-receipt-replay.md)

- **Current strength transition v1.** Using the regularized current rating from opening day or phasing it in over 49 days gave no reliable improvement. Of 42 early boards, 27 passed the stricter team and league clocks for these alternatives. Frozen coverage is unchanged. [Protocol](2026-12-29-nhl-v3-strength-protocol.md) · [Comparison, attribution and quote timing](2026-12-29-nhl-v3-strength-transition.md)

- **V3 phase calibration.** OffsetLinear minus MarketAnchor log loss was +.002046 early, +.000399 later and −.007569 in the playoffs. All three intervals included zero. The playoff result persisted after removing individual series but remains exploratory. [Protocol](2026-12-29-nhl-v3-phase-protocol.md) · [Results and influence checks](2026-12-29-nhl-v3-phase-calibration.md)

- **Historical training sensitivity v1.** On the 1,398-game 2023–24 forward season, changing the 2020–21 week convention brought OffsetLinear within 0.000081 log loss of the market. No difference survived the 36-test adjustment. Same-date controls show that even an ordinary single-game removal can move boosted forecasts substantially. Retain archived weeks and flag the Net $ formula. [Protocol](2026-12-29-nhl-v3-training-protocol.md) · [Evidence and reproduction](2026-12-29-nhl-v3-training-sensitivity.md)

- **Training inputs.** Rebuilt 46 fields per game across 6,551 games. Preserve recorded weeks and flag the week linked to Net $ for independent review. Four October 6 shadow games match both prices and input clocks. No original forecast receipt was verified. [Source history, dates and group membership](2026-12-29-nhl-v3-history-inputs.md)

- **Historical V3 moneyline.** All eight historical models reproduced across 5,596 forecasts each. [Complete replay and input timing](2026-12-29-nhl-v3-full-replay.md) · [Training reconstruction](2026-12-29-nhl-v3-offset-replay.md). None of seven challengers reliably improved on the market in 2023–24. Only 10/217 pairs matched both verified Bovada prices. [Original source roles, replay and validation](2026-12-29-nhl-v3-ml-validation.md)

- **Individual games.** All 32 prior-season strength ratings reproduced from 1,312 games. Five pregame Day-0 OU V1/V15 Conditional Count V6 pairs are verified for the fixed window through January 17. Keep native outcomes sealed until closeout. At the latest documented December 29 slate check, all 11 PuckCast moneylines were frozen and native enrollment was 0/11. Continue checking before the first December 29 starts at 6 p.m. Central. [Strength replay](2026-12-29-nhl-early-season-srs-replay.md) · [Study protocol](2026-12-20-nhl-prospective-ordered-totals.md) · [Enrollment evidence](2026-12-29-nhl-prospective-watch.md)
- **Grand Salami.** Direct aggregate quote coverage remains sparse. The closest totals method changed by season on eight direct totals. Preserve the direct-price and constituent-line cohorts separately and verify settlement rules before assigning aggregate tiers. [Direct-cohort evaluation](2026-12-22-nhl-grand-salami-direct-cohorts.md)
- **Adjusted Kelly.** The recovered V13 objective documents the method. Certifying sizing still requires calibrated uncertainty, dependence and prospective portfolio validation. Historical hypothetical results provide no cash P&L. [Method recovery](2026-12-06-nhl-adjusted-kelly-method-recovery.md)

The [input manifest](../results/2026-12-29-nhl-package-v3-ledger-pins.json) pins eight historical ledger files by SHA-256 and row count. Immediate priorities are pregame enrollment and recovery of independently dated registry or forecast artifacts. Model promotion, sizing certification and production changes were not authorized by this review.

For historical model builds and comparisons, consult the [original training conversations and verified master](2026-12-29-nhl-original-training-sources.md) and carry the original holdout labels through each join.
