# NHL model research plan and progress

**December 29, 2026 · [Research PR #80](https://github.com/jbergmann56/sports-betting/pull/80)**

**December 29, 2:55 a.m. Central · Historical totals.** [Neither training window reliably beat Bovada](2026-12-29-nhl-count-forward-results.md) over 156 decisive games and 19 weeks. The expanding fit had lower error than the prior-season fit. Both predicted about 16% pushes on whole-number lines versus 7 of 73 observed. No promotion.

**Latest prospective check · December 29, 2:48:52 a.m. Central.** All 11 December 29 games remain pregame. Frozen PuckCast and [MomentumNHL](../reproduction/nhl-2026-12-04/momentum_dec29_pregame.csv) probabilities cover 11/11 games each. The publishers favor different teams only in Dallas at Ottawa. Native totals coverage remains 0/11 for December 29 and five verified pairs overall. First starts are **6 p.m. Central December 29**. [Latest checks and ledger](2026-12-29-nhl-prospective-watch.md).

**Previous night · December 27–28, 10 p.m.–6 a.m. Central.** No completed analysis was verified on PR #80 during this window. The earlier watch had expired. The December 26 closeout below was completed during the daytime on December 28.

**Night to date · December 28–29.**

- **Historical totals.** [Verified 175 of 218 boards for the two structural fits](2026-12-29-nhl-count-forward-results.md). Excluded 43 with pending results. Fixed the [full-schedule calibration protocol](2026-12-29-nhl-count-distribution-protocol.md).
- **V15 training.** [Verified the Count V6 fit](2026-12-29-nhl-v15-count-training.md). The archive classifies 3,826 of 5,599 totals inputs as inferred. Fixed the [forward structural comparison](2026-12-29-nhl-count-forward-protocol.md) with verified Bovada evaluation boards.
- **Seasonal calibration.** [Matched 198 prior results and all 40 forecast vectors](2026-12-29-nhl-oct28-seasonal.md). The trend models extrapolate well beyond their two training years. No model promotion.
- **Adjusted Kelly.** [Verified the original V13 requirements and the 14-game training cohort](2026-12-29-nhl-october-kelly-cohort.md). The V15 totals Brier advantage falls from 0.0232 to 0.0029 with equal weight per date. No sizing decision.
- **PuckCast.** [Verified 41 game-day and 11 preliminary forecasts](2026-12-29-nhl-puckcast-editions.md). The two publishers differed by 3.82 points on average using game-day coverage. Four of the five earlier slates were game-day editions. December 29 was preliminary.
- **External comparisons.** [Verified all five MomentumNHL editions](2026-12-29-nhl-momentum-editions.md) against the first paired PuckCast records. Favorites agreed in 38/41 games. Excluded five later revisions.
- **Original delivery.** [Dated the BetUS summary and revised October 27 comparison](2026-12-29-nhl-oct27-delivery.md). Established the October 29 posterior training window from the archived report. [Captured 11 MomentumNHL probability and goal pairs](2026-12-29-nhl-prospective-watch.md) and checked the published model version.
- **Input sources.** [Checked 66 aggregate distributions](2026-12-29-nhl-gs-bovada-results.md) by exact arithmetic. [Reconciled 12 original source hashes](2026-12-29-nhl-oct27-authority.md) for October 27. The V15 source explicitly blocked seven sides for missing calibrated posterior estimates. No new enrollments.
- **Market timing.** [Verified 4,198 games against both clubs](2026-12-29-nhl-club-clock.md) and isolated one date where the original selection mixed captures. [Checked 5,563 game pairs](2026-12-29-nhl-gs-dependence-results.md). No reliable shared error. Set the [V13 price-source comparison](2026-12-29-nhl-gs-bovada-protocol.md).
- **Grand Salami.** [Checked 3,936 games against both clubs](2026-12-29-nhl-gs-margin-results.md). Reconstructed 178 distributions and checked the scores independently. Set the [bias and dependence tests](2026-12-29-nhl-gs-dependence-protocol.md).
- **Bookmaker selection.** [Verified 15,714 source observations](2026-12-29-nhl-ml-source-mix-results.md). Only 33 games had one closest book. Set the [Grand Salami distribution protocol](2026-12-29-nhl-gs-margin-protocol.md) for 178 regular-season dates.
- **Replication.** [Checked 1,312 games and 140 exclusions](2026-12-29-nhl-ml-replication-results.md). Removing 474 DraftKings selections restored the pattern on the remaining games. Set the [source audit](2026-12-29-nhl-ml-source-mix-protocol.md) to separate selection mix from within-book differences.
- **Moneylines.** [Compared V3 with both Day-0 research histories](2026-12-29-nhl-common-ml-results.md) across 28 calendar weeks. Set the [separate historical replication protocol](2026-12-29-nhl-ml-replication-protocol.md).
- **Training history.** [Reproduced 44 shorter-window fits and 5,412 forecasts](2026-12-29-nhl-day0-training-window-results.md) and matched both histories on identical markets. Set the [common moneyline protocol](2026-12-29-nhl-common-ml-protocol.md).
- **Validation.** [Compared three Day-0 markets](2026-12-29-nhl-day0-forward-results.md) across rolling seasons and set the [training window comparison](2026-12-29-nhl-day0-training-window-protocol.md).
- **Day-0.** [Traced 10,235 two-sided markets](2026-12-29-nhl-day0-price-lineage.md) to three historical editions and fixed the [season-forward evaluation protocol](2026-12-29-nhl-day0-forward-protocol.md).
- **Totals.** [Rebuilt 12 historical forecasts](2026-12-29-nhl-totals-receipt-replay.md) and verified the training fallback for Utah at the Islanders. Zero dated receipts recovered.
- **Historical prices.** [Verified 264 snapshots across 218 games](2026-12-29-nhl-alternate-bovada-editions.md) from 39 responses. Confirmed 20 matches directly in the original workbook. The previously selected 218 boards are unchanged.
- **Strength.** [Tested two ways to introduce current ratings](2026-12-29-nhl-v3-strength-transition.md) and checked 42 official end times. Of 42 early boards, 27 cleared both timing screens for the new methods.
- **Calibration.** [Compared three season phases](2026-12-29-nhl-v3-phase-calibration.md) across 1,398 games and checked how individual books, weeks, playoff teams and series affected the results.
- **Training.** [Tested four changes](2026-12-29-nhl-v3-training-sensitivity.md) and eight same-date controls. Rebuilt pregame strength, rest and rolling form from the schedule. Traced all 2,654 workbook week entries. Reproduced all eight V3 moneyline paths and checked all seven challengers against the market.
- **Source checks.** Compared all 16 October target games with publisher cards. Traced 5,799 market entries to 2,133 original worksheet rows. All had blank time fields.
- **Replays.** Reproduced 8,396 structural and 650 price-specific ML/PL forecasts, then verified the later book selections. Reproduced 360 price-specific forecasts and isolated one mixed-source training row in the later master. Verified the three-season structural totals replay and isolated 14 matches that only clear the structural totals screen. Replayed the original strength inputs and checked 105 official game end times.
- **Coverage.** Verified 1,308 bookmaker sides across 218 games, reconciled 654 structural forecast contracts, traced four exact-price workbook candidates and reproduced all 32 early-season strength ratings. Dated chat evidence identifies the October 6 registry as the earlier challenger release. The v0.1 dispatch and pre-quote forecast issuance remain open. [Market boards](2026-12-29-nhl-selected-game-boards.md) · [Contract reconciliation](2026-12-29-nhl-five-excluded-date-contracts.md) · [Delivery audit](2026-12-29-nhl-four-workbook-delivery-leads.md) · [Strength replay](2026-12-29-nhl-early-season-srs-replay.md) · [Registry chronology](2026-12-29-nhl-october-registry-delivery.md).

**Next checkpoint.** Capture Day-0 and V15 on matching totals before upcoming starts within the January 17 validation window. Check full-schedule probabilities of six and seven goals against official results. Seek the original historical seasonal goal forecasts. Continue looking for the original October 29 posterior files. The v0.1 replay stays blocked.

| Workstream | Progress | Next step |
|---|---|---|
| Historical results and prices | Audited 1,086 missing fields across 1,009 pre-2023 games. Recovered 30 complete market dates covering 168 games and 504 two-sided ML/PL/OU markets across 2022–25. | Fill original gaps only when the source identifies the exact field and quote. |
| Individual game models | All eight historical V3 ML paths reproduced. The week 8 change in ML ranking did not repeat in 2024-25. Five verified pairs, all on Dec 21. The Dec 26 closeout added zero across 11 games. This includes the four requested games. Day-0 beat Week 8 on all five puck-line forecasts. MomentumNHL had the lowest mean moneyline Brier error that date. | Enroll additional dates. Evaluate V15 versus Day-0 after the Jan 17 window closes. Continue season weighting, recency and external comparisons on verified data. |
| Grand Salami | Reconciled ten V14 example slates against 75 official finals. On eight archived direct totals the model closest to market differed by season. V13 margin scores and the three bias and dependence tests on 178 dates were inconclusive. Pooled had lower error on the 13 dates with complete Bovada captures. | Verify aggregate settlement rules and test spread, ML and totals distributions on independent dates. |
| Frozen registry and segment discovery | **Blocked.** The original dated v0.1 definitions and dispatch order are missing. On 23 complete dates passing both timing screens, 256 historical contracts match the structural target, but forecast issuance at the quote remains unverified. | Recover original rules and eligible forecasts, replay unchanged, then run Champion-independent discovery with chronological holdout, calibration against market, game/date clustering and multiple-testing controls. Assign A/B+/B/Lean/Pass research tiers only after validation. |
| Adjusted Kelly | V13 describes the joint method. The October 26 authority defers sizing. The October 29 report describes an uncertified prototype. Original uncertainty inputs, dependence assumptions and a numerical reference solution remain unverified. | Recover and replay the approved method, then test out-of-sample log growth and drawdowns before sizing certification. |
| Release governance | Frozen releases and original authorizations preserved. No promotion or production change. | Version any statistical modification separately and hand off only after chronological validation and approval. |

**Historical comparisons and training.** Start with the [original training sources](2026-12-29-nhl-original-training-sources.md), including Cleanup NHL Dataset Modeling and Continue NHL Model Progress in Gambling, plus the archived NHL Model conversation. Verify the cited files, editions, cutoffs and original test groups before comparing results.

## Supporting analyses

**December 29, 2:47 a.m. Central · V15 training reconstruction.** [Reproduced all 13 fitted parameters](2026-12-29-nhl-v15-count-training.md) from 5,599 games. The final binary includes the 1,398 rows labeled holdout_2025. A separate 2,621-game candidate matches the seasonal training summaries except for the input goal forecasts.

**December 29, 2:39 a.m. Central · Seasonal totals.** [Reproduced 40 forecast rows](2026-12-29-nhl-oct28-seasonal.md). T0 matched V15 within 1e-12. Day-0 had the lowest loss on this four-game slate. All four adjustments improved on V15 only in Calgary at Edmonton.

**December 29, 2:32 a.m. Central · Kelly training evidence.** [Reproduced all three Brier comparisons](2026-12-29-nhl-october-kelly-cohort.md) on October 27 and 28. Every ranking reversed between dates. The 14 games were used to fit the experimental posterior. The solver and independent validation remain unverified.

**December 29, 2:25 a.m. Central · PuckCast game-day update.** [All 11 preliminary forecasts changed](2026-12-29-nhl-puckcast-editions.md) by an average of 4.11 percentage points in absolute terms. Favorites stayed the same. The original edition remains primary. Seven of 41 game-day cards omitted projected scores. The saved data contain all seven.

**December 29, 2:18 a.m. Central · External forecast audit.** [Verified 41 pregame forecasts across five dates](2026-12-29-nhl-momentum-editions.md). All report the same MomentumNHL version. Only December 28 includes explicit market inputs, with an average shift of 4.62 percentage points from the unadjusted forecasts. Keep those seven games separate when assessing market independence.

**December 29, 2:10 a.m. Central · Pregame delivery and external forecasts.** [Verified the pregame October 27 comparison](2026-12-29-nhl-oct27-delivery.md). All 66 displayed terms matched the preceding message. Original bookmaker clocks are unverified. The October 29 Kelly prototype used 14 games for fitting according to the chat. Its original files and approval remain unverified.

**December 29, 1:59 a.m. Central · V13 and original Day-0 evidence.** [Eight of 86 games changed probability bins](2026-12-29-nhl-gs-bovada-results.md) using Bovada inputs. The pooled baseline had the lowest loss on all three measures across these 13 dates. Seven weeks are too few for a promotion decision. [Ten October 27 pairs](2026-12-29-nhl-oct27-authority.md) have no independent quote clock or verified joint delivery.

**December 29, 1:47 a.m. Central · Historical market coverage and V13.** [Thirty dates had complete Bovada responses](2026-12-29-nhl-club-clock.md) before the first scheduled game. Thirteen regular dates with 86 games fall after V13 training. The [home margin bias estimate](2026-12-29-nhl-gs-dependence-results.md) was +0.74 goals per date, with a 95% interval from -0.18 to +1.66. No adjustment.

**December 29, 1:38 a.m. Central · Grand Salami margin test.** [V13 averaged lower error on all three scores](2026-12-29-nhl-gs-margin-results.md) across 178 historical dates. All 95% intervals included zero. V13 predicted 55.69% home wins against 60.67% observed. Keep current authority.

**December 29, 1:29 a.m. Central · Moneyline source audit.** [All 2,622 historical selections matched](2026-12-29-nhl-ml-source-mix-results.md). Fixing each bookmaker's share across both seasons preserved the week 8 reversal in four of four 2023-24 comparisons and zero of four in 2024-25. Keep existing probability authority.

**December 29, 1:21 a.m. Central · Historical test season.** [None of four 2024-25 comparisons](2026-12-29-nhl-ml-replication-results.md) repeated the switch in relative performance after week 7. OffsetLinear had the lowest average error in both phases. All eight confidence intervals included zero. Keep current model authority.

**December 29, 1:15 a.m. Central · Moneyline comparison.** [Matched all 1,310 eligible regular games](2026-12-29-nhl-common-ml-results.md) from 2023-24. The market had the lowest full-season error. Day-0 led V3 in weeks 1-7 and V3 led later. The order depended on which bookmakers were included. No reliable full-season difference or model change.

**December 29, 1:09 a.m. Central · Day-0 training history.** [Compared two archived training windows](2026-12-29-nhl-day0-training-window-results.md) on 2,622 games. Adding two seasons slightly lowered average loss across all three markets, with no reliable improvement. Removing one disputed total reversed the totals comparison. Both ML fits trailed the market. Keep current training and probability authority unchanged.

**December 29, 1:03 a.m. Central · Day-0 validation.** [Reproduced 66 fits and 9,236 forecasts](2026-12-29-nhl-day0-forward-results.md). No market showed a reliable improvement after adjustment for three comparisons. Moneyline slightly trailed the market over 2,622 games. Puck line and totals covered just two and four weeks. Historical probability checks found inconsistent ML sums and impossible push probabilities on half-goal lines. No promotion.

**December 29, 12:56 a.m. Central · Day-0 training.** [Verified all 20,470 price records](2026-12-29-nhl-day0-price-lineage.md). Changing the moneyline source changed the puck-line group in 14 of 313 comparable games. All 13 totals from 2023-24 came from a single day. The later Day-0 fit includes the earlier 2024-25 holdout. Use separate season-forward forecasts for historical evaluation.

**December 29, 12:46 a.m. Central · Historical totals.** Reproduced all 12 timing-qualified forecasts without 2024-25 scores. The eight new games have 16 matching workbook prices but no dated delivery. None qualifies for prospective evaluation. [Replay, fallback and receipt search](2026-12-29-nhl-totals-receipt-replay.md)

**December 29, 12:35 a.m. Central · Historical Bovada prices.** Added 32 earlier snapshots for 25 covered games. Exact matches to original workbook totals and both prices rose from 10 to 20 games across all snapshots. Twelve clear the timing screen, up from four. None has a verified forecast receipt. [Evidence and eight new leads](2026-12-29-nhl-alternate-bovada-editions.md)

**December 29, 12:22 a.m. Central · Prior and current strength.** Neither earlier transition reliably improved forecasts. Refitting explained almost all of the small annual gain for OffsetLinear. Keep the original Week 8 switch. [Results and timing audit](2026-12-29-nhl-v3-strength-transition.md)

**December 29, 12:14 a.m. Central · Moneyline calibration.** OffsetLinear trailed the market in both regular-season phases. It had lower loss in 11 of 15 playoff series, but the 88-game comparison remains inconclusive. No change to model authority. [Phase results and uncertainty](2026-12-29-nhl-v3-phase-calibration.md)

**December 29, 12:06 a.m. Central · Training sensitivity.** Across 1,398 historical games, no change reliably beat the paired market after 36 comparisons. Removing the flagged Winnipeg game moved boosted forecasts about as much as removing other games that day. Keep the original weeks for replay. [Results and controls](2026-12-29-nhl-v3-training-sensitivity.md)

**December 28, 11:59 p.m. Central · Training history.** Matched 301,346 recorded fields across 6,551 games. Using elapsed week alone would change the strength source on 370 games and reverse the higher-rated team in 88. One workbook week depends on a Net $ cell. Four exact-price matches meet the October 6 shadow description and timing screens. All lack forecast receipts. [Feature and source audit](2026-12-29-nhl-v3-history-inputs.md)

**December 28, 11:49 p.m. Central · All eight historical V3 moneyline models reproduced.** Matched 44,768 archived probabilities across 5,596 games. Rounded input columns caused 8,269 boosted forecasts to miss tolerance. Eight exact-price games cleared both timing screens. None had verified forecast issuance. [Full results and clock checks](2026-12-29-nhl-v3-full-replay.md)

**December 28, 11:40 p.m. Central · V3 training replay.** Recovered the exact schedule and reproduced four more paths, including OffsetLinear. Six of eight V3 models now match the archived forecasts. Both boosted models and the original executable remain unverified. No production change. [Training chronology and results](2026-12-29-nhl-v3-offset-replay.md)

**December 28, 11:30 p.m. Central · V3 moneyline validation.** Reproduced MarketAnchor and SegmentChampion on 5,596 games each. On 1,398 forward validation games, no challenger reliably beat the market. BaseStructural had higher log loss after adjustment across seven comparisons. Only ten of 217 paired forecasts matched both Bovada prices. [Results and uncertainty](2026-12-29-nhl-v3-ml-validation.md)

**December 28, 11:20 p.m. Central · October market checks.** Located 16 independent publisher previews. Twelve workbook puck lines agreed on direction, zero on both prices. The moneyline formula reversed the handicap in four of 218 independently verified games. No new bookmaker board qualified. [Comparison and evidence](2026-12-29-nhl-october-market-checks.md)

**December 28, 11:13 p.m. Central · Original workbook.** Eleven of twelve 2024–25 price-specific puck lines came from moneyline formulas. Chicago–Calgary also copied both prices from moneyline cells. The retained bookmaker ledger covers none of these twelve games. Independent price and timing evidence is still needed. [Source audit and exceptions](2026-12-29-nhl-workbook-market-origins.md)

**December 28, 11:08 p.m. Central · Moneyline and puck line.** All 9,046 archived forecasts reproduced. The later master changed the prices on 317 original ML games. The archived six-book selection reproduced on 4,197 games, with 818 choices sensitive to rounding in ties. Both original price paths lack 2023–24 validation rows. [Training comparison and replay](2026-12-29-nhl-ml-pl-editions-replay.md)

**December 28, 11:01 p.m. Central · Price-specific totals.** All 360 archived conditional Over and push probabilities reproduced. Four of ten exact price matches pass team timing, and all four lack dated forecast receipts. The original archive has zero paired totals in 2023–24. Keep the mixed-source Seattle–Vegas repair out of training. [Results and sources](2026-12-29-nhl-price-totals-replay.md)

**December 28, 10:55 p.m. Central · Structural totals.** All 4,198 historical Over 6.5 probabilities reproduced without league strength. For the structural model alone, 78 totals pass the team timing screen. For comparison with both challengers, 64 also pass league timing. That gives 357 structural candidates and 343 shared candidates across markets. Original issuance remains unverified. [Model replay and evidence](2026-12-29-nhl-structural-totals-replay.md)

**December 28, 10:50 p.m. Central · League-wide timing.** The original strength calculation included unfinished league games on 31 additional boards. After both checks, 343 of 409 previously matched contracts remain candidates (175 ML, 104 PL, 64 OU). Of 30 complete dates, 23 clear both checks across every game. Forecast issuance is still unverified. [Results, timing evidence and replay](2026-12-29-nhl-league-srs-clock.md) · [Research roadmap](../ROADMAP.md)

**December 28, 10:43 p.m. Central · Original training population.** Verified the moneyline master linked by the Gambling data-cleanup chat. All 218 selected Bovada games match the original master by NHL ID, ordered teams and date. Of those, 114 carry the development label and 104 the original 2025 holdout label. Preserve these roles in historical comparisons. [Sources, counts and reproduction](2026-12-29-nhl-original-training-sources.md).

**December 28, 10:40 p.m. Central · Historical market calibration.** On 218 selected Bovada boards, median two-sided overround was 3.96% on moneylines, 3.93% on puck lines and 4.66% on totals. Of 218 totals, 91 were at integer lines where an exact total can push. A proportional no-vig comparison there estimates the over/under split conditional on a decision. Comparing an unconditional model win probability requires its push probability as well. [Reproducible market check](../reproduction/nhl-2026-12-04/test_selected_market_baseline.py).

**Method and limits.** Paired sides within each game and market using the same capture, retained response and bookmaker market ID. Converted American odds to implied probability and measured their sum minus one. Observed ranges were 3.37–5.08% ML, 3.37–4.76% PL and 3.72–4.76% OU. These are descriptive ranges over the available historical games. Outcomes, model scores and prospective enrollment were outside this calculation. Source is selected_game_boards.csv at 5e169a0. Night-to-date work now includes this baseline audit alongside the ledger verification below. Next pregame deadline and release gates are listed below.

**December 28 overnight · Evidence package.** Published the consolidated v3 evidence package and verified eight underlying ledger hashes and counts. [Current research package](nhl-plan-a-research-package-v3.md).

**Historical market ledger.** One six-sided bookmaker board is available for each of 218 games. All 1,308 sides were replayed against 35 raw responses. The ledger preserves separate complete-date and per-game cutoffs. [Data and reproduction](2026-12-29-nhl-selected-game-boards.md).

**Registry recovery.** A dated October 6 delivery identifies the 12-row challenger registry more than 12 hours before the October 7 composite proposal. The full v0.1 dispatch remains missing. [Delivery chronology](2026-12-29-nhl-october-registry-delivery.md).

**Historical initialization.** All 32 early-season team strength ratings reproduce from 1,312 prior-season games. Across 628 team/game observations the largest discrepancy was below 0.000000001 goals. The four price-match candidates still lack issuance receipts. [Replay and ledger](2026-12-29-nhl-early-season-srs-replay.md).

**December 26 closeout.** All 11 games are final. No native pregame pair was verified for this date. PuckCast favored the winner in 8/11 games. Mean home-win Brier was 0.22071 versus 0.25000 for a fixed 50% forecast. Mean natural log loss was 0.63197 versus 0.69315. [Run analysis and per-game evidence](2026-12-28-nhl-dec26-forecast-review.md)

**Latest source check:** Local SQLite contains seven V11 research registrations beyond the shared snapshot. They cover Dec 14–18 and include superseded editions. They added zero verified Dec 22/26 Day-0/V15 pairs. The next V11 audit is to establish which editions were delivered before play.

[Current research package v3](nhl-plan-a-research-package-v3.md) · [Prospective enrollment](2026-12-26-nhl-prospective-enrollment.md) · [Latest SQLite audit](2026-12-26-nhl-local-run-registrations.md) · [Five-game model comparison](2026-12-22-nhl-five-game-influence.md)
V11 follow-up: seven registrations contain eleven verified execution receipts, including eight successful offline runs and three failures. Exact delivery times remain unverified. [Receipt chronology](2026-12-26-nhl-v11-native-receipt-chronology.md)
The Dec 22 morning delivery requested fresh prices. Its timestamp verifies a pregame status message, with zero forecast pairs attached. [Delivery evidence](2026-12-26-nhl-morning-delivery-evidence.md)
The eight completed V11 attempts reduce to seven distinct forecast file pairs. December 14 duplicates can be counted once; the December 16–17 refreshes changed model probabilities. [Edition comparison](2026-12-26-nhl-v11-output-identities.md)
Across 35 retrospectively matched Dec 14–18 games, V15 averaged .25025 versus Day-0 .24748 on ordered totals error. The date-block interval for the difference crosses zero. [Five-date comparison](2026-12-26-nhl-v11-retrospective-totals.md)
On 11 games with the same total before and after refresh, edition choice preserved the Day-0/V15 ordering on both dates. The ordering differed between dates. [Refresh sensitivity](2026-12-26-nhl-v11-same-line-revisions.md)
Across all 65 retrospective games on nine consecutive dates, V15 minus Day-0 ordered score averaged −.00299; the date-resampling interval crosses zero. [Pooled assessment](2026-12-26-nhl-nine-date-totals.md)
Week 8 versus Day-0 on the five recovered dates favored Day-0 on ML/PL and Week 8 on totals. All three date-block intervals include zero. [Three-market comparison](2026-12-26-nhl-week8-three-market-loss.md)
The expanded local SQLite search verified 411 NHL-linked source files, including 361 registered after the shared snapshot cutoff. None contained the three searched registry identifiers. [Catalog evidence](2026-12-26-nhl-live-catalog-registry-search.md)
Whole-goal totals on Dec 14–18 produced one push in 14 games. Day-0 expected 1.44 and V15 expected 2.22. [Push calibration](2026-12-26-nhl-native-push-calibration.md)
December 26 external ML: all 11 PuckCast probabilities captured and matched to official pregame IDs at 06:17 UTC. Graded December 28. [Results](2026-12-28-nhl-dec26-forecast-review.md). [Frozen ledger](2026-12-26-nhl-puckcast-pregame-enrollment.md)
Across the 22 games with four matched ML forecasts on Dec 19–21, MomentumNHL had the lowest mean Brier (.23768). Dec 26 MomentumNHL had not yet published its slate at 06:18 UTC. [Comparison and source check](2026-12-26-nhl-three-date-external-ml.md)
The final two NHL-linked SQLite sources match known archive members byte for byte. The original-marker search now covers all 413 selected source identities. [Complete catalog scope](2026-12-26-nhl-complete-catalog-marker-scope.md)
