# Expected versus observed home wins on matched native and publisher forecasts

December 21, 17:04 UTC. PR #80 base c4e5faf. Check whether the four forecasts on the two previously matched slates assigned enough total probability to home wins. Each probability counts once per physical game. Sum home probabilities on each league date, compare with official wins, then divide the pooled difference by 17 to obtain the mean forecast minus observed frequency. A neutral probability of 0.5 is the fixed baseline. This descriptive calibration check complements the earlier Brier and log losses. It does not estimate a calibration slope.

| Model | Dec 19 expected (5 observed, 9 games) | Dec 20 expected (5 observed, 8 games) | Combined expected (10 observed) | Mean probability minus observed, percentage points |
|---|---:|---:|---:|---:|
| Day-0 ML V1 | 4.809 | 4.475 | 9.283 | −4.22 |
| Week 8 Structural | 4.735 | 4.406 | 9.141 | −5.05 |
| PuckCast game-day | 4.736 | 4.517 | 9.254 | −4.39 |
| MomentumNHL game-day | 4.842 | 4.413 | 9.255 | −4.38 |
| Neutral 50% | 4.500 | 4.000 | 8.500 | −8.82 |

All four models undershot the realized count on each date; each was within one home win overall. With only two adjacent dates inside the same calendar week there is no credible between-week uncertainty interval. No model was refit, selected or promoted. The exploratory comparison is outcome-only, without price or portfolio inputs. Continue on broader calendar coverage before interpreting the realized shortfall as persistent bias.

## Reproduction and cutoffs

Run the December 20 and two-date moneyline report blocks as described at commit 67b904e. Their immutable input references and hashes pin the Day-0 release NHL-ML-DAY0-V1-2026-10-25, Week 8 Legacy SegmentChampion research forecasts, both external publisher snapshots and official scores. December 19 native run completion remains uncertified. December 20 native export was preserved at 13:55 UTC ahead of the first included start at 18:00 UTC; publishers were captured at 08:16 UTC. Ottawa at Chicago lacked a native forecast. Exact publisher binary identities remain unavailable. Append:

```python
for model in next(iter(pred.values())):
    blocks = []
    for forecasts, results in [(p19, final19), (pred, final)]:
        observed = sum(int(results[g]["home_goals"]) > int(results[g]["away_goals"]) for g in forecasts)
        expected = sum(ps[model] for ps in forecasts.values())
        blocks.append((len(forecasts), observed, expected))
    print(model, blocks, sum(e-o for n,o,e in blocks)/sum(n for n,o,e in blocks))
```

Verified both prior replays, these date-level calculations and 30 scoped tests (python -m unittest discover -s scripts/research -p "test_nhl*.py" -q). A dated NHL export/receipt filename search in the repository and Gambling project did not find a qualifying December 21 native file at 17:04 UTC. All five external pairs remain enrolled. Next check for a timestamped native pair before each game and grade after official finals.
