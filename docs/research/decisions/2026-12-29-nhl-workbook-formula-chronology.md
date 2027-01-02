# What entered the original NHL model from the October workbook?

December 29, 2026, from 3:56 a.m. Central. [PR #80](https://github.com/jbergmann56/sports-betting/pull/80), starting head 4b637506479684bea15c2e011bfe552264a9b206 and main a49a4a255f3df1a775e8b55cc466081980d8decd. Consulted the [Gambling historical source map and the three original conversations](2026-12-29-nhl-original-training-sources.md). Extended the [12 matched rows](2026-12-29-nhl-edition-24h-workbook.md) to the entire shared formula block and checked chronology across the full archived prediction table. This audit uses no outcome scoring.

**The original clean master excluded the ambiguous puck lines for all 22 games.** A home −1.5 line in the unpriced forecast table is a fixed diagnostic. All 22 later moneyline repairs came from a separate multi-book archive. None establishes a timed Bovada model forecast.

## From the workbook to forecasts

- Checked worksheet rows 2597–2618, October 8–12, 2024. These 22 unique official game IDs exactly match the flagged source rows. All share Q2597's formula 1057, cached +1.5 and blank R/S, Date2 and Time. Literal O/P prices and the calculated Q value survive in the normalized source record. The original rebuild script marks the missing-ML spread rows ambiguous at line 188 and disallows ambiguous PL selection at line 326. This calculation differs from the [next 11 formula-derived rows](2026-12-29-nhl-workbook-market-origins.md) where the blank-input condition does not apply.
- Verified the master, base history, 88 forecast rows and 66 scoring-board rows. All 22 games have four tracks each. The three outcome tracks are unpriced. In nhl_validation/segment_nhl.py, lines 146 and 153 assign home −1.5 and Over 6.5 for unpriced evaluation. The fourth track uses actual workbook totals, nine at 6, nine at 6.5 and four at 5.5. The Over and Under price orientation agrees through every layer. Only OU has a price-specific forecast. Original workbook times remain unknown.
- NHL-ML-DIRECT-V3-2026-10-07 retains those totals, leaves PL blank and supplies a later ML pair for each game. Rechecked all 132 SportsbookReview observations against game dates, starts, teams, IDs, common source URL and page digest, selection rule and earlier source ledger. Of six candidates per game, 131 passed the consistency filter. Game 2024020022 retained five. The selected books were DraftKings 8, BetMGM 6, FanDuel 4, BetRivers 3 and Caesars 1. The five original page hashes are archive metadata. We did not independently retrieve those historical pages or use the repaired pairs as Bovada prices.

[22-row crosswalk](../reproduction/nhl-2026-12-04/workbook_formula_trace.csv), SHA-256 9d404a529fdc8886c13aef08e8b6414bfdc7ce32d7758d31b46ef25ed17933cf. The separate_bovada_ou_matches field counts exact totals with qualifying clocks.

## All 57 archived game observations

Count a game once per retained capture and use the same event and response hash for all three markets. Multiple games can share a response. The following checks are numeric comparisons only. Match both American prices in the stated order, treating EVEN as +100.

| Check | Game observations | Distinct games |
|---|---:|---:|
| Workbook total line equals archived OU | 49 | 22 |
| Line and both OU prices agree | 34 | 20 |
| Exact OU after required input timing | 20 | 12 |
| O/P equals away/home ML | 31 | 20 |
| O/P equals away/home ML alongside exact OU | 29 | 20 |
| O/P equals the PL price pair in either order | 0 | 0 |
| V3 selected ML equals Bovada ML | 0 | 0 |

The 29 simultaneous comparisons occur in three captures. Eight were on October 7 at 18:11:30 UTC, 14 on October 9 at 13:40:22 UTC and seven on October 9 at 18:11:16 UTC. The unmatched games were 2024020003 and 2024020004. Five O/P pairs also equal OU prices in one order or the other. One O/P comparison matched ML in reverse. These coincidences support investigating the workbook layout, but do not prove a bookmaker, market or issue time.

Fourteen exact OU comparisons on eight games predate required team results. Only four of the 20 timing-qualified comparisons are the original selected edition. Eligibility of the other captures cannot change those selected records. [57-observation ledger](../reproduction/nhl-2026-12-04/workbook_formula_editions.csv), SHA-256 2a52bb645a5f14bb4ff0d45913a18234dcb9b21025a2a04433c421f8c50dc308. Link to the [original market pairs](../reproduction/nhl-2026-12-04/edition_market_pairs.csv) on game, capture, response digest and event to retrieve both side and price IDs and source receipts.

## Chronology of every forecast record

Extended the [earlier first-record check](2026-12-22-nhl-structural-registry-overlap.md). Against 4,198 official regular-season and playoff games, checked all 13,604 game-track keys, the exact track set implied by original eligibility fields, ordered teams, phase, scheduled start, week origin, feature cutoff, both teams' latest earlier league dates, SRS source seasons and price orientation. No mismatch. All base fit, base calibration and prediction fit labels end in the preceding season. The schema-selection label is 2023 throughout. These checks do not supply independent training-time receipts.

| Original stage | Forecast rows | Price-specific rows | Archived forecast keys | Structural matches across editions | Common timing matches |
|---|---:|---:|---:|---:|---:|
| 2022–23 schema selection | 5,102 | 902 | 69 | 31 | 28 |
| 2023–24 forward validation | 4,200 | 0 | 279 | 155 | 145 |
| 2024–25 inspected historical test | 4,302 | 108 | 334 | 174 | 173 |

The archive subset has 654 outcome and 28 price-specific forecast keys on 218 games. The 31 schema-selection matches must be kept out of forward validation. No price-specific track spans both post-selection seasons. All 1,010 original price records have unknown workbook capture times. None of the 682 keys supplies verified forecast delivery. The [fixed next comparison](2026-12-29-nhl-structural-calibration-protocol.md) uses only 326 structural contracts in the two later seasons at the original selected quotes. It excludes all additional editions. No v0.1 rule execution or segment discovery.

[18 stage/track counts](../reproduction/nhl-2026-12-04/track_chronology_summary.csv), SHA-256 e0c235b32e63973a9a1c7701b43a270a9e14c46c851b9784ae788aea5cafd591. [682-key audit](../reproduction/nhl-2026-12-04/track_chronology_archive.csv), SHA-256 803f892688d0cdd565b801a2142e46ef62d2e8ffd8ab7cc1f53190efa8d4c439.

## Reproduction

Pinned [workbook, rebuild code, original segment package and ML repair hashes](../reproduction/nhl-2026-12-04/workbook_formula_trace.py). Original segment ZIP cf369649bcd18e23375f5903d1bcb89d38db06e0208b00d4a5539d344913ab96. Original clean master 9eeb84d9a7a201380aa6118c14bfa03b59330172ee6ddbc351041274c2cb341f. No archived code executed. In the reproduction directory ran the following commands twice with identical ledger hashes.

```powershell
python workbook_formula_trace.py "$HOME/Downloads" C:/Users/jberg/Documents/ChatGPT/Gambling/outputs
python workbook_formula_editions.py "$HOME/Downloads/NHL_ANALYSIS_AND_AUDIT_BUNDLE.zip"
python track_chronology.py "$HOME/Downloads/NHL_SEGMENT_CHAMPION_CHALLENGER_PACKAGE.zip"
```

The first [independent timing test](../reproduction/nhl-2026-12-04/test_workbook_formula_trace.py) expected every capture in a smaller, earlier ledger. Corrected the test to reconstruct the prior game by team and season from both clubs' schedules, check the stored end minute against the physical game and compare it separately with each actual capture. All 57 checks passed with no eligibility change. `python -m unittest test_workbook_formula_trace -v` passed three tests and `python -m unittest test_track_chronology -v` passed two, including changed prices, mismatched identities and future dates. See [full run verification](2026-12-29-nhl-gs-empirical-mean-results.md). No promotion, selection tests, cash inference, sizing or operational changes.
