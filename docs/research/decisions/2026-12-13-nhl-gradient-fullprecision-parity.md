# NHL GradientResidual outcome replay: full-precision input requirement

**Research only.** No release, probability authority, original bet authorization, tier, sizing rule, quote, or betsheet changed. This finding concerns outcome-track replay, not historical market value.

## Objective and evidence

Reproduce the archived `GradientResidual` walk-forward predictions for ML, PL, and OU outcome tracks in season ends 2023–2025. The source is the private `NHL_MODEL_CURRENT_AUTHORITATIVE.zip` (SHA-256 `4e0861ff5003608f8373d7b1ae8f3c26dbea2ef587dfb3f0814733dca4735255`). Its saved prediction member `outputs/nhl_segments_2025/NHL_WALK_FORWARD_SEGMENT_PREDICTIONS_2023_2025.csv` has SHA-256 `d79c2470637b94667948698c4dabd824ee230636d16ea4121b34d651aadcf902`. The archived `nhl_validation/segment_nhl.py` supplies the reviewed `bucket`, `track_frame`, and `GradientResidual` definitions; the archived manifest supplies features and parameters. Private source bytes are not committed here.

The local replay script is `NHL_RESEARCH_20261213/gradient_fullprecision_parity_v1.py` (SHA-256 `0985b642600e85c29126e160d81903f5c95173a29d79be498506d5eca85ccd51`) under the user's `Gambling/outputs` directory. It checks the archive hash, reconstructs full-precision base probabilities with the previously verified `base_fold_parity_v1.py` (SHA-256 `c5801d5cea969a3e181ca1d72f70925e9987516ddaf2af24447e1fb8160fc95f`), then fits each track using strictly earlier season-end rows. It compares predictions by `game_id` to the saved archive at tolerance `1e-8`. The numeric environment was NumPy 2.3.5, SciPy 1.17.0, scikit-learn 1.8.0, pandas 2.2.3, single-threaded.

## Result

| Season end | Physical games per track | ML failures | PL failures | OU failures | Maximum absolute difference across tracks |
|---|---:|---:|---:|---:|---:|
| 2023 | 1,400 | 0 | 0 | 0 | 4.996e-11 |
| 2024 | 1,400 | 0 | 0 | 0 | 5.000e-11 |
| 2025 | 1,398 | 0 | 0 | 0 | 4.997e-11 |

Across all nine track/year cells, **12,594 of 12,594** predictions matched; maximum absolute difference was `4.9996728979095906e-11`. The append-only local result `gradient_fullprecision_parity_20261214T031533355149Z.json` has SHA-256 `f599387f019a479495c62d83796514232538b612859e7f36e965dd3dd676aa3a` (UTC filename; December 13 in America/Chicago). A prior refit from the rounded base CSV failed 12,405 of 12,594 comparisons, with maximum difference `0.14511099864570634`. Thus the rounded serialization is insufficient for this tree-based replay; rebuilding the full-precision base closes the observed discrepancy.

This is numerical reproduction of archived outcome predictions on historical rows already used in the archive's season-forward procedure. It is **not** a new untouched holdout, a check of pregame quote availability, or evidence of profitable bets. No original model binary was deserialized.

## Descriptive outcome comparison

On the same saved outcome rows, the paired Brier difference below is `GradientResidual − Anchor`; negative favors GradientResidual. Each interval resamples calendar weeks with replacement inside the stated season and track (2,000 replicates, NumPy seed `20261214`, weeks ending Sunday). This conditions on the saved forecasts and does not refit models. The 2023 slice selected the schema in the archive; the other seasons have already been inspected during earlier research. These intervals are exploratory and not adjusted for the nine comparisons.

| Track | Season end | Games | Weeks | Anchor Brier | Gradient Brier | Paired difference | Week-bootstrap 95% interval |
|---|---:|---:|---:|---:|---:|---:|---|
| ML | 2023 | 1,400 | 37 | .238060 | .241948 | +.003888 | [-.000196, +.007899] |
| ML | 2024 | 1,400 | 38 | .236779 | .239527 | +.002748 | [-.000687, +.006341] |
| ML | 2025 | 1,398 | 37 | .238415 | .236730 | -.001685 | [-.004367, +.000877] |
| PL | 2023 | 1,400 | 37 | .210495 | .210071 | -.000424 | [-.004273, +.003499] |
| PL | 2024 | 1,400 | 38 | .215290 | .213516 | -.001775 | [-.004590, +.001083] |
| PL | 2025 | 1,398 | 37 | .225981 | .227580 | +.001599 | [-.001306, +.004515] |
| OU | 2023 | 1,400 | 37 | .250241 | .255012 | +.004771 | [+.002660, +.006799] |
| OU | 2024 | 1,400 | 38 | .248326 | .249588 | +.001262 | [-.001443, +.003746] |
| OU | 2025 | 1,398 | 37 | .247455 | .248894 | +.001439 | [-.000769, +.003894] |

