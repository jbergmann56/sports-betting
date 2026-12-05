# B1 priority 1 — conference championship coverage audit

**Audit date:** November 29, 2026 (America/Chicago)  
**Status:** Population inventory complete for the supplied 2023 schedule snapshot; historical model comparison blocked.  
**Authority:** Research only. No frozen model, tier, forecast, sizing method, or operational decision changed.

## Result

The supplied schedule snapshot contains 3,734 rows. The read-only classifier identifies 10 FBS-versus-FBS conference championship candidates, six with `neutral_site=true` and four with `neutral_site=false`. Each of these 10 rows is tagged `season_type=regular` and week 14. In the same file, bowl games are tagged postseason and include week 1, so neither the season-type field nor the week number alone defines the event population.

The matching supplied 2023 line table has 911 rows and an exact `game_id` match plus numeric spread and total for each of the 10 candidates. Its columns contain no bookmaker, separate side prices, quote receipt time, or quote-as-of time. These numeric values therefore establish line coverage only; they are not a verified historical sportsbook quote cohort. The schedule's pregame Elo fields also do not provide a complete point-in-time feature bundle. **Verified historical quotes: 0. Verified as-of feature bundles: 0. Eligible same-contract model comparisons: 0.**

The supplied legacy archive has 4,572 rows and no 2023 season. Its 2023 reconstruction staging file has 101 rows, but no populated source game-ID field, so it cannot be joined to championship candidates without an unsafe team/date inference. Both files include personal betting and dollar-result columns. They were read locally for aggregate coverage checks and were not copied into Git. No cash P&L is estimated; reconciled wager and settlement evidence was not part of this audit.

The 2023 schedule file also contains 39 rows classified as non-CFP bowls and three CFP rows, demonstrating why these populations need explicit event labeling. The candidate list and machine-readable aggregate report are in [`evidence/20261129_B1/`](evidence/20261129_B1/).

The authoritative scoring-history archive was subsequently checked for the exact Dec. 2023 window. It has no NCAAFB event, quote, or official-result rows for those games; see the [archive coverage check](AUTHORITATIVE_ARCHIVE_COVERAGE_20261203.md).

## Reproduction

Run from the repository root when the four source snapshots are available at the indicated paths:

```bash
python scripts/research/ncaafb_championship_audit.py \
  --schedule ../project_sources/06-cfb_schedules_2023.txt \
  --lines ../project_sources/05-betting_2023-1-.csv \
  --legacy ../project_sources/02-NCAAFB_DB_CLEAN-3-.csv \
  --staging ../project_sources/04-NCAAFB_MASTER_RECONSTRUCTION_STAGING-2-.csv \
  --output-dir docs/research/ncaafb/evidence/20261129_B1
```

The script refuses to overwrite existing output files. It joins only on unique exact `game_id` values, rejects missing or duplicate IDs, and retains unknown event types as unresolved. The aggregate report records input SHA-256 hashes. The candidate CSV contains identifiers, event labels, neutral status, line-presence flags and blocking reasons; it deliberately excludes private betting-history columns and does not export source odds values.

Focused tests: `python -m unittest discover -s tests -p 'test_ncaafb_championship_audit.py' -v` — 7 passed.

## Independent spot checks and limits

Primary conference or team pages independently confirm the ACC game at Charlotte, the SEC game at Atlanta, and Boise State's Mountain West game at UNLV: [ACC](https://theacc.com/news/2023/12/2/noting-the-2023-acc-football-championship-game.aspx), [SEC](https://rolltide.com/news/2023/12/3/football-no-8-8-8-alabama-upsets-no-1-1-1-georgia-27-24-to-capture-30th-sec-championship), [Mountain West](https://broncosports.com/news/2023/12/2/football-broncos-reach-the-peak-win-fifth-mw-championship). These are spot checks, not independent certification of every schedule row or a source for historical pregame quotes/features.

This is a one-snapshot inventory, not a season-wide multi-year census or a performance study. The event classifier uses explicit notes and FBS divisions; it does not infer events from week number. The numeric-line source may support a lead for recovering proper quote data, but it cannot be used here to calculate historical probability scores, ROI, or P&L. No source import into shared modeldata or accounts storage was performed.


## Connected Drive workbook inventory supplement — 2026-12-03

To check for recoverable championship-game histories outside the local SQLite archives, I reviewed the game tables in user Drive's NCAAFB workbook versions. The sampled historical `NCAAFB_DB_Gamble` files contain seasons 2018, 2020, 2021, 2022 and 2024 in their main game table; the newer `NCAAFB_DB_Excel.xlsx` version adds 2025. None of these sampled game tables contains 2023 rows. The workbook fields include lines, scores and model features, but do not establish bookmaker quote capture times or a complete feature cutoff for the historical prices.

| Workbook game table | Seasons present | 2023 game rows |
|---|---|---:|
| Sampled `NCAAFB_DB_Gamble` versions | 2018, 2020, 2021, 2022, 2024 | 0 |
| Newer `NCAAFB_DB_Excel.xlsx` version (updated 2026-09-11) | 2018, 2020, 2021, 2022, 2024, 2025 | 0 |

```mermaid
xychart-beta
    title "Season coverage in sampled NCAAFB workbook game tables"
    x-axis ["2018", "2020", "2021", "2022", "2023", "2024", "2025"]
    y-axis "Game table present" 0 --> 1
    bar [1, 1, 1, 1, 0, 1, 0]
    line [1, 1, 1, 1, 0, 1, 1]
```

The second series corresponds to the newer Excel workbook. These workbook rows are not timestamped quote snapshots, so even games in other seasons cannot be treated as exact pregame price evidence without additional provenance. The Drive review therefore does not unblock the 2023 conference-championship comparison; no rows were imported, and no model scoring or monetary performance calculation was performed.

## Next evidence needed

Recover timestamped, bookmaker-specific pregame spread/total prices and a complete point-in-time feature snapshot keyed to the exact physical game. Then extend the same classification and exact-ID join across multiple seasons, reconcile event coverage, freeze identical supported contracts for Champion, Challenger and Shadow V3, and validate out of sample before assessing segmentation. Until then, conference-championship performance evaluation remains blocked.
