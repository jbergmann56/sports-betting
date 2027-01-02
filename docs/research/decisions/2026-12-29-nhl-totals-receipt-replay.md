# Can the historical totals be reconstructed at the quoted prices?

December 29, 2026, 12:37-12:46 a.m. Central analysis. [PR #80](https://github.com/jbergmann56/sports-betting/pull/80) at 1d97b4d79db9b177157659e19b1a5220ceabbc60, main a49a4a255f3df1a775e8b55cc466081980d8decd.

**All 12 qualifying games reproduced, with zero verified forecast receipts.** This extends the [price comparison](2026-12-29-nhl-alternate-bovada-editions.md) by testing the actual computation under a score cutoff and checking the eight new leads for dated delivery. The [October 6, 2026 challenger archive](2026-12-29-nhl-october-registry-delivery.md) postdates the October 2024 games. Its member dates cannot establish when the formula or forecasts were available.

## Comparison set and chronology

The [Gambling cleanup and progress chats and archived NHL Model](2026-12-29-nhl-original-training-sources.md) identify the master, validation roles and editions. Use the [original paired training rows](2026-12-29-nhl-price-totals-replay.md) and exclude the later mixed-source repair. Preserve all 20 October 8-12 games as original 2024-25 historical holdout. Only the input reconstruction is tested here. No target scores, outcomes or new holdout performance estimates enter the comparison.

| Screen | Capture/game observations | Physical games |
|---|---:|---:|
| Exact original line and both prices | 34 | 20 |
| Both prior team histories available | 20 | 12 |
| Of those, already matched by selected board | 10 | 4 |
| Additional matches | 10 | 8 |
| Excluded for timing | 14 | 8 |
| Verified pre-quote model receipt | 0 | 0 |

For each team, use the most recent earlier league date. Require the previous official end minute to have elapsed by capture. Nine eligible games had no prior appearance for either side that season and three had one side with a prior appearance. Rest defaults to three days and caps at five. Use the prior regular season's 1,312 finals, 82 per team, for attack and defense with Arizona carried to Utah. The five additional observations on October 7 at 18:11:30 UTC and five on October 9 at 13:40:22 UTC overlap on Colorado at Vegas and Los Angeles at Buffalo. Repeated games enter the calculation only once. No change to the original board selection.

## Rebuilding OU_price schema 0

Start with 2019-20 warmup and fit the standardized ridge and residual calibration forward through 2023-24 using 6,353 historical games. Leave every target label missing. The price adjustment uses 1,648 prior pairs, 1,347 in 2021-22 and 301 in 2022-23, with no additional pairs in 2023-24. After pushes, 1,283 + 287 = 1,570 decisive games contribute residuals from the no-vig Over probability. Apply the archived 2023 selection by phase, forecast gap band and total band with shrinkage weight 100 and minimum cell count 50.

Eleven games used 360 comparable observations within a gap group of 558 and early-season group of 591. Utah at the Islanders had seven at the narrowest level and eleven in the broader gap group. The saved fallback to 591 early-season observations matched the reconstruction. All 12 games matched the walk-forward ledger and scoring board where applicable.

| Quantity | Largest absolute difference from archive |
|---|---:|
| Forecast mean | 4.14e-10 |
| Standard deviation | 1.32e-11 |
| Over probability conditional on no push | 4.83e-11 |
| Push probability | 3.86e-11 |

Tolerance 1e-8. No performance hypothesis was tested. Confidence intervals, block clustering and multiplicity corrections do not apply to deterministic reproduction. This supplies no evidence of model superiority.

## Searching for a dated forecast

- The saved ledger explicitly records unknown capture time. The scoring board labels timing unverified and the prospective template is empty. Eight matchup searches in mail for August 1 through October 12, 2024 with bookmaker, totals, forecast or odds terms yielded no matching delivery. Of 13 candidate Drive sheets before October 12 the only NHL_DB_Gamble_2021 file was last modified January 11, 2023. NHL_Results column C ended November 27, 2022 and C2599:C2622 was empty. A bounded date search returned 100 text files with no relevant titles.
- Gambling, Downloads and main checkout filename checks for October 7-12 or the eight game IDs identified prior schedule, time and response evidence. Of 57 candidate ZIP paths, 56 were readable. None of 7,091 top-level names matched both date or ID and model, forecast, prediction or release language. NHL_ML_MODEL_CURRENT_AUTHORITATIVE_V3.zip was unreadable. The separate totals package passed all integrity checks.
- The read-only live database had no matching dates or IDs in 2 pipeline runs, 17 NHL runs or 558 scores, no external forecast rows and an earliest dated NHL release of October 25, 2026 among eight releases. Rechecked the [411-source catalog](2026-12-26-nhl-live-catalog-registry-search.md), inventory SHA-256 99104af094e369df9cd3cafc575e60bd5d737f13e983e3ad0b1ec987b3e34d25. UTF-8 and UTF-16 in both byte orders returned no matches for eight bookmaker event IDs, eight market IDs, 40 price IDs or three response hashes. Only modern_nhl_schedule.json and OBSERVED_PRICE_ALL_CONTROLS.csv matched the game IDs or dates.
- The controls CSV (SHA-256 4b6119a04f2b4129b4fda4e3511d5c5b3dc9b083ed5368cf2d52c42a28be8b15) has 20,470 rows. Of 32 sides for these games, 16 were SBR moneylines. The other 16 were workbook totals. Every totals price matched the linked side, with no timestamp or independent issue record. These searches cannot rule out delivery elsewhere.

## Verification and disposition

[Replay](../reproduction/nhl-2026-12-04/totals_receipt_replay.py) pins the package (cf369649bcd18e23375f5903d1bcb89d38db06e0208b00d4a5539d344913ab96), walk-forward file (d79c2470637b94667948698c4dabd824ee230636d16ea4121b34d651aadcf902), board (6754311dc1bc0c46ebb2ac2de4d02693032be3735ea6711f31f820d38b2def87), [exact match ledger](../reproduction/nhl-2026-12-04/alternate_bovada_totals.csv) (a4f7ffe7023981626932c35ec620dc92d277fb3259f72731e692269ee0e00a5e) and remaining inputs. Two renders agreed with the [34-row result](../reproduction/nhl-2026-12-04/totals_receipt_replay.csv) at LF SHA-256 f6e72ee954304e21a8a09981d027dd5a7f1276e9441bd1aeef85886ba7970b34. Run in the reproduction directory with the original package.

```python
from totals_receipt_replay import render, pin
from pathlib import Path
data = render(Path.home() / 'Downloads/NHL_SEGMENT_CHAMPION_CHALLENGER_PACKAGE.zip')
assert data == Path('totals_receipt_replay.csv').read_text(encoding='utf8')
print(pin(data.encode()))
```

From the PR checkout, both suites passed with 68 and 34 tests respectively, zero failures.

```text
python -m unittest discover -s docs/research/reproduction/nhl-2026-12-04 -p "test_*.py"
python -m unittest discover -s scripts/research -p "test_nhl*.py"
```

No enrollment, gap fill, promotion, staking, cash inference or daily change. The v0.1 replay and dependent discovery remain blocked by missing original definitions, conventions, dispatch and qualified issuance evidence. Next reconcile the controls CSV against the original master by source, season and validation role without reading results into model inputs. Continue the [prospective checks](2026-12-29-nhl-prospective-watch.md).
