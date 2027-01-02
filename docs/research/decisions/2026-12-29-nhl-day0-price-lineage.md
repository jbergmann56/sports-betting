# Which prices did Day-0 actually use?

December 29, 2026, 12:48-12:55 a.m. Central analysis. [PR #80](https://github.com/jbergmann56/sports-betting/pull/80) at 8d74efc57f9a59c77cbf0314837893c276c71070, main a49a4a255f3df1a775e8b55cc466081980d8decd.

**All 20,470 sides match the raw V13 market fields, source labels, no-vig probabilities and Day-0 grouping rules.** On 14 of 313 games the choice of historical moneyline source changes the puck-line group even with identical puck-line prices. This matters when comparing earlier workbook models with the later Day-0 fit.

## Which edition and which test set?

Reopened the [Gambling cleanup, progress and archived NHL Model conversations](2026-12-29-nhl-original-training-sources.md). The cleanup handoff names the October 7 direct ML V3 master. The progress handoff requires chronological, market-specific comparisons with source tracking. The archived original research also discusses aggregate SRS. This audit concerns individual games only.

The [November benchmark](2026-12-19-nhl-day0-2025-fold-coverage.md) contains the expanded October Day-0 generator. Its mkrows reads the raw V13 fields. The observed controls in that archive, the November 12 golden fixture and the live SQLite source catalog are byte-identical. The generator restricts to regular season games and uses both prices, a valid line for PL/OU and the ML pair for PL strength. The implementation of the [Day-0 router](../../../legacy_models/nhl_day0/day0_production.py) reproduces every segment assignment. No results, returns or later predictions were used to select records.

| Season ending | Original role | ML pairs | PL pairs | OU pairs |
|---|---|---:|---:|---:|
| 2021 | Development | 866 | 866 | 0 |
| 2022 | Development | 1,312 | 1,311 | 1,262 |
| 2023 | Development | 1,311 | 300 | 301 |
| 2024 | Development | 1,310 | 0 | 13 |
| 2025 | Original holdout | 1,312 | 12 | 59 |
| All | | 6,111 | 2,489 | 1,635 |

The 10,235 pairs represent 6,111 unique games. The 6,551-game master includes 435 playoff games excluded by design and five regular games without a complete control market. All 2,766 sides from the 2025 cohort enter the later full-history fit. They cannot independently validate it. The separate 2025 rolling fit trains through 2024. This extends the [earlier overlap audit](2026-12-19-nhl-november-rollout-training-overlap.md) by identifying the actual lines, prices and versions used for each group.

## From the October 6 archive to the later masters

[Breakdown by season, market and source](../reproduction/nhl-2026-12-04/day0_price_sources.csv). Use one pair per game and market. Compare all 6,551 IDs, roles, game types, league dates, ordered teams, season and analysis week across three masters. Compare price and line fields numerically and keep source changes separately.

- **ML.** Of 6,111 pairs, 2,171 retained their source and prices. Another 3,601 were absent earlier. Among 339 workbook pairs replaced by SportsbookReview, 316 changed price and 23 had the same values at a different source.
- **PL.** Of 2,489 pairs, 2,482 retained prices and lines, and seven were added from the unspecified-book archive. ML and PL share a source and row identifier on 2,083 games. Eight use separate workbook rows and 398 have different source labels. Matching rows alone do not establish simultaneous capture.
- **OU.** Of 1,635 pairs, 1,621 retained the original source and values. Seattle at Vegas had only a valid Over in the original. The remaining 13 were first present among these editions in V13. All selected ML and PL values and sources agreed between V3 and V13.

### Why the moneyline source affects puck lines

On the 313 games with a documented workbook ML predecessor and unchanged PL inputs, compare the stronger team's no-vig win probability to 65% using each ML pair. Require the original ML and PL to share a workbook row. Preserve the other 85 cross-source games as untested for this comparison. [Game-level comparison](../reproduction/nhl-2026-12-04/day0_pl_source_comparison.csv)

Ten games moved below the threshold and four moved above it, 14/313 (4.47%) overall. Thirteen were development games from 2022-23. Philadelphia at Edmonton on October 15, 2024 moved from 65.812% to 64.473% in the original test cohort. The original line in row 2629 was itself calculated from the workbook ML. All 12 test PL games use different ML and PL sources. Eleven have [formula-dependent lines](2026-12-29-nhl-workbook-market-origins.md), including one with formula-dependent prices too. Removing all cross-source games leaves zero test PL games in 2025.

### Three totals provenance issues

[Exception register](../reproduction/nhl-2026-12-04/day0_total_exceptions.csv)

1. Seattle at Vegas, November 9, 2021. U707 literally reads EVEN/-1. The control carries the Workbook label, although the Under at -110 came from SBR-12467. Keep the original gap open. [Prior reconciliation](2026-12-29-nhl-price-totals-replay.md)
2. All 13 games on March 2, 2024. V13 lists a SportsbookReview historical totals page. V3 has no pairs there. V13 retains missing-market status and zero line eligibility in its older audit fields. The expanded generator reads the populated raw fields. A single date accounts for the entire 2023-24 totals sample. There is no verified Bovada capture in these records.
3. Buffalo at Pittsburgh, October 16, 2024. T2630 and U2630 contain 9.5 at +125/-165. The controls use those raw values and the high-total group. The separate V13 inference fields replace the outlier with 6 and inferred prices. Do not substitute the inferred line or certify the raw workbook line as a main-market quote.

## Reproduction and decision

[Verifier](../reproduction/nhl-2026-12-04/day0_price_lineage.py) and [tests](../reproduction/nhl-2026-12-04/test_day0_price_lineage.py). The previous [411-source inventory](2026-12-26-nhl-live-catalog-registry-search.md) still hashes to 99104af094e369df9cd3cafc575e60bd5d737f13e983e3ad0b1ec987b3e34d25. Controls SHA-256 4b6119a04f2b4129b4fda4e3511d5c5b3dc9b083ed5368cf2d52c42a28be8b15. Raw V13 SHA-256 ae2b264667e91ea1fc16e2b35ca9f840ff8624750cd6d84bc5f65ee10ae5df12. Expanded generator run_day0_expanded.py in nhl_rebuild/day0_recovered/expanded has SHA-256 c55c5b56a9f8578d6af68d08de491c25b2009e9202d9f5307f6a56a88a28da3f. The verifier pins the October 6 master, V3, workbook and router separately. Reproduce from the research reproduction directory.

```python
from pathlib import Path
from day0_price_lineage import inputs, audit
root = Path.home() / 'Documents/ChatGPT/Gambling/outputs'
results = audit(*inputs(Path('C:/Github/Sports-Betting/data/gambling.sqlite'),
                        Path.home()/'Downloads', root/'NHL_RESEARCH_20261205_RECOVERED'))
for name, body in results.items():
    assert Path(name).read_text(encoding='utf8') == body
```

Repeated runs agreed. LF SHA-256 for the source counts, PL comparison and OU exceptions respectively.

```text
bfe17386f3929ec7f0fc8dc67581f2594fae09981bb5d5d6404fe56b5ec70459
7fe11b912f6a62103be528894be0dbbb9e6f08e6156db167adce30bd05b69a80
445d704c80102ef3fdd3dcb5227ea791ec7565aed813618140a6c16222a3c1ea
```

Both checkout commands passed, 74 and 34 tests. A separate display query initially requested away instead of away_abbr. Correcting the field verified Philadelphia at Edmonton. No source or result edits were required.

```text
python -m unittest discover -s docs/research/reproduction/nhl-2026-12-04 -p "test_*.py"
python -m unittest discover -s scripts/research -p "test_nhl*.py"
```

This is a complete enumeration of frozen inputs. No performance test, sampling interval, clustering or multiplicity correction applies here. No live or native holdout grading, quote repair, promotion, sizing or cash inference. The original v0.1 rules, dispatch and verified forecast issuance remain unresolved. The [next protocol](2026-12-29-nhl-day0-forward-protocol.md) sets chronological, week-clustered market-relative comparisons for the separate rolling archive. [Prospective coverage](2026-12-29-nhl-prospective-watch.md) is unchanged.