The only interval excluding zero is the adverse 2023 OU comparison. No favorable track/year difference has a 95% week interval excluding zero, even before multiplicity correction. This outcome metric uses fixed outcome contracts in the saved ledger; it is not market-relative calibration at contemporaneous bookmaker lines. Across the nine cells, `Anchor` remains the comparison baseline, not proof of current production authority.

## Decision and remaining gates

Retain current NHL probability authority. The exact historical v0.1 segment registry and provenance-complete 2022–25 Bovada ML/PL/OU quote cohorts are still absent. The later registries and market ledgers cannot replace them. Therefore the unchanged v0.1 replay, market-relative segment discovery, calibrated value tiers, and Kelly certification remain unverified. Continue independent source audits; if original artifacts are recovered, pin their hashes and run the unchanged registry before any candidate selection.

**Verification:** archive SHA gate; all nine finite prediction arrays matched at `1e-8`; no repository scorer or frozen evidence changed. The source-dependent replay is reproducible only with the named private archive and local prior script. This decision record is documentation; no production tests are implicated.

## Season-level calibration for seven or more goals

Each OU outcome row was unique by game ID within season. All 4,198 binary targets matched the indicator that the final total was at least seven. Values below are percentages. The gap equals mean GradientResidual probability minus observed frequency, in percentage points.

| Season end | Games | Observed | Anchor | GradientResidual | Gap | 95% week interval for gap |
|---|---:|---:|---:|---:|---:|---|
| 2023 | 1,400 | 48.29 | 48.50 | 47.37 | -0.91 | [-3.27, +1.36] |
| 2024 | 1,400 | 45.21 | 48.39 | 47.21 | +1.99 | [-0.35, +4.27] |
| 2025 | 1,398 | 42.85 | 46.35 | 44.95 | +2.10 | [-1.20, +5.29] |

The observed frequency declined in each season. Both models overpredicted it in the last two seasons. GradientResidual tracked the season averages more closely than Anchor in those seasons, while its game-level Brier scores were worse in both. Each interval includes zero.

Reproduction uses the prediction CSV hash above. Filter OU_outcome, check target against final total, then group probability minus target by ISO year and week of the saved date. Sample the sorted week blocks with replacement at their original count (37, 38, 37) using Python random.Random seeded with the season end. In each of 5,000 draws divide summed errors by sampled game count. Take sorted draws 125 and 4,875 (one-based). These exploratory intervals condition on archived predictions and carry no adjustment for multiple comparisons. Market-relative calibration still requires historical prices.

## Prior-season calibration sensitivity

For each forecast series independently, add the immediately preceding season's mean observed-minus-forecast error to each probability and clip to [0, 1]. Test the adjustment on all games in the following season. Each training season contains 1,400 physical games. This retrospective specification follows inspection of the season averages. The test seasons have already informed research.

| Test season end | Forecast | Adjustment (percentage points) | Games | Original Brier | Adjusted Brier | 95% paired interval for adjusted minus original |
|---|---|---:|---:|---:|---:|---|
| 2024 | Anchor | -0.218 | 1400 | .248326 | .248193 | [-.000232, -.000031] |
| 2024 | GradientResidual | +0.915 | 1400 | .249588 | .250037 | [+.000020, +.000865] |
| 2025 | Anchor | -3.172 | 1398 | .247455 | .246240 | [-.003262, +.000875] |
| 2025 | GradientResidual | -1.994 | 1398 | .248894 | .248454 | [-.001716, +.000874] |

Use the same input member, target, ISO week grouping, bootstrap seed, draw count and percentile ranks as the preceding section, with paired squared-error differences as the resampled variable. Intervals condition on the estimated adjustment. They exclude training uncertainty and carry no multiplicity correction. The direction reverses for GradientResidual across seasons. The base anchor improves descriptively in both seasons, with the larger estimated gain in 2025 also carrying greater uncertainty. Retain as an exploratory calibration result.

### Uncertainty in the estimated correction

Resampling the training and evaluation seasons gives the following percentile intervals for the change in Brier score. Each estimate compares the corrected forecast with its own original probability on the same games.

| Evaluation season end | Forecast | Paired difference | Two-season week-bootstrap 95% interval |
|---|---|---:|---|
| 2024 | Anchor | -.000133 | [-.001342, +.001789] |
| 2024 | GradientResidual | +.000449 | [-.000470, +.002560] |
| 2025 | Anchor | -.001215 | [-.003364, +.001219] |
| 2025 | GradientResidual | -.000440 | [-.001858, +.001392] |

