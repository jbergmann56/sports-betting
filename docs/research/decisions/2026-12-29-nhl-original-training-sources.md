# Original NHL training sources and historical comparison cohorts

For each historical comparison or initial model-build investigation, consult the Gambling project conversations and cited artifacts. Record the conversation, edition, training cutoff, original development/holdout role, market and bookmaker. Verify quantitative claims against the underlying files. Preserve separate records for subsequent rebuilds. A holdout inspected in the original research is a historical validation cohort in a later study.

| Conversation located | What to recover from it |
|---|---|
| [Cleanup NHL Dataset Modeling](https://chatgpt.com/c/6ac3c3ed-89fc-83ea-9ed1-6499f435de94), Gambling project | Physical-game master, direct moneyline reconstruction, field QA, validation roles and original market sources. This is the closest located title to “NHL Data Clean.” |
| [Continue NHL Model Progress](https://chatgpt.com/c/6ac676b4-1c2c-83e9-a231-0e371361862f), Gambling project | Historical audit handoff, prospective feature construction, chronological validation and separate ML/OU/PL workstreams. |
| [NHL Model](https://chatgpt.com/c/6ada20ea-b618-83ea-8368-8467abee1f54), archived | Original analysis and later recovery claims, including V14 Grand Salami bucket statistics and aggregate SRS comparisons. The catalog lists this exact-title chat under a different project ID. Trace the dated file and release for each claim. |

## December 28 overnight cross-check

At base 6d40369, opened the three conversations above and inspected the recovered Gambling/outputs/NHL_RESEARCH_20261205_RECOVERED/NHL_ML_DIRECT_RECONSTRUCTION_PACKAGE_V3.zip. ZIP SHA-256 508bde322897706e25da16e6ccc4f13c4c863caa06382a3cee9e6be10ac65bd2. Its NHL_HISTORICAL_MARKET_MASTER_ML_DIRECT_V3.csv has SHA-256 17573bed423f4f428ce4603d868b370572abb1c9777f80c5bf8defa5f160b8a8.

Group unique game_id by validation_role and ml_eligible. There are 5,153 development games, including 5,147 eligible, and 1,398 original holdout games, all eligible. Both ML fields are populated in 6,545 of 6,551 rows. Six development games remain ineligible. The cleanup chat identifies SportsbookReview across six books as its direct repair source. Eligibility and the archive's selection method alone do not establish a timed Bovada quote.

Join the selected_game_boards.csv game IDs to the master one-to-one after collapsing six sides per game. Verify away_abbr, home_abbr and date against away, home and league_date. All 218 matched on all four keys. The resulting 114 development and 104 holdout games must retain their original labels. This deterministic coverage check uses no results or model fit. It supplies no new v0.1 dispatch or issued forecasts. Next use the original fold and feature definitions when comparing model builds.

## October 27-29 forecast delivery and posterior fitting

Also consult [Gambling Model overview](https://chatgpt.com/c/6adfd6ea-a168-83ea-97ca-49b504cbeaa4), especially the [dated comparison and Kelly record](2026-12-29-nhl-oct27-delivery.md). Keep October 26 BetUS, October 27 morning, revised and later user messages separate. The 14 October 27-28 games described as posterior training data cannot serve as independent tests of that fitted prototype. Do not reinterpret message times as bookmaker receipt times or a research report as model authorization.

## Recovered comparison sample

[October 27 and 28 paired scores](2026-12-29-nhl-october-kelly-cohort.md) reproduce the October 29 report to four decimal places. The [42 rows](../reproduction/nhl-2026-12-04/october_cohort_games.csv) identify all 14 physical game IDs for exclusion from independent testing of the October 29 experimental posterior. The 10-game October 27 cohort omits Buffalo at San Jose. The October 28 joint rows were linked by unique ordered teams because the original game IDs were blank. Original quote times remain unverified. The 40 seasonal forecasts are separate.

## Seasonal totals estimation and forecast dates

The [October 28 seasonal archive](2026-12-29-nhl-oct28-seasonal.md) stores fitted parameters and a pregame forecast file. The two training labels are 2023 and 2024. Preserve 2025 as previously inspected for T5 and T6. Use the season ending year, 2027 for the October 2026 slate. The 198 games through October 27 are inputs to current form, separate from coefficient estimation. The [Gambling Model overview](https://chatgpt.com/c/6adfd6ea-a168-83ea-97ca-49b504cbeaa4) reports the five pregame means in message 7b135cd6 and historical results in 33458362. Only the former were numerically verified here.

## V15 Count V6 and seasonal calibration populations

The [reconstruction](2026-12-29-nhl-v15-count-training.md) and [physical IDs](../reproduction/nhl-2026-12-04/count_v6_fit_membership.csv) separate three populations. The V13 master has 6,551 games. Its 5,599 games ending 2022 through 2025 reproduce the final V15 Count V6 parameters, including 1,398 labeled holdout_2025. Maintain the original label but exclude those games from independent tests of that binary. A 2,621-game subset of the enriched regular-season master matches seasonal training checks. It lacks the verified per-game means used to estimate the seasonal parameters. Do not assume the final V15 binary supplied those means.

## October 2024 workbook totals and derived puck lines

The [expanded historical source check](2026-12-29-nhl-edition-24h-workbook.md) traces 20 captures across 12 games to literal T/U cells. On those rows Q inherits shared formula 1057 with blank R inputs. Keep cached +1.5 separate from observed odds. O/P numerically match several markets and the mapping is ambiguous. Neither duplicate values nor matching prices date a forecast.

## Full October formula block and selection chronology

The [22-row audit and complete track chronology](2026-12-29-nhl-workbook-formula-chronology.md) show that shared formula 1057 did not supply any quoted PL line in the original master. Keep home -1.5 and Over 6.5 unpriced references distinct from price-specific tracks. Keep the later SportsbookReview repair separate. All 2022-23 records were used for schema selection, 2023-24 for forward validation and 2024-25 for a now-inspected test.

## October 28 Phase 2 research and model training overlap

[Day-0 and seasonal audit](2026-12-29-nhl-day0-overlap.md) verifies all 2,621 candidate training IDs against the October 26 rollout controls. For the original archive use [Gambling Model overview](https://chatgpt.com/c/6adfd6ea-a168-83ea-97ca-49b504cbeaa4), message fb4b49ce or acd437c5. Follow the Phase 2 research link separately from the forward freeze. Require the original row-level forecast identities and fitting code. Neither the Day-0 structural total nor the final fitted V15 means match the stored distribution. The 2025 comparison described in message 1629d5e3 was exploratory.

## November 12 delivery and older source identity

[Score Bovada Sports Games2](https://chatgpt.com/c/6aee4c2e-a480-83ea-b720-b9dc2e05b679) in Gambling has a quotes.csv attachment matching the capture and fixture. [Reconciliation](2026-12-29-nhl-book-identity.md) covers all 66 NHL sides and 132 fixture rows. The pregame migration summary has no independently timed V15 probabilities. Keep the dated November 12 quotes separate from the October research and from the older six-book repair ledger.

## November 6 training count and November 7 board comparison

[Gambling Model overview](https://chatgpt.com/c/6adfd6ea-a168-83ea-97ca-49b504cbeaa4) items 9b1a8cd1 and f790e469 provide the reported 167 plus 94 history and later totals comparison. [Evidence check](2026-12-29-nhl-november-linkage.md) corroborates only the count of 261 prior games through November 5 and three displayed V15 values. Obtain the dated training file, feature cutoffs and original executable before treating this as a reproducible build. Never merge the November 6 prices or transfer November 7 retry IDs to a separate capture.

## November 11 file recovery and integer totals

[Gambling canonical fixture comparison](2026-12-29-nhl-integer-totals-results.md) restores the exact November 11 board and score file contents by recorded hash. Neither the earlier missing source-index entry nor the original forecast clock was changed. The November 6 archive confirms that the afternoon workflow explicitly copied the three V15 numbers from the morning comparison. The 261-game count alone cannot verify that morning model. Treat November ML V3 outputs labeled MARKET_ANCHOR_NO_INDEPENDENT_EDGE as the no-vig baseline. The Day-0 historical refit uses the original expanded 2021-25 controls with only earlier seasons in each fold.

## V15 reconstruction and November 19 source lead

[November 6 and 22 parity report](2026-12-29-nhl-nov22-parity.md) supersedes the earlier count-only finding for the recovered staging history. All 372 rows were verified and the first 261 reproduce the November 6 morning displays using the matching chat prices. This does not prove original file identity. [NHL Betsheet OLD](https://chatgpt.com/c/6afdbaed-7a00-83ea-98a5-12a8db688a02) items 997e0b2f, 8a4e337f and c08d690d give the failed parity claim, earlier November 22 board and replay package respectively. Follow item b4dd3cff for the November 19 user-supplied API attachment. Preserve the earlier Nov19 web board as a distinct observation.

## November 19 recovered source archives

Rechecked the three original project conversations above. [November 19 recovery](2026-12-29-nhl-nov19-recovery.md) locates three archives under NHL_BETSHEET_AUTHORITY_V11/source_archives. Use the saved 346 prior games only through November 18 for these November 19 inputs. The Phase 1/2 execution report matches the Gambling settings export after newline normalization. The [NHL Betsheet OLD](https://chatgpt.com/c/6afdbaed-7a00-83ea-98a5-12a8db688a02) November 19 API-derived rows recover IDs but lack an independent receipt. The original pasted response has a reported hash. The later V15 file is a retrospective comparison, ineligible for the native holdout.

## November 21 to 23 historical benchmark

Rechecked the three training sources listed above. [Benchmark reconstruction](2026-12-29-nhl-november-benchmark.md) identifies the original V11 forecast and history files for 26 games, verifies the earlier November 21 cutoff conflict and separates package timing from [NHL Betsheet OLD](https://chatgpt.com/c/6afdbaed-7a00-83ea-98a5-12a8db688a02) items e5d33fb5, 5fc63896 and 65902b63. The external database uses hashes of the boards as receipts. Keep these archived games separate from the prospective publisher and native comparisons.

## November direct capture evidence

The three source conversations above were rechecked. [Direct V15 audit](2026-12-29-nhl-direct-v15.md) links three sets of scoring files in Gambling/score_tests to the three private workbooks and original full event feeds. The earlier 120 market sides are already counted. The standalone records supply 40 V15 scores with no verified paired issuance. [NHL Betsheet](https://chatgpt.com/c/6b05996f-a1a0-83ea-b06e-020aac2d9bf4) items 0051dbff and 2972a689 document the two November 24 chat boards and subsequent replay. Keep the archived reference board separate.

## Matched November Day-0 comparison

The three historical source threads above were checked again. [Matched comparison](2026-12-29-nhl-direct-day0.md) verified 22 archived Day-0 groups from 20,470 quote rows through 2025. Its November 2026 reconstructions are distinct from the 218 earlier games, 204 of which were in rollout training. The separate historical PuckCast benchmark contains 19 of these same 20 November games. Do not aggregate these counts as independent evidence.

## Earlier November comparison

Rechecked Cleanup NHL Dataset Modeling, Continue NHL Model Progress and archived NHL Model. The [November 7 and 12 comparison](2026-12-29-nhl-earlier-november.md) uses 23 regular season games in November 2026, after the October Day-0 and V15 releases. Retain the original historical master and training splits separately. These two Bovada captures are retrospective checks using the saved Day-0 exports and reconstructed V15 inputs. The chats provide provenance leads. No conversation supplies the missing exact score issuance times or proves historical input availability.

## Original V2 totals and later Day-0 coefficients

Reopened the three conversations above. [V2 comparison and training attribution](2026-12-29-nhl-day0-totals-attribution.md) reconciles the two copies of the October 7 authority scores with the normalized workbook map and all 1,635 frozen OU control games. Keep the original 2025 holdout role and the subsequent training role on all 59 priced entries. Repeated copies provide content verification only. The two pre-2023 control games found among selected Bovada totals differ in price. Do not assign them the archive times.

## October 7 V2 champion and prior season

Rechecked Cleanup NHL Dataset Modeling, Continue NHL Model Progress and the archived NHL Model thread. [Original V2 targets and challenger comparisons](2026-12-29-nhl-original-v2-totals.md) tie the clean master to the archived 1,400-game prior including 88 playoff games. Keep the 2023 schema selection and 2025 historical holdout labels. The October 7 value registry contains four rows and belongs to this separate historical authority. Its three fully matching 6.5 examples share one October 9, 2024 Bovada capture. No forecast receipt recovered.

## Original adaptive league weighting

Reopened the three historical chats listed above. The Gambling settings export 14_NHL_TOTAL_MODEL_SPEC_V1.json supplies the missing rule for the V2 adaptive shadow. Both V2 export copies equal the packaged specification after JSON parsing. [The documented prior of 100 games reproduces the 2025 archive](2026-12-29-nhl-adaptive-v2.md) using completed lower analysis weeks and separate playoff rounds. Preserve each original historical role when testing earlier seasons. This league model is distinct from the Week 8 team structural challenger.

## Earlier adaptive replication and conflicts

Revisited the original three conversations. [Four-season replication](2026-12-29-nhl-adaptive-earlier.md) checked the V1 validation roles, the 6,551-game master and the official schedule. The original 2025 V2 archive remains separate from the 2022-24 specification-based results. All 149 conflicting inputs in the season ending 2022 carry recorded week labels. A separate reconstructed playoff round in 2024 starts on a date shared with the preceding round. Keep the original inputs as recorded.

## Original workbook week definitions

[Tracked 149 conflicting inputs](2026-12-29-nhl-week-source.md) through the original workbook and the source map to archived base features. Preserve recorded weeks, separate the 370 other phase-sensitive cases for weighting research and keep existing chronology exclusions. The three conversations listed above guided the archive review. None supplies pregame timestamps for the historical workbook markets.

## Prior-season input coverage

[Prior and current inputs for the 370 games](2026-12-29-nhl-week-inputs.md) match the original base history. Keep the 2020–21 disconnected schedule and the missing Seattle prior explicit. The validation and historical test seasons receive all 370 through base fitting and earlier forecast calibration. Only 29 enter their archived totals price adjustment.

## Switch to current-season information

[Reproduced the original five fits before the elapsed-week diagnostic](2026-12-29-nhl-elapsed-phase-results.md). Only the 370 earlier training inputs differed. Across 2,798 later games the direct game inputs were identical. Retain the source convention. No forecast issuance or original authorization is established by this diagnostic.

## Market fields across the original, V3 and V13

[Full gap ledger and two contract exceptions](2026-12-29-nhl-gap-editions.md). Consulted the three named chats. All 53 hybrid V15 Count V6 training games have a blank original Over price. The 2021 Montreal at Tampa Bay mismatch is outside the fit. Seattle at Vegas in November 2021 contributed to the fit with a mixed-source V13 market. Retain its separate Bovada board.

## October 8 market-completion rules and October 22 model weights

[Checked all 53 hybrid inputs and the Seattle mixed pair](2026-12-29-nhl-count-input-results.md). The settings export contains the V4 market-completion description. Later V13 rows retain its identity. The V5 registry's 292 reported observed selections came from discovery and selection. V15 Count V6 reproduces with equal weights. The October 8 generator and its original training window remain unverified.

## October 8 delivery and V13 validation membership

[Matched 292 selections to the archived workbook sources](2026-12-29-nhl-v13-selections.md) and checked all four later observed selections separately. [NHL Betsheet OLD2](https://chatgpt.com/c/6ac7cf6c-09fc-83e9-a8eb-aa21009499ae) confirms the October 8 workbook and tiers. This delivery does not establish pregame historical forecasts or the October 7 v0.1 rule payload.

## V13 team history and October control records

The Gambling cleanup chat lists NHL_DB_Gamble91.xlsx. [Traced the original rows and October windows](2026-12-29-nhl-v13-window-results.md) to the pinned workbook in the audit bundle. All 58 V13 observed totals in the season ending 2025 are worksheet controls. The 59th raw Day-0 pair belongs to a model-inferred V13 game. The retrospective page could not be independently recovered. No training labels or quote clocks transferred across versions.

## October 7 V2 distribution and October 22 V15 scoring boundary

[Original inputs, V15 daily history guard and alternate quotes](2026-12-29-nhl-opener-results.md). The three original conversations informed source selection. The archived scorer requires each team to have a result in supplied history. The binary training transform used medians on 81 games. Expanding the search to all 264 totals snapshots found 20 games with an exact V2 price pair, nine at 6.5. The earlier selected-quote counts were ten and three. No forecast timestamp was recovered.

## October 6 segment features versus the October 7 proposal

[Traced 4,198 games to the original segment source and 251 dated price observations](2026-12-29-nhl-short-history-results.md). The early form_net_diff uses prior regular-season team means. In the three later seasons the archive has no direct blended-total field. Neither the October 6 gap nor the prior-season difference is verified as the intended v0.1 input. The separately named early-season models have no authority.

## Expected total and gap recovered from the October 6-7 messages

[Gap arithmetic, source message digests and independent history verification](2026-12-29-nhl-october-expected.md). The earlier package's fitted score forecast cannot replace this expected total. Preserve the distinction between the explicitly defined gap, the separately named blended-total condition, and the unverified v0.1 dispatcher. [Tie analysis](2026-12-29-nhl-tie-offset-results.md) uses separate season-forward fits.

## October 6-7 pregame form and rest

[Source chronology and field audit](2026-12-29-nhl-october-rest.md) cross-checks the original Gambling dataset, model and betsheet discussions against both club schedules and three master/base records. Use the original source weeks. Keep the model's filled opener fields distinct from the raw missing flags. The later proposed segment rules do not resolve that choice. [Regulation scoring distribution](2026-12-29-nhl-regulation-shape-results.md) retains the same historical validation labels.

## October 5 workbook and the 2021-22 archive

[All 14 previously skipped large entries](2026-12-29-nhl-early-boards.md) resolve to two unique files. The October 5 payload has no verified capture time for any of the 5,806 workbook market records. Keep the four historical responses and 20 games separate from the original master. The [prior-season mean test](2026-12-29-nhl-mean-ratio-results.md) retains the later three-season development and previously inspected holdout roles.

## Regular-season strength and playoff form

The [October 5 rebuild and conventions code](2026-12-29-nhl-earlier-league.md) confirms that prior playoff scores update team form while the strength calculation uses regular-season results only. Verified both inputs on the earlier 20 games. The [attribution study](2026-12-29-nhl-mean-attribution-results.md) shows why schedule-wide and archived-price comparisons must retain separate labels and coverage.

## October revision checks and full-date eligibility

Revisited Cleanup NHL Dataset Modeling, Continue NHL Model Progress and the archived NHL Model above. Compared [two 2022 workbook revisions](2026-12-29-nhl-october-drive-fields.md) with 484 mapped rows per revision from the original payload. Neither supplies missing terms or a forecast receipt. The [complete slate comparison](2026-12-29-nhl-complete-lines-results.md) preserves 2022-23 as the training season. The subsequent 126 eligible games are historical validation only. All reconstructed probabilities remain distinct from issued forecasts.

## Can the October 2024 workbook matches identify a capture?

The [complete-response study](2026-12-29-nhl-whole-board-results.md) checked all 21 eligible earlier observations after revisiting the three conversations above. Row 2599 matches the same price IDs on four dates. Row 2601 matches two different sets of price IDs, with different terms in between. Neither identifies the forecast time. Retain the original holdout designation and record its previous inspection.

[The October 6-7 message index](2026-12-29-nhl-version-mentions.md) keeps seven earlier candidate names separate from the two later composites. A common version suffix cannot establish the release or timing of the complete rule set.

## Recovered earlier probabilities and year-by-year Grand Salami validation

Revisited Cleanup NHL Dataset Modeling, Continue NHL Model Progress and the archived NHL Model. The [V3/V13 comparison](2026-12-29-nhl-early-normalization.md) verifies seven pairs of recovered closing prices without stored normalized probabilities. The six regular-season pairs and one playoff pair are separated. Keep previous-period sources distinct from the later multi-book selection method. [Current V13 and one-year results](2026-12-29-nhl-gs-handicap-results.md) use the original development and already inspected test seasons.

## December 29, earlier Grand Salami training cohorts

Rechecked Gambling's Cleanup NHL Dataset Modeling and Continue NHL Model Progress, plus the separate archived NHL Model, for the [2021-22 and 2022-23 tests](2026-12-29-nhl-gs-earlier-results.md). Used the original V3 and V13 roles and verified 2,178 early regular ML mappings. Three October 23, 2022 revisions preserve the reversed January 22 row. Keep that price orientation unresolved. The seven later Caesars probability boundaries follow the V3 complement calculation. Record the exact-price alternative separately. Use these same conversations and the source files for the [next comparison](2026-12-29-nhl-gs-window-protocol.md).

## December 29, training windows and archived snapshots

Rechecked Cleanup NHL Dataset Modeling and Continue NHL Model Progress in Gambling and the separately archived NHL Model. [The two-year reproduction](2026-12-29-nhl-gs-window-results.md) keeps the earlier development labels, already inspected 2025 holdout and source changes explicit. [All five V11 individual snapshots from December 14-18](2026-12-29-nhl-v11-selection.md) contain only a selected subset. For comparable historical coverage use the original full per-model exports, verified by run, stage and digest. Repeated checkpoints do not add independent dates. The pasted GS boards remain unauthenticated.

## December 29, archived training and transfer receipts

Consulted Gambling's Cleanup NHL Dataset Modeling, Continue NHL Model Progress and the archived NHL Model. Matched [2,621 V3 observations and all five V11 margin groups](2026-12-29-nhl-v11-boards.md) with the V13 reconstruction using pinned runtime provenance. Keep the reconstructed margin and independent Poisson sum distinct from original empirical totals authority. The R4 transfers on December 23 identify the directory saved on December 14 and the December 16 and 17 refreshes. The summaries provide no bookmaker observation timestamp. No additional pregame eligibility follows.

## December 29, December forecast inputs and earlier workbook revisions

Revisited Cleanup NHL Dataset Modeling, Continue NHL Model Progress and the archived NHL Model. [The Count V6 audit](2026-12-29-nhl-v11-features.md) uses the verified 5,599-game training reconstruction. All 2025 holdout rows entered that final binary. The dated replay reproduces 104 saved sides across 52 game instances and verifies the rolling histories, including 11 earlier games added in the December 16 refresh. The 35 transfer-selected physical games have no independent quote clock. Three restricted June 2022 workbook projections agree with all 461 mapped source rows. Ten older versions remain unavailable for reproducible comparison.

## December 29, result source receipts

Rechecked Gambling cleanup, progress and the archived NHL Model. [Recovered the 12 original result imports](2026-12-29-nhl-v11-history.md) in the V11 archive and Gambling outputs. The December 5 receipts corroborate retrieval of 16 games. Preserve all original source classifications. No independent book clock or new pricing cohort.

## December 29, archived schedule composition

Revisited Gambling cleanup, progress and the archived NHL Model. [Reconciled 4,198 games](2026-12-29-nhl-slate-composition.md) to analysis_week in the segment package. Using elapsed weeks would reclassify 21 unpriced 2022-23 games. Found eight earlier observations for existing games with no new forecast receipt. Distinguish the later MomentumNHL edition with market fields from the frozen display.

## December 29, opening games and forecast timing

Rechecked 78 turns across Cleanup NHL Dataset Modeling (25), Continue NHL Model Progress (2), archived NHL Model (27) and NHL Bet Model Old (24), with a 20,000-character limit per message. Searched for game IDs 2024020001, 2024020003, 2024020004 and 2024020005, events 13792049, 13792050, 13792053 and 13792054, August 3 and 21 and October 4 and 8, 2024, and segment_router. The router reference was a v0.2 proposal. No original v0.1 dispatcher or dated issuance recovered in the returned material or targeted Drive search. The 479-file registry screen was unchanged.

[Downloaded and verified the original cleanup workbook](2026-12-29-nhl-early-quotes.md) against its exact archive hash. Reproduced the prior-year inputs for the four season openers and distinguished blank source cells from later formulas. The wider 2020-22 book archive search produced no additional eligible game. Keep original training, later reconstruction and prospective records separate.

## December 29, original tracks versus direct repairs

Revisited Cleanup NHL Dataset Modeling (25 turns), Continue NHL Model Progress (2) and archived NHL Model (27). The cleanup handoff documents an ML-only authority update and separates the 2025 retrospective test. The progress record preserves the physical game and observation distinction. The archived model record still asks for the missing frozen v0.1 definitions.

[Checked original and repaired editions](2026-12-29-nhl-market-coverage.md) against all three seasons. The October 7 direct V3 master has 4,195 ML pairs in 4,198 games versus 338 ML price forecasts in the original segment package. The 217 overlapping V3 pairs come from six other books. Three are opening fallbacks. Do not treat the 10 numeric matches as proof of contemporaneous Bovada issuance. No new source found in targeted Drive or dated local filename checks.

## December 29, Day-0 coverage and sampling

Revisited the 25 cleanup turns, two progress turns and 27 archived NHL Model turns. The cleanup record identifies the October 7 direct ML V3 physical-game master and prior holdout. The progress handoff requires separate observations and chronological validation. The archived NHL Model record describes pending comparisons and the unresolved frozen rules. [Reproduced the rolling Day-0 fits and tested sampling differences](2026-12-29-nhl-day0-coverage-results.md) on unchanged V13 inputs. The 218 retained game IDs define coverage only. No prospective issuance inferred.

## December 29, archived moneyline pairs

Revisited Cleanup NHL Dataset Modeling (25 turns), Continue NHL Model Progress (2), archived NHL Model (27) and [NHL Bet Model Old](https://chatgpt.com/c/6ac4f9bb-3918-83ea-8b87-5916eaaf1d5f) (24). The cleanup names the October 7 ML direct edition. The handoff emphasizes chronological market comparisons. The archived model's mutually exclusive aggregate outcomes are a separate calculation from the individual moneyline rule. The original composite descriptions remain insufficient for frozen replay.

[Verified the later scorer's exact normalization](2026-12-29-nhl-day0-pair-results.md) on the earlier expanded folds at their archived precision. The 2025 season was already inspected. No new validation claim for the full later scorer.

## December 29, season-forward home calibration

Rechecked the cleanup (25 turns), progress (2), archived NHL Model (27) and NHL Bet Model Old (24) conversations for the original roles, chronology, market baseline and release boundaries. [The seasonal comparison](2026-12-29-nhl-day0-seasonal-results.md) uses the archived V13 games and prior-season Day-0 forecasts. The direct ML master documents the earlier physical-game coverage. Its 2025 test has already been examined. No Grand Salami outcomes, retrospective composite returns or prospective forecasts were used in fitting.

## December 29, matched market calibration

Revisited cleanup (25 turns), progress (2), archived NHL Model (27) and NHL Bet Model Old (24). The October cleanup names a no-vig market reference for that historical ML edition. The progress handoff separates observations from wagers. Neither changes the current release designation. [Applied the same calibration calendar](2026-12-29-nhl-day0-market-control-results.md) to the historical V13 no-vig market without feeding Day-0 estimates into the market fit. Preserved the historical roles and excluded the prospective sample.

## December 29, Week 8 edition audit

Reopened the Gambling cleanup and progress histories (25 and 2 turns), the archived NHL Model (27) and NHL Bet Model Old (24). The October direct ML V3 cleanup records identify the legacy segmented challenger. The archived Grand Salami SRS comparison concerns a separate aggregate study. The older composite proposals still lack complete interval and dispatch definitions. For the [December comparison](2026-12-29-nhl-week8-editions-results.md), verified the legacy designation against native package 88002c603be3a74feb3b0f3e3d5b1fa891a0a45b7c369ee72a8ddb347c19f3e0 and Day-0 audit hash ae1f9c5bf3b26deb5b421a235c14bbb28a259429edfa198db422f05265107579. These previously inspected December 2026 samples remain retrospective. Saved Bovada terms cannot establish original quote timing.

## December 29, matched Day-0, Week 8 and V15 totals

Rechecked Cleanup NHL Dataset Modeling (25 turns), Continue NHL Model Progress (2), NHL Model (27) and NHL Bet Model Old (24). Retain the legacy segmented challenger label and October 22 V15 Count V6. The 2025 historical cohort was used in the [V15 fit](2026-12-29-nhl-v15-count-training.md). The [December 2026 comparison](2026-12-29-nhl-december-three-model-results.md) is later but already inspected. Preserve the nine manual Bovada dates as archived predictions. Three chats checked for additional evidence include [Plan A and F overnight](https://chatgpt.com/c/6b18e0d7-5a5c-83ea-91ce-67e019fe5a7b), which reports the same October 6 prospective CSV digest. The original October 7 composite artifact remains missing.

## December 29, complete slate and issue-time audit

Rechecked the Gambling cleanup (25 turns), progress (2), archived NHL Model (27) and NHL Bet Model Old (24) records. The October 6 package supplied the original physical game keys and weeks. The October 7 multi-book moneyline repair remains a different source. Retained the schema selection, development and inspected test years. The [new single-response ledger](2026-12-29-nhl-slate-receipt-results.md) uses archived Bovada prices exclusively and keeps capture time, response retrieval and unknown forecast issuance distinct. Neither the named October 6 challenger list nor the October 7 proposals fill the outstanding dispatch gap.

## December 29, complete-slate totals calibration

Consulted the Gambling cleanup (25 turns), progress (2), archived NHL Model (27) and NHL Bet Model Old (24). Kept original season roles and V13 game identity separate from later direct moneyline repairs. The [complete-slate comparison](2026-12-29-nhl-complete-clock-totals-results.md) uses the fixed expanding and seasonal count reconstructions fitted through prior seasons. The three-day calibration gap and each Bovada capture's input checks were reapplied. Season ending 2023 provided history only. No final V15 binary evaluated on its own training rows.

## December 29, October 29 delivery and input history

Reopened Cleanup NHL Dataset Modeling (25 turns), Continue NHL Model Progress (2), archived NHL Model (27) and NHL Bet Model Old (24). Used Gambling Model overview (98 turns) for the actual October 29 claims. [Verified the available game history and separate price editions](2026-12-29-nhl-oct29-forecast-results.md). The original 202 completed games can be accounted for. Neither a later reconstruction nor the reported pooled score supplies the missing 198 October 29 records. Preserve separate V15 joint, total, ML V3 and unscored PL V1 roles.

## December 29, input cutoffs

Reopened Cleanup NHL Dataset Modeling (25 turns), Continue NHL Model Progress (2), archived NHL Model (27), NHL Bet Model Old (24) and Gambling Model overview (98). The original October 7 proposed rules still lack a complete executable dispatch. The [history and feature audit](2026-12-29-nhl-feature-vintage-results.md) separates the 184-game V15 history from the 187-game update, the 198-game October 28 input and 202-game October 29 history. The first ten-game October 27 V15 display must retain the stale Kings input as issued. Exclude the affected matchup from independent validation. Preserve the earlier 14-game comparison as historical fitting evidence.

## December 29, stale input sensitivity and stored registry

Reviewed Cleanup NHL Dataset Modeling (25 turns), Continue NHL Model Progress (2), archived NHL Model (27), NHL Bet Model Old (24) and Gambling Model overview (98). The [October 27 sensitivity study](2026-12-29-nhl-oct27-influence-results.md) preserves both the historical fitting roster and the separate later 11-game display. The [direct binary verification](2026-12-29-nhl-champion-binary.md) confirms the earlier registry and manifest without identifying either October 7 composite.

## December 29, annual training audit

Reviewed Cleanup NHL Dataset Modeling (25 turns), Continue NHL Model Progress (2), archived NHL Model (27), NHL Bet Model Old (24) and Gambling Model overview (98). Cross-checked week priority, annual training boundaries and original validation roles against the [saved fits, initial master and November 19 Week 8 source](2026-12-29-nhl-base-training-results.md). The archived week convention changes 370 input assignments relative to elapsed weeks. All five training folds reproduce with the original convention. Preserve the distinction between the October 6 historical base, the later Week 8 research replay and the missing October 7 dispatcher.

## December 29, postseason training comparison

Revisited Cleanup NHL Dataset Modeling (25 turns), Continue NHL Model Progress (2), archived NHL Model (27), NHL Bet Model Old (24) and Gambling Model overview (98). Keep the archived chat's separate aggregate evaluation and the October 6 single-game training roster distinct. The [postseason comparison](2026-12-29-nhl-postseason-training-results.md) recovers the full original fit before removing playoff rows in a separately named research version. No historical season has regained holdout status.

## December 29, postseason fits against Bovada

Rechecked Cleanup NHL Dataset Modeling (25 turns), Continue NHL Model Progress (2), archived NHL Model (27), NHL Bet Model Old (24) and Gambling Model overview (98). The historical cleanup and model history distinguish no-vig benchmarking from original delivery. [Verified 298 historical comparisons](2026-12-29-nhl-postseason-market-results.md) using the October 6 base and the separate regular-only diagnostic. Both series are reconstructions. The 2024–25 outcomes had been inspected and original forecast issuance remains unknown.

## December 29, mixed-league schedules

Revisited Cleanup NHL Dataset Modeling (25 turns), Continue NHL Model Progress (2), archived NHL Model (27), NHL Bet Model Old (24) and Gambling Model overview (98). The cleanup distinguishes a multi-book archive from Bovada. The [new schedule evidence](2026-12-29-nhl-archive-residual-results.md) is provider-specific. The 522 unlinked event IDs have no validated teams or market pairs from these schedules. Do not use them to train or grade a model.

## December 29, bookmaker fixture verification

Revisited Cleanup NHL Dataset Modeling (25 turns), Continue NHL Model Progress (2), archived NHL Model (27), NHL Bet Model Old (24) and Gambling Model overview (98). The cleanup describes six books and the need to distinguish exact Bovada prices. The separate [Bovada identity check](2026-12-29-nhl-schedule-id-results.md) found 15 live games in 2023-24 and 2024-25. These are fixture references only. No change to original development samples, holdout assignments or model inputs. The old v0.2 router mention does not establish the v0.1 dispatcher.

## December 29, reconstructed puck-line training sample

Revisited Gambling's Cleanup NHL Dataset Modeling (25 turns) and Continue NHL Model Progress (2), and archived NHL Model (27). The [cohort audit](2026-12-29-nhl-live-identity-results.md) matches the five seasons in message ad6fe3b2-38bf-45bc-aa3c-43f787b25de8. This reconciles the reported counts only. Message df3eae86-bc8c-4f66-ab9b-c7a2a9675d2b describes 4,195 earlier-season-trained forecasts. Message 0ad394d5-bef5-4b63-bcfa-683fed213127 describes a later structural challenger. Message ef30bdf1-2e8c-4c4b-af39-cf873d576581 describes 110 and 118 selections across 192 unique games. Their deployment labels remain historical claims. No original V2/V3 prediction arrays or dated selection files verified. Keep the direct V3 market master separate from either puck-line scorer.

## December 29, historical PL selection bounds

Revisited Gambling's Cleanup NHL Dataset Modeling (25 turns), Continue NHL Model Progress (2) and archived NHL Model (27). Retained the original analysis week and original 2025 holdout role. The [selection calculation](2026-12-29-nhl-pl-selection-results.md) uses V2 message b949ca2e-2f3b-4049-bcb5-eed0f538ac8c (49, 40, 21 selections and 44 described as observed), V3 message 0ad394d5-bef5-4b63-bcfa-683fed213127 (56, 40, 22 and 50 observed), and comparison ef30bdf1-2e8c-4c4b-af39-cf873d576581 (21, 10, four same-side agreements and one opposite-side overlap). No game labels recovered from these counts. The October 22 description in message 6fee4655-8928-4a6d-8a5e-421789b2e2b4 predates the October 26 authority switch. Preserve the original record and current registered roles separately.

## December 29, V1 historical release

Revisited Cleanup NHL Dataset Modeling (25 turns), Continue NHL Model Progress (2) and archived NHL Model (27). The October 7 [PL V1 release](2026-12-29-nhl-pl-v1-results.md) identifies Anchor as its home minus 1.5 probability champion after the 2023 specification season and 2024 forward gate. Reconciled the 2025 historical test against the original research archive and the later V9 copy. The 59 games with source weeks are distinct from the 12 workbook PL price pairs. The archived V2 and V3 comparisons and the later Day-0 designation remain separate.

## December 29, V1 forecast comparison

Reread Cleanup NHL Dataset Modeling (25 turns), Continue NHL Model Progress (2) and archived NHL Model (27) for the [PL V1 comparison](2026-12-29-nhl-pl-v1-validation-results.md). Retained the original 2023 specification, 2024 validation and 2025 historical test roles from the walk-forward data and original October 7 release. The comparison uses native Anchor, OffsetLinear and GradientResidual forecasts for the home minus 1.5 outcome. Only 95 of the 2,798 games also matched selected Bovada lines and passed timing checks. Issuance remains unverified.

## December 29, game coverage and training eligibility

Reread Cleanup NHL Dataset Modeling (25 turns), Continue NHL Model Progress (2) and archived NHL Model (27). The exact title NHL Data Clean remains unconfirmed. Rechecked the original October 6 training base and two registry copies against the [development-season gap ledger](2026-12-29-nhl-gap-training-support.md), keeping the later V3/V13 repairs separate. Reproduced all four October 7 PL V1 comparison outputs before the [earlier quote analysis](2026-12-29-nhl-pl-v1-timing-results.md). Retained the 2023 specification year, 2024 validation and 2025 inspected test roles. No original issuance timestamps recovered.

## December 29, original 2022–23 price selection

Revisited Cleanup NHL Dataset Modeling (25 turns), Continue NHL Model Progress (2) and archived NHL Model (27). Retained the original 2021–22 season-end training labels, 2023 schema selection, 2024 forward validation and previously inspected 2025 test role. [All 902 workbook pairs and 22 earlier editions](2026-12-29-nhl-schema-market-results.md) were checked against the October 6 package. Fourteen priced totals pushes were excluded from selection. The dated October 24 and November 25 workbook versions cover every game before the first scheduled starts. Both still lack authenticated bookmaker and model issuance.

## December 29, dated workbook forecast fields

Reread Cleanup NHL Dataset Modeling (25 turns), Continue NHL Model Progress (2) and archived NHL Model (27). The exact title NHL Data Clean remains unconfirmed. The [dated workbook audit](2026-12-29-nhl-workbook-forecast-results.md) distinguishes 2022 displayed ratings from 19 estimates in the later October 5, 2026 workbook payload. The 2022–23 selection season is previously inspected. The 13 dated November win-estimate cells are blank and the six October displays are inaccessible. No dated release attribution follows from the archived formulas.

## December 29, training input lineage

Reread Cleanup NHL Dataset Modeling (25 turns), Continue NHL Model Progress (2) and archived NHL Model (27). NHL Data Clean remains an unconfirmed title. The [source and formula trace](2026-12-29-nhl-workbook-lookup-results.md) ties 301 workbook games in the 2022–23 development season to original six-track inputs fitted through 2021–22. Keep the worksheet estimate separate from both the original workbook price anchor and the subsequent SportsbookReview prices verified in V3 and Day-0. No evidence of authenticated forecast issuance.

## December 29, archived row selection

Reread Cleanup NHL Dataset Modeling (25 turns), Continue NHL Model Progress (2) and archived NHL Model (27). The title NHL Data Clean remains unconfirmed. The [2022–23 dispute audit](2026-12-29-nhl-workbook-conflict-results.md) confirmed the rebuild selected the first eligible pair in source row order for all 301 games. The 22 projected versions fail to establish unique pregame prices for any of the eight conflicts. Preserve the original row choice separately from bookmaker evidence and verified forecast issuance.

## December 29, all-season source decisions

Reread Cleanup NHL Dataset Modeling (25 turns), Continue NHL Model Progress (2) and archived NHL Model (27). The exact title NHL Data Clean remains unconfirmed. The [workbook and closing archive reconciliation](2026-12-29-nhl-workbook-duplicate-results.md) matched all 19,653 source decisions. Four pairs of distinct games in 2021–22 and one in 2022–23 supplied identical complete prices to all three historical price cohorts. No matched pregame evidence for those pairs. Distinguish equal numbers from identical events, preserve each physical game and retain the older 2023–24 forward gap.

## December 29, original price group support

Revisited Cleanup NHL Dataset Modeling (25 turns), Continue NHL Model Progress (2) and archived NHL Model (27). The exact title NHL Data Clean remains unconfirmed. The [October 6 audit](2026-12-29-nhl-price-support-results.md) verified 94 groups, 902 selection records and 108 inspected test records. Three early moneyline records relied on 2020–21 to reach 50 games. Six qualifying totals groups had only one year. No independent 2023–24 price sample or new forecast receipt.

## December 29, original sources and independently matched pregame prices

Reread Cleanup NHL Dataset Modeling (25 turns), Continue NHL Model Progress (2) and archived NHL Model (27). The exact title NHL Data Clean remains unconfirmed. Reconciled [852 observations on 714 distinct game-market pairs](2026-12-29-nhl-price-origin-results.md) to earlier workbook and closing prices. The 15 matching 2021–22 training markets and 20 matching 2024–25 test totals belong to workbook records. Only four test matches used the selected capture with prior games complete. No verified forecast receipt.

## December 29, market margin and forecast comparisons

Reread Cleanup NHL Dataset Modeling (25 turns), Continue NHL Model Progress (2) and archived NHL Model (27). Exact title NHL Data Clean remains unconfirmed. Reverified the original model package, five chronological fits, 18 summaries and 326 dated Bovada contracts against the [three market references](2026-12-29-nhl-anchor-margin-results.md). Preserved 2022–23 initialization, 2023–24 descriptive comparisons and already inspected 2024–25 test roles. No contemporary forecast issuance inferred from later reconstruction.

## December 29, single-club influence

Reread Cleanup NHL Dataset Modeling (25 turns), Continue NHL Model Progress (2) and archived NHL Model (27). Exact NHL Data Clean title unconfirmed. Verified the five earlier-season fits, original Bovada captures and season roles for [1,656 club exclusions](2026-12-29-nhl-anchor-club-results.md). The 2022–23 initialization and inspected 2023–24 and 2024–25 samples remain unchanged. None of the exclusions refits the models or establishes historical issuance.

## December 29, coverage of archived comparisons

Reread Cleanup NHL Dataset Modeling (25 turns), Continue NHL Model Progress (2) and archived NHL Model (27). Exact NHL Data Clean title unconfirmed. Verified the five annual fits, preserved 2022–23 initialization and matched all 326 selected Bovada comparisons to the [2,798 games across two inspected seasons](2026-12-29-nhl-anchor-coverage-results.md). A game outside that selection need not lack bookmaker prices. No inferred delivery or model changes.

## December 29, original eligibility checks

Reread Cleanup NHL Dataset Modeling (25 turns), Continue NHL Model Progress (2) and archived NHL Model (27). Exact NHL Data Clean title unconfirmed. Rechecked the five annual fits and 2022–23 initialization. Reconciled [590 game-market records](2026-12-29-nhl-anchor-eligibility-results.md) across the two inspected seasons to selected Bovada receipts and original input timing. Five exclusions failed timing and line checks together. Preserved all 326 eligible contracts. No historical delivery inferred.

## December 29, full-season probability calibration

Reread Cleanup NHL Dataset Modeling (25 turns), Continue NHL Model Progress (2) and archived NHL Model (27). Exact NHL Data Clean title unconfirmed. Verified five original annual fits and the 2022–23 initialization. Reproduced [18 Brier scores](2026-12-29-nhl-anchor-brier-results.md) on the two previously inspected seasons including playoffs. All forecasts retained with their original timing and no bookmaker selection. No verified historical delivery inferred.

## December 29, within-date forecast comparison

Reread Cleanup NHL Dataset Modeling (25 turns), Continue NHL Model Progress (2) and archived NHL Model (27). Exact NHL Data Clean title remains unconfirmed. Verified the five earlier-season fits, 2022–23 initialization, 18 full-season Brier scores and 675 weekly exclusions before the [456-date comparison](2026-12-29-nhl-anchor-dates-results.md). No contemporary issuance inferred. Neither inspected season was treated as new holdout data.

## December 29, same-day ranking

Reread Cleanup NHL Dataset Modeling (25 turns), Continue NHL Model Progress (2) and archived NHL Model (27). Exact NHL Data Clean title unconfirmed. Rechecked five annual fits and 2022–23 initialization. Verified all seasonal forecasts and 326 selected Bovada matches for the [same-day ranking analysis](2026-12-29-nhl-anchor-ranking-results.md). Kept both already inspected seasons separate and original price identities intact. No inferred issuance.

## December 29, 11:42 p.m. Central

Reread Cleanup NHL Dataset Modeling (25 turns), Continue NHL Model Progress (2) and archived NHL Model (27). The exact NHL Data Clean title remains unconfirmed. Rechecked five original fits, all 18 archived means and the 2022–23 initialization before [comparing Over 6.5 forecasts](2026-12-29-nhl-count-ranking-results.md). The four later count models use prior seasons for fitting. Neither inspected evaluation season qualifies as a fresh holdout. No inferred issuance.

## December 30, 12:12 a.m. Central

Reread Cleanup NHL Dataset Modeling (25 turns), Continue NHL Model Progress (2) and archived NHL Model (27). Exact NHL Data Clean title unconfirmed. Reproduced five original fits and 18 archived summaries. For [the frequency comparison](2026-12-30-nhl-count-frequency-results.md), the 2022–23 and 2023–24 official records reproduce both archived benchmark rates across every game. Keep 2023–24 as forward validation and 2024–25 as the previously inspected final test. Later count variants do not establish historical issuance.

## December 30, 12:42 a.m. Central

Reread Cleanup NHL Dataset Modeling (25 turns), Continue NHL Model Progress (2) and archived NHL Model (27). The exact NHL Data Clean title remains unconfirmed. Reverified the original anchor, five annual fits, both club records, prior frequencies and the [regular-season and playoff breakdown](2026-12-30-nhl-count-phase-results.md). Preserve 2022–23 initialization, 2023–24 forward validation and the previously inspected 2024–25 final test. No bookmaker data used for this historical comparison. The new December 30 export is separate prospective evidence.

## December 30, 1:12 a.m. Central

Reread Cleanup NHL Dataset Modeling (25 turns), Continue NHL Model Progress (2) and archived NHL Model (27). Exact NHL Data Clean title remains unconfirmed. Reproduced the historical anchor fits and all 68 captured Bovada Over 6.5 identities against both club feeds. Preserved 41 development games in forward validation and 27 games from the previously inspected 2025 final test. [The coverage study](2026-12-30-nhl-count-market-results.md) uses frozen research estimates. No historical model issuance inferred from quote times.

## December 30, 1:42 a.m. Central

Rechecked Cleanup NHL Dataset Modeling (25 turns), Continue NHL Model Progress (2) and archived NHL Model (27). Exact NHL Data Clean title unconfirmed. The [December 30 external comparison](2026-12-30-nhl-external-editions-results.md) uses the frozen research export’s Day-0 ML V1 and Week 8 release rows and two pregame PuckCast editions. V15 has no issued moneyline here. No historical rebuild or reclassification, no outcomes and no added holdout games from duplicate editions.

## December 30, 2:12 a.m. Central

Revisited Cleanup NHL Dataset Modeling (25 turns), Continue NHL Model Progress (2) and archived NHL Model (27). Exact NHL Data Clean title unconfirmed. [Compared the five December 30 external projections](2026-12-30-nhl-external-goals-results.md) with the native export using the original feature cutoff and release identities. Kept the first MomentumNHL edition, its later verification and each PuckCast edition separate. No historical refit, outcome check or inferred price.

## December 30, 2:42 a.m. Central

Reopened Cleanup NHL Dataset Modeling (25 turns), Continue NHL Model Progress (2) and archived NHL Model (27). Exact NHL Data Clean title remains unconfirmed. [The six-date coverage comparison](2026-12-30-nhl-goal-display-results.md) used 46 verified pregame publisher pairs, each with its own receipt before the scheduled start. Only the MomentumNHL inputs for December 28 included market fields. No inferred bookmaker, historical model release, change of original holdout status or use of results.

## December 30, 3:12 a.m. Central

Revisited Cleanup NHL Dataset Modeling (25 turns), Continue NHL Model Progress (2) and archived NHL Model (27). Exact NHL Data Clean title unconfirmed. [External slate verification](2026-12-30-nhl-goal-slate-results.md) preserved six game-day PuckCast v2.0.0 and initial MomentumNHL nhl-poisson-v2.2 editions. All 46 games and receipt cutoffs matched. These calculated means do not recover original V13/V14 statistical authority or change historical training roles. No odds or outcomes used.

## December 30, 3:42 a.m. Central

Reopened Cleanup NHL Dataset Modeling, Continue NHL Model Progress and archived NHL Model. The exact NHL Data Clean title remains unconfirmed. Kept the cleanup master, V6 fit cohort and V14 statistics separate from [issued V15 means](2026-12-30-nhl-goal-v15-results.md). The December 21 ledger links the original export but lacks explicit means. Kept its original enrollment and excluded the date from this descriptive comparison. Verified December 29 and 30 against their original files with exclusive day cutoffs. No substitute fit or later rebuild.

## December 30, 4:12 a.m. Central

Reopened Cleanup NHL Dataset Modeling, Continue NHL Model Progress and archived NHL Model. Exact NHL Data Clean title remains unconfirmed. [Forecast ranking analysis](2026-12-30-nhl-goal-order-results.md) reproduced all three V15 comparison ledgers. Only 16 pregame means per forecast qualified. December 21 raw sides and publisher training cutoffs remain unverified. No reuse of the historical fit cohort, reconstructed forecasts, V14 authority or change to original holdout labels.

## December 30, 4:42 a.m. Central

Reopened Gambling’s Cleanup NHL Dataset Modeling and Continue NHL Model Progress and the archived NHL Model conversation. The exact NHL Data Clean title is unconfirmed. [Historical error decomposition](2026-12-30-nhl-count-market-dates-results.md) kept 41 development games ending 2024 and 27 previously inspected holdout_2025 games. Verified prior-season cutoffs, all count tables, archived Bovada 6.5 sides and league dates. UTC capture dates differ from league dates in 20 games. These season-forward research reconstructions remain distinct from final V6 training and original issuance. V14 recovery claims supply no individual OU forecasts.

## December 30, 5:12 a.m. Central

Revisited Gambling’s Cleanup NHL Dataset Modeling and Continue NHL Model Progress and the archived NHL Model chat. Exact NHL Data Clean title remains unconfirmed. [Historical variance and covariance checks](2026-12-30-nhl-count-market-variance-results.md) reproduced 41 development and 27 previously inspected holdout_2025 contracts. Kept prior season training cutoffs, both archived Bovada sides and league-date groups. The historical count variants are research reconstructions. They establish no original issuance, V14 or V15 authority or new independent holdout.

## December 30, 5:42 a.m. Central

Reopened Gambling’s Cleanup NHL Dataset Modeling and Continue NHL Model Progress and the archived NHL Model chat. Exact NHL Data Clean title remains unconfirmed. [Coverage analysis](2026-12-30-nhl-count-market-coverage-results.md) retained all 1,400 development games ending 2024 and 1,398 previously inspected holdout_2025 games. The prior-season cutoffs apply to the chronological research series only. No prices imputed to the 2,730 games outside verified archived Bovada 6.5 contracts. No new evidence of original historical issuance or change to V15, V14 or earlier training roles.

## December 30, 6:12 a.m. Central

Reopened Gambling’s Cleanup NHL Dataset Modeling, Continue NHL Model Progress and the archived NHL Model. Exact NHL Data Clean title remains unconfirmed. [Uncertainty analysis](2026-12-30-nhl-count-coverage-intervals-results.md) reverified all 2,798 historical cases, prior-season cutoffs and 68 archived Bovada 6.5 contracts. The other-date groups exclude 102 development and 100 previously inspected holdout_2025 games on those league dates. No original issuance, approval or new independent validation inferred from the chronological reconstructions.

## December 30, 6:42 a.m. Central

Reopened Gambling’s Cleanup NHL Dataset Modeling and Continue NHL Model Progress, archived NHL Model and [Gambling Model overview](https://chatgpt.com/c/6adfd6ea-a168-83ea-97ca-49b504cbeaa4). Exact NHL Data Clean title remains unconfirmed. [Kelly source verification](2026-12-30-nhl-kelly-inputs-results.md) linked the V13 specification and October 25–28 diagnostic code to the October 29 net-return definition in message e96b8e04. The two October 29 package links could not be reopened. Preserve the 14 posterior training games and exclude them from independent validation. No conclusion about approval, optimization or posterior generation from other sports or later copies.
