# Historical NHL strength, recent form and week provenance

December 28, 2026, 11:49–11:59 p.m. Central. PR #80 base a05392fd8040ae661ac67f47c90d002b74e33147. Main a49a4a255f3df1a775e8b55cc466081980d8decd.

**All 301,346 field checks matched the V3 master.** The largest numeric difference was below 5.01 × 10⁻¹⁰. One recorded week depends on a financial worksheet column. Keep that value for faithful historical reproduction and flag it for any new training study. The archived results do not establish when the spreadsheet was filled.

## Evidence and chronology

The [Gambling cleanup chat](https://chatgpt.com/c/6ac3c3ed-89fc-83ea-9ed1-6499f435de94), turn 1bf89def-f7c5-4fc3-b969-f799fee87eb0, records the week-eight SRS switch. The workbook and apply_dataset_conventions.py implement recorded-week priority, elapsed-week fallback and official playoff exceptions. See the [original conversations and training sources](2026-12-29-nhl-original-training-sources.md). The [previous V3 replay](2026-12-29-nhl-v3-full-replay.md) checked model output using supplied features. This run regenerated 46 identifiers, time fields and inputs per game directly from the schedule and worksheet evidence.

Use the NHL start time converted to America/New_York, which reproduces all 6,551 master dates. The schedule's separate game_date field differs in 249 cases. Start with 1,200 warmup games in 2019–20. For every date from January 13, 2021 through June 17, 2025, compute all inputs before appending any scores from that day. Use earlier results only as history for later games. Track games, wins, win percentage, rest, back-to-backs, goals for and against over the last five and ten games, last appearance, pregame strength, prior-season rating and the change from the latest pregame snapshot at least seven days earlier. Missing history remains missing. No current-game outcome enters its features. No forecast was graded on historical test outcomes or the current prospective holdout.

Fit home-minus-away margins directly with least squares. Use regular-season games only for strength, include playoffs in recent form and center league ratings. Add five units of weight per team toward the preceding season's unpenalized rating for the pregame fit. Map Arizona to Utah. The archived rule gives a missing prior zero goal differential, including Seattle's first early-season games. This is a rating input, never a probability default.

| Season | Games | Recorded week | Prior-season SRS | Switch if elapsed week used | Higher-rated side reversed |
|---|---:|---:|---:|---:|---:|
| 2020–21 | 952 | 417 | 668 | 339 | 79 |
| 2021–22 | 1,401 | 1,350 | 322 | 10 | 4 |
| 2022–23 | 1,400 | 304 | 338 | 21 | 5 |
| 2023–24 | 1,400 | 0 | 326 | 0 | 0 |
| 2024–25 | 1,398 | 59 | 314 | 0 | 0 |

The [370 changed games](../reproduction/nhl-2026-12-04/v3_history_diagnostics.csv) have an average absolute rating-gap difference of 0.535 goals. Washington at New Jersey on November 26, 2022 had the largest change. The home-minus-away gap moves from −1.029 under recorded week 7 to +0.995 under elapsed week 8. Three 2021 dates contain both regular-season regimes, March 28, April 8 and May 11. No game among the 218 verified Bovada boards switches. Earlier training rows can still affect a fitted model. No statistical change was applied to the original release.

The first rank check revealed four disconnected groups among the 31 teams on the 2020–21 regular-season schedule. Centering the entire league alone leaves three free offsets. The minimum-norm solution centers each group separately and reproduces the archive. Among 322 prior-season inputs at game level in 2021–22, 76 games paired teams within one group, 225 compared teams from different groups and 21 included a missing Seattle prior. The 225 cross-group comparisons depend on the centering convention. [Annual verification](../reproduction/nhl-2026-12-04/v3_history_annual.csv)

## Week exceptions

Of 2,654 worksheet rows, 1,031 contained literal weeks and 1,621 contained reproducible date formulas. One used a non-date formula and one had a broken reference. Exclude the 153 rows without a physical game ID from game assignment and collapse duplicate rows only after checking week consistency. This yields 2,130 unique recorded weeks. Retain 97 distinct official playoff games marked week 90.

- **Winnipeg at Toronto, April 15, 2021.** Cell B159 uses IF(D159>0,1,0). D is labeled Net $ and D159 references E159. The cached week is 1. The eight other worksheet rows dated April 15 use week 3. Both weeks select prior-season strength. The elapsed week is 14 and would use current strength instead, moving the home gap from −0.027 to +0.147. The formula alone does not prove that a result entered the forecast. Its pregame availability is unverified. Do not infer settlement or cash performance.
- **St. Louis at Carolina, November 13, 2021.** B731 contains a broken reference. The master explicitly falls back to elapsed week 5.
- Of 210 formulas using another row's relative date, 209 could be compared with the corresponding row's own date. A mechanical substitution changes eight values, including two that become invalid week zero. Row 1460 lacks its own date in column C. No formula or historical record was repaired. [Exceptions](../reproduction/nhl-2026-12-04/v3_history_issues.csv) · [Game details](../reproduction/nhl-2026-12-04/v3_history_detail.csv)

## What the October 6 shadow label covers

Verified the archived definition against all 4,198 structural ML group labels. The separate October 6 OffsetLinear shadow requires regular season, week 8 or later, the Near equal direction and an absolute gap below 0.5 goals. The direction itself restricts the absolute gap to **at most 0.25**. The full description selects 666 games versus 1,256 with only phase and the broader band. Substituting elapsed week and the corresponding strength would add five games in 2022–23. This check used existing tags and no segment outcome search.

Of 47 tagged games with selected boards, four also have matching V3 ML prices and clear both timing screens. They are 2023020597, 2024020462, 2024020562 and 2024020718. Those price matches are from a different historical edition and do not supply issued forecasts. All remain blocked. [Membership counts](../reproduction/nhl-2026-12-04/v3_history_shadow.csv) · [Separate registry chronology](2026-12-29-nhl-october-registry-delivery.md)

## Verification and decision

Run python v3_history_inputs.py SEGMENT DIRECT BUNDLE using the [previous private archive paths](2026-12-29-nhl-v3-ml-validation.md#reproduction-and-next-step) and NHL_ANALYSIS_AND_AUDIT_BUNDLE.zip alongside DIRECT. BUNDLE SHA-256 dfb94dd852ab411f81c2bc52288a0dff1205e51d4a2e9d112f8533a6cc6c0d04, schedule 79ddbe13affd746bb33044494258bcd51a80018c38f933072cca6338daa260e8, master 17573bed423f4f428ce4603d868b370572abb1c9777f80c5bf8defa5f160b8a8. The [audit](../reproduction/nhl-2026-12-04/v3_history_inputs.py) checks the October 6 registry and prediction hashes. Export each JSON record array in field order to UTF-8 CSV with LF endings. Repeats agreed on all five ledgers. An initial synthetic test exposed a list-to-array conversion error for prior ratings. After correction, unittest discovery passed all 39 reproduction tests (test_*.py) and 34 scripts/research tests (test_nhl*.py). [Regression tests](../reproduction/nhl-2026-12-04/test_v3_history_inputs.py)

This is a deterministic feature and membership audit. Performance, confidence intervals, clustering, multiple comparisons, tier changes and sizing are inapplicable. The full v0.1 dispatch and time-stamped forecast evidence remain missing. Leave replay and discovery blocked. Next quantify how the 2020–21 week convention and disconnected schedule affect historical training comparisons while keeping the production model and prospective holdout unchanged.