For each series and evaluation year, initialize Python random.Random with the evaluation season end. For each of 5,000 draws, independently sample sorted ISO week blocks with replacement within each season, training first, preserving the original number of weeks. Let s be the game-weighted training mean of target minus probability, and e its counterpart in the evaluation sample. The paired Brier difference is s squared minus 2 times s times e. Every draw passed a bound check against the full evaluation probability range, so clipping had no effect. Use the same percentile ranks as above. All four intervals include zero once the correction is re-estimated. These intervals still condition on the archived base forecasts and observed seasons. Independent prospective evidence is required for a release decision.

### Recorded chronology across outcome tracks

Group the pinned prediction CSV by season_end and game_id after selecting ML_outcome, PL_outcome and OU_outcome. All 4,198 groups had exactly one row per track. The three rows agreed on date, feature_cutoff_exclusive, both team history dates, base fitting season, base calibration season and challenger fitting season. Each exclusive cutoff equaled the game date. Each recorded fitting and calibration season preceded the scored season.

Across the 1,400, 1,400 and 1,398 games respectively there were exactly 32 blank team-history dates per season (96 of 8,396 team-game observations overall). Every populated team-history date preceded the exclusive cutoff. The blanks remain missing. These checks establish internal consistency of the recorded cutoffs. Independent historical feature availability and quote timestamps require source-level evidence.

### Previous-game dates verified against the archived schedule

Use modern_nhl_schedule.json (SHA-256 79ddbe13affd746bb33044494258bcd51a80018c38f933072cca6338daa260e8) from the same archive. For each season end 2023 through 2025, order regular-season and playoff games with FINAL or OFF state by UTC start time. Convert starts to America/New_York dates and match game ID and both team abbreviations to ML_outcome. Record each team's last appearance within that season before advancing its history. Compare the prior date and elapsed calendar days with history_through and days_since_game for each side.

All 96 blank dates coincide with first appearances. All 8,300 subsequent appearances match both the previous-game date and elapsed days. The stored schedule game_date itself disagrees with the ledger on 51, 53 and 49 games by season. Conversion of the recorded start time to the league date resolves all 153 differences. These results validate retrospective schedule chronology within this archive. Retrieval time for each historical feature snapshot remains open.

### Scoring-form inputs for historical segment research

Using the same hash-pinned schedule and prediction ledger, reset each team's score history at season start. Traverse the final regular-season and playoff games in UTC start order. Match each physical game ID and both team abbreviations. Before adding the current score, average goals for and against separately across the most recent five and ten team games, using all available prior games for short histories. Compare against the four corresponding saved fields per team on the ML outcome row.

All 33,200 populated comparisons matched within 1e-8 (11,072, 11,072 and 11,056 by season end). The maximum absolute difference was 4.45e-10 or less. All 384 opener fields were blank as expected. This verifies the numerical inputs for recent net-goal form across the three seasons. Which thresholds and sides qualified under the original registry, and at what prices, still require the frozen rule and quote evidence.

### Early puck-line rule inputs and missing line coverage

This inventory uses verbal leads from the earlier NHL research chat. The source is the pinned outcome ledger above. Select one PL_outcome row per physical game with game_type R and phase Weeks 1-7. Inspect both team perspectives. Count a rest match when recorded selected-team B2B is zero and opponent B2B is one. For the form lead use the selected team model_srs in [-1,0] and selected minus opponent last-10 net goals per game >= 1.5. These field and endpoint choices are provisional. Both checks require populated inputs. Count a line as present wherever the physical game's pl_away field is populated, irrespective of sign or provenance.

| Season end | Games | Rest matches with any line / matches | Form matches with any line / matches | Unknown team perspectives in each check |
|---|---:|---:|---:|---:|
| 2023 | 338 | 54 / 59 | 38 / 44 | 38 |
| 2024 | 326 | 0 / 41 | 0 / 38 | 38 |
| 2025 | 314 | 1 / 60 | 5 / 37 | 40 |

Counts are team perspectives before the required +1.5 or -1.5 selection. Families may overlap. The 2024 inventory locates the specific candidates whose signed lines and prices require recovery without opening their outcomes. Quote eligibility also requires the original Bovada evidence. The original registry remains necessary to verify these definitions before a frozen replay.

### Full-schedule market recovery index

[Download the 4,198-game recovery index](../reproduction/nhl-2026-12-04/historical_market_recovery_index.csv). Use the physical NHL game ID, league date, scheduled UTC start and ordered team abbreviations to locate candidate source responses. Each flag indicates nonempty fields in the pinned prediction ledger only. ML requires ml_away and ml_home. PL requires pl_away plus both side prices. OU requires total_line plus both side prices. Book identity, timestamps, response bytes, quote IDs and eligibility need separate verification.

