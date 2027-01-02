# Which earlier NHL market fields survived into V3 and V13?

December 29, 2026, starting 7:43:56 a.m. Central. [PR #80](https://github.com/jbergmann56/sports-betting/pull/80) head 531e1d79d325908df9255be7ea5779c62a78d2cd, main a49a4a255f3df1a775e8b55cc466081980d8decd. [Pregame watch](2026-12-29-nhl-prospective-watch.md).

**Keep the original 1,086 cells blank.** Later editions populated 57 of them. The archive supplied a different total for one Under price and a different source for the only new two-sided totals control. Neither is eligible as an original price repair. The remaining 1,029 fields stayed empty in the raw columns of both later editions. No newly verified board.

## What the sources contain

Revisited [Cleanup NHL Dataset Modeling, Continue NHL Model Progress and archived NHL Model](2026-12-29-nhl-original-training-sources.md). The cleanup handoff points to the later direct V3 master. Compared the original gap export to the October 6 clean master, source workbook payload, original 2,809-row SportsbookReview archive extract, direct V3 and raw Day-0 V13 columns. Verified all 1,009 official results against both clubs in the [63 archived schedules](../reproduction/nhl-2026-12-04/pre2023_official_schedule_manifest.json). All are in the development period, season ends 2021–22. The 2024–25 historical test and current native holdout were not evaluated.

The [field ledger](../reproduction/nhl-2026-12-04/gap_edition_fields.csv) has one row per physical game and missing field. The 339 earlier blanks are tagged to avoid double counting. The remaining **666 Over and 16 Under gaps span 667 games** because 15 games lack both sides.

- Of the 666 Overs, 651 already had an archive line and Under, six had only a workbook line, and nine lacked the line. The source extract has just one odds value beside each opening or closing total. The original rebuild assigns the closing value to Under. It explicitly leaves Over empty. All 990 retained archive line and Under pairs, including the earlier 339, match that closing value. The [publisher orientation check](2026-12-29-nhl-publisher-orientation.md) cannot establish the other side.
- Of the 16 Unders, six later values arrived with their lines, five agree on line with a separate workbook source, one conflicts on line and one combines two sources at the same line. The other three are withheld for two conflicting finals and one incomplete team identity.
- The original team map did not recognize SeattleKraken, NY Islanders or Tampa Bay. Matched these aliases to SEA, NYI and TBL only in a separate audit using league date, both ordered teams and official final. All 57 later values match the corresponding archive numbers on 16 games. Each V3 source number minus the zero-based extract index equals 10,869. The offset is a cross-check after matching. It does not authenticate a bookmaker or timestamp.
- Kept two conflicting scores, a missing home team on July 7, 2021 and Washington at Calgary's home puck-line price of 17 excluded. Workbook row 1265 names Seattle at the Rangers on February 2, 2022. Its 3–2 score also differs from the official 3–0 at the Islanders. Do not attach it to the Islanders game.

| Field family | Original blanks | Later populated | Still blank | Affected Day-0 control pairs |
|---|---:|---:|---:|---:|
| ML prices | 20 | 14 | 6 | 6 |
| PL line and prices | 36 | 24 | 12 | 7 |
| Total line | 9 | 6 | 3 | 0 |
| Over | 1,005 | 0 | 1,005 | 0 |
| Under | 16 | 13 | 3 | 1 |
| All | 1,086 | 57 | 1,029 | 14 |

These are later raw field counts. Calculated and hybrid model inputs are excluded from coverage. The 57 values include no replacement by the six-book direct ML ledger. See the [separate ML repair check](2026-12-22-nhl-pre2023-ml-repair-overlap.md).

## Two incompatible totals records

**Montreal at Tampa Bay, June 30, 2021 (2020030412).** Workbook row 491 has 5.5 with blank odds. Extract index 1405 and [publisher rows 1898–1899](../reproduction/nhl-2026-12-04/publisher_orientation_games.csv) show a close of 5.0. V3 records SBR-12274 as the source of Under +100 while retaining the original 5.5. V13 carries the same combination and a hybrid field. Keep this price excluded for 5.5. No Day-0 price control uses it. This playoff game predates the [V15 Count V6 fit](2026-12-29-nhl-v15-count-training.md).

**Seattle at Vegas, November 9, 2021 (2021020191).** The original text in workbook row 707 is EVEN/-1. The second token is invalid American odds. The retained Over at even money and the unspecified-book closing Under −110 from extract index 1598 appear together in V3 and V13. The frozen Day-0 controls include that mixed pair. V15 Count V6 includes the game and uses V13's line and fair Over feature. Preserve the historical fit and exclude the pair from claims about a simultaneous market.

The [independent Bovada observation](../reproduction/nhl-2026-12-04/pre2023_gap_observed_under_2021020191.json) is Over EVEN and Under −120 at 5.5, captured November 10 at 00:48:40 UTC, 7,880 seconds before scheduled start. Event 9385688, market 173693065, prices 9054289160 and 9054289161. Verified all 120 sides in four retained responses for 20 games, including status and identifiers. Only this game intersects the gaps. The observed Under cannot complete the undated workbook row.

## Model boundaries and next step

Across the 1,009 games the V13 classification is 1,002 hybrid, four observed and three inferred. The hybrid rows have a populated calculated Over alongside a blank raw Over. All 53 hybrid games in the 5,599-game V15 fit come from this cohort. None supplies a two-sided Day-0 OU price control. V15 membership indicates exposure to a game's transformed totals inputs. It does not imply use of that game's ML or PL prices. Preserve the original controls and authorizations.

Next trace the generation of the 53 hybrid fair Over inputs and the single mixed pair to the dated reconstruction code before any sensitivity test. Leave v0.1 and dependent discovery blocked pending the complete dated rules, endpoints, missing-feature handling, dispatch and forecast receipts matched to verified pregame prices. The current Drive filename checks found no NHL registry, composite or v0.1 match. No odds imputation, model scoring, significance test, promotion, sizing or P&L in this deterministic provenance audit. Confidence intervals, clustering and multiplicity are inapplicable to exact field comparisons.

## Reproduction

From the [research directory](../reproduction/nhl-2026-12-04/gap_edition.py) with the original private files and preserved responses in Gambling/outputs/NHL_WAYBACK_COUPON_RECOVERY run

```powershell
python gap_edition.py "$HOME/Documents/ChatGPT/Gambling/outputs" "$HOME/Downloads"
python -m unittest test_gap_edition -q
```

Two executions gave the same ledger. [Six focused checks](../reproduction/nhl-2026-12-04/test_gap_edition.py) passed. Repository-root `python -m unittest discover -s tests -p "*pre2023*.py" -q` passed four checks. Original gap digest e6599ac39b42d1ee48f526929fcc63e9f25acbb34a5dd97fc227feed4a40cb03. Archive extract SHA-256 878c961c544c1b291c1f0dae1649e876b42452a4bacfc6ed1d16f40d6edb8a1d, V3 master 17573bed423f4f428ce4603d868b370572abb1c9777f80c5bf8defa5f160b8a8, V13 master ae2b264667e91ea1fc16e2b35ca9f840ff8624750cd6d84bc5f65ee10ae5df12, LF-normalized ledger a45fa4a9122634d4e2f923b816ee40b80a79f7b5871f0d1eab5c1f319a12c3ac.

From repository root, `python -m unittest discover -s docs/research/reproduction/nhl-2026-12-04 -p "test_*.py"` passed 364 tests and `python -m unittest discover -s scripts/research -p "test_nhl*.py"` passed 34. Staged scope, local links, pregame ledger and `git diff --cached --check` passed. Registry audit command `python -m unittest discover -s tests -p "test_nhl*registry*audit.py" -q` passed ten tests. Verification completed at 7:52 a.m. Central.
