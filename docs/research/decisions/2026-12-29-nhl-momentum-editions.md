# What changed across MomentumNHL forecast editions?

December 29, 2026, 2:13–2:18 a.m. Central analysis. [PR #80](https://github.com/jbergmann56/sports-betting/pull/80) base 5443a49118e5605245a41f1c77f304a5dde188fa. Main a49a4a255f3df1a775e8b55cc466081980d8decd.

**Keep the first display for grading. Report December 28 separately when evaluating independence from the market.** All 41 pregame projections report nhl-poisson-v2.2 and zero missing inputs. Only the seven games on December 28 have populated publisher market fields. Six home probabilities equal the corresponding publisher market probabilities within 1e-12. The seventh, Edmonton at Washington, differs. The publisher's version string alone does not identify the inputs used in a specific forecast.

## Matched forecasts

Use the [five frozen pregame ledgers and original source receipts](../reproduction/nhl-2026-12-04/momentum_sources.csv) and the matching game-day PuckCast ledgers. Each game contributes one home probability. All 41 match on official ID, ordered teams and start time. Both MomentumNHL and schedule receipts preceded each start. No unmatched pregame records. PuckCast editions were captured at different horizons. Use the archived game-day editions on December 20 and 21, excluding preliminary and early PuckCast versions. The [game comparisons](../reproduction/nhl-2026-12-04/momentum_editions.csv) distinguish first observations from the later five duplicates.

Mean absolute gap below is in percentage points against PuckCast. Display uses the first published card. Raw uses the underlying published probability at higher precision. Pure uses the publisher's separate pure_home_win_prob field as an exploratory comparison. It was not enrolled for grading.

| December | Games | With market fields | Same displayed favorite | Display gap | Raw gap | Pure gap |
|---|---:|---:|---:|---:|---:|---:|
| 19 | 9 | 0 | 9 | 3.08 | 3.08 | 3.08 |
| 20 | 9 | 0 | 7 | 3.23 | 3.22 | 3.22 |
| 21 | 5 | 0 | 5 | 3.63 | 3.63 | 3.63 |
| 28 | 7 | 7 | 7 | 3.98 | 3.97 | 2.46 |
| 29 | 11 | 0 | 10 | 4.42 | 4.43 | 4.43 |
| All | 41 | 7 | 38 | 3.69 | 3.69 | 3.43 |

For the 34 games with null market inputs, the pure and raw home probabilities and totals are identical. For the other seven, the mean absolute home shift is 4.624 points and the maximum is 9.129 points at Washington. No favorite changes. All seven totals equal the midpoint of the publisher's market and pure totals within 1e-12, moving by 0.100 goals on average in absolute terms. The numerical relationships do not identify the bookmaker, quote time, model code or causal mechanism. Null fields cannot rule out other market influence. No publisher field is eligible as a historical book quote.

## Precision and update checks

- Extending the [December 19 benchmark](2026-12-20-nhl-publisher-goals-ml-consistency.md), sum independent Poisson probabilities for 0–80 goals per team and give half credit on ties. Use the full-precision published team rates. All 41 home probabilities reproduce within 1.6e-13. The omitted tail probability for each team is below 1e-23. Numerical agreement does not establish the forecasting process or predictive accuracy.
- The mean absolute display rounding difference was 0.02674 percentage points and the maximum was 0.04970 or less. For each game take the larger absolute difference in loss between the two precisions over either binary outcome. Averaging those bounds gives at most 0.000317 in mean Brier score and 0.000669 in mean natural log loss. No outcomes were needed.
- The [December 21 revision](2026-12-22-nhl-momentum-final-page-edition.md) was observed December 22 at 06:09:51 UTC, after the games. It had both publisher market fields on all five games. Four pure home probabilities were unchanged. Philadelphia's pure probability rose by 0.506 points while the high-precision published value fell by 8.719 points. The five printed cards moved by 5.52 points on average in absolute terms. The later receipt cannot establish pregame availability, even though the embedded as-of precedes scheduled starts. Exclude all five from grading.

Five date groups, only one with market fields in the first capture. Differences across groups are confounded by date and forecast horizon. This is a descriptive provenance check with deterministic bounds. No outcome test, fitted variant, inferential interval, multiple-testing family, tier change or promotion. Native Day-0 and V15 results remain sealed. The [current watch](2026-12-29-nhl-prospective-watch.md) is separate. The [Gambling cleanup, model progress and NHL Model sources](2026-12-29-nhl-original-training-sources.md) were revisited for historical context. No historical quotes or training labels were added. The frozen v0.1 definitions, routing order and pre-quote evidence remain incomplete.

## Reproduction

From docs/research/reproduction/nhl-2026-12-04 with the six original directories, run the [audit](../reproduction/nhl-2026-12-04/momentum_editions.py). It compares the raw page and schedule bytes to independently pinned receipts, verifies a separate late page against the archived comparison, checks the displayed cards and matches the PuckCast files by pinned LF hashes. For each pregame date compute 100 times the mean absolute difference of each indicated column from puckcast_home. Exclude REVISION_ONLY. Report source timestamps in UTC.

```python
from pathlib import Path
from momentum_editions import audit
for name, body in audit(Path.home()/"Documents/ChatGPT/Gambling/outputs").items():
    assert Path(name).read_text(encoding="utf8") == body
```

LF SHA-256 for momentum_editions.csv and momentum_sources.csv respectively.

```text
dec4fb0730c526f3fd36e38a50aa5e89467316ff52e0f8cee13d5233aaefa618
56a32a268435309cbf131169e985df5fabee7c2693448721e8531b9ecfe7742e
```

First replay stopped on Vancouver's prior floating-point serialization of 0.283 as 0.28300000000000003. Read the exact printed 28.3% from the original late HTML, allowing at most 1e-16 difference in the late JSON cross-check. The original file stays unchanged. Both reports reproduced. All seven [new checks](../reproduction/nhl-2026-12-04/test_momentum_editions.py) passed.

Verification from the repository root passed 143 reproduction tests and 34 NHL research tests with no failures. The scope check, added documentation links, watch ledger and staged whitespace checks also passed.

```text
python -m unittest discover -s docs/research/reproduction/nhl-2026-12-04 -p "test_*.py"
python -m unittest discover -s scripts/research -p "test_nhl*.py"
```

Next examine PuckCast version and input evidence in the archived pregame pages for these same games. Keep both original publisher forecasts and their actual receipt horizons.
