# Can the original NHL totals be recovered from visitor and home rows?

December 29, 2026. PR #80 starting head 5f005b4461809c442af642293e833ff6368a8bc5. Consulted the [original Gambling and NHL Model sources](2026-12-29-nhl-original-training-sources.md). **No authorized price repairs.** The publisher's visitor row agrees more often with a labeled Over than a labeled Under in the comparison below. Both orientations occur, and the source workbooks lack a side key, bookmaker identity and observation times. Do not apply a majority rule to the missing Over prices.

## Source controls

Verified the archived [publisher receipts](../reproduction/nhl-2026-12-04/sbro_publisher_manifest.json) and original [clean master](../results/2026-12-22-nhl-segment-archive-identity.json) with SHA-256 9eeb84d9a7a201380aa6118c14bfa03b59330172ee6ddbc351041274c2cb341f. Each file in the publisher manifest has separate capture and retrieval times. These describe file retrieval. A line's original observation time is unknown.

Both publisher files have one visible sheet. The OpenOU and CloseOU headers span two columns each. No hidden rows, hidden columns, cell comments, formulas, named ranges or custom number formats resolve a side. The shared strings and closing price style do not distinguish Over from Under. A separate search for publisher-specific field definitions did not establish a mapping. Generic examples of sportsbook displays cannot certify this archive.

Matched 2,353 unique games from seasons ending 2021 and 2022 by date and ordered teams to both publisher rows. Rechecked date, teams and scores against both clubs in the [63 official schedules](../reproduction/nhl-2026-12-04/pre2023_official_schedule_manifest.json). All original master finals agree. Of 1,347 original Workbook pairs in 2021–22, one publisher result conflicts. Excluded that game from the comparison. No result-based sorting, return calculation, model fit, holdout test or tiering.

## Two labeled prices at an identical line

Require both publisher lines equal the original total and all four prices valid American values. A match requires equality of both prices. Equal pairs fit either orientation. Keep opening and closing comparisons separate. The Workbook's capture time is unknown. These figures measure agreement of numbers across sources, without identifying the original bookmaker.

| Publisher columns | Controls | Line differs | Invalid at same line | Visitor matches Over only | Visitor matches Under only | Either | Neither |
|---|---:|---:|---:|---:|---:|---:|---:|
| Open | 1,346 | 285 | 1 | 274 | 50 | 58 | 678 |
| Close | 1,346 | 224 | 8 | 288 | 46 | 41 | 739 |

The [earlier gap audit](2026-12-22-nhl-gap-publisher-open-close.md) found 990 retained line and Under matches. Reconfirmed those 990 on this full master. All lack an original Over, including the malformed visitor value a100. The other 16 incomplete original totals also remain separate. **All 1,005 missing Over prices and 1,086 original missing market fields overall remain unresolved.** No new Bovada record.

## Additional score discrepancy

The publisher reports Detroit 1, Buffalo 0 on January 17, 2022, rows 1174–1175. The [official NHL game summary](https://www.nhl.com/scores/htmlreports/20212022/GS020682.HTM) and both archived club schedules confirm Detroit 3, Buffalo 2 in overtime. This game sits outside the [original two discrepancies in 1,009 games](2026-12-29-nhl-pre2023-final-discrepancies.md). The expanded comparison now finds three publisher conflicts in 2,353 games. Keep the correct original score.

## Reproduction

From docs/research/reproduction/nhl-2026-12-04 run [the layout and comparison audit](../reproduction/nhl-2026-12-04/publisher_orientation.py) against the private archives. Two runs returned identical hashes. [Four tests](../reproduction/nhl-2026-12-04/test_publisher_orientation.py) passed, including the comparison against the original missing-field ledger.

```powershell
python publisher_orientation.py "$HOME/Downloads/NHL_SEGMENT_CHAMPION_CHALLENGER_PACKAGE.zip" "$HOME/Documents/ChatGPT/Gambling/outputs/NHL_SBRO_PUBLISHER_20261218"
python -m unittest test_publisher_orientation -v
```

| Artifact | SHA-256 |
|---|---|
| [Layout](../reproduction/nhl-2026-12-04/publisher_orientation_layout.csv) | f8ce197978946176b5519693927e4771bc164063e8da2b6aaeaf48d20078cbe1 |
| [All source rows](../reproduction/nhl-2026-12-04/publisher_orientation_games.csv) | 2103c35e912679b83e99a80df6c4cd691d55a6272f75bcda29b5fd11d8ebab77 |
| [Comparison](../reproduction/nhl-2026-12-04/publisher_orientation_summary.csv) | 32086924451d10464be73939520fb0d7702cb9e03bb2199c076615388c448613 |

New evidence would need to identify the original side and source, including a timed receipt with event and side identifiers for a bookmaker comparison. See the [run report](2026-12-29-nhl-structural-anchor-results.md) for controls and the next model test.