| Season | Unique games | Archive ML pairs | Archive PL line and pairs | Archive OU line and pairs |
|---|---:|---:|---:|---:|
| 2022–23 | 1,400 | 301 | 300 | 301 |
| 2023–24 | 1,400 | 0 | 0 | 0 |
| 2024–25 | 1,398 | 37 | 12 | 59 |

For reproduction select ML_outcome as the single row per game in the pinned CSV, sort by start_time_utc and game_id, and project only the six identity fields and the three presence flags. Unique game IDs and complete identity fields were verified before export. LF-encoded CSV SHA-256 is 604a13e8975fc72729fded2796e6bb439f95ecf2be4606d22f7d0dd3da3a0861. Other archived datasets can have different field coverage.

### Date coverage of the overlap sample

Grouping the published recovery index by league date and the three market-presence flags yields 301 distinct games with any pair in 2022–23. All fall between October 11 and November 27, 2022 inclusive (119 October games, 182 November games). Of these, 300 have all three markets and one has ML and OU only. In 2023–24 all 1,400 games lack paired fields. In 2024–25 exactly 59 games have any market pair, all between October 8 and 23, 2024. Twelve have all three markets, 25 have ML and OU, and 22 have OU alone. The ML and PL overlap starts October 14. In total 360 distinct games can support a field comparison, including 312 with all three markets. Agreement on these games could test an archive's early-season mapping. Later regular-season and playoff pricing require separate evidence. These counts use presence indicators and exclude outcomes.

### Source labels on the market overlap

For each complete pair counted in the recovery index, inspect the corresponding source, snapshot and source_row fields of the pinned ML_outcome ledger row (prefix ml, pl or total). All 338 moneyline pairs, 312 puck-line pairs and 360 totals pairs have source Workbook and snapshot capture_time_unknown. All 1,010 game-market pairs have a populated workbook row reference. These references can help reconcile a workbook extraction. None provides a bookmaker response or a verified capture time. The effective number of eligible pairs recovered from these fields is zero in every market.

[Workbook row map](../reproduction/nhl-2026-12-04/historical_market_workbook_row_map.csv) pairs the archived source_row value with the NHL game ID and lists the complete market pairs. Each of the 360 games maps to exactly one row reference across its populated markets. Each reference maps back to exactly one game across these three seasons. The map accounts for all 1,010 pairs. Uniqueness applies within this ledger. Confirm workbook version, worksheet, game, teams and date when matching a recovered file because row numbers can change between exports.

### Original workbook located and verified

The private NHL_ANALYSIS_AND_AUDIT_BUNDLE.zip contains upload/NHL_DB_Gamble91.xlsx. Its member SHA-256 is 4a3373161a80740f350b020ad3bf970b63025d9fa4e7e05452a94da161696159, matching the source_sha256 field in outputs/nhl_rebuild_2025/NHL_REBUILD_REPORT.json. In scripts/rebuild_nhl.py lines 116–124, the rebuild reads NHL_Results in both cached-value and formula modes and numbers data rows starting at Excel row 2. The stored workbook includes that worksheet. Use its physical Excel row numbers for the 360-entry row map. This verifies workbook identity and addressing. Individual source cells still need reconciliation against the ledger, including away/home reversals. Bookmaker capture time remains unknown. Other worksheet names include Kelly Criterion and Bet Strategy, potential leads for method recovery that require separate authority verification.

### Cell reconciliation on the mapped games

Reading NHL_Results in cached-value mode reproduced every complete pair in the mapped cohort. Moneylines use R:S (338/338), puck lines use Q for the signed away handicap and O:P for the two prices (312/312), and totals use T for the line and U for the slash-delimited over/under prices (360/360). Normalize parentheses around signed American prices, Unicode minus and even-money tokens according to the archived parser. Match the physical game ID on each normalized source row and apply its recorded reversal flag before comparing. All 360 mapped games have a zero reversal flag, so the reversed-orientation case has no test coverage here. Across 1,010 comparisons there were zero numeric mismatches. This closes the cell-level transcription check for this cohort. The underlying snapshots still carry unknown capture times.

### Game matching for recovered quotes

Compare the recovery index against all FINAL or OFF regular-season and playoff games in the pinned modern_nhl_schedule.json for season ends 2023 through 2025. Both sets have 4,198 unique physical game IDs and identical membership. Every ordered away/home abbreviation pair and parsed UTC start instant agrees. These are two representations in the same archive.

League date plus ordered away/home abbreviations uniquely identifies all 4,198 games within this cohort. Ordered teams alone leave 4,156 games in repeated matchups. The UTC start instant alone leaves 2,471 games sharing a start. A recovered record with a verified league date and both teams can therefore be matched to a candidate game before checking the bookmaker event ID, full response, market-side ID and pregame capture time.
