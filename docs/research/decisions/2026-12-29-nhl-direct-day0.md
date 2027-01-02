# Day-0 and V15 on the same 20 November boards

December 29, 2026 from 6:32 a.m. Central. [Research PR #80](https://github.com/jbergmann56/sports-betting/pull/80) starting head 5e94b8f0a9f382c0bcb32a787c58408484109d12. Main a49a4a255f3df1a775e8b55cc466081980d8decd. [Protocol](2026-12-29-nhl-direct-day0-protocol.md) · [Watch](2026-12-29-nhl-prospective-watch.md)

**Day-0 had lower historical error on all three markets. Keep existing authority unchanged.** The primary conditional Over log loss was .678574 for Day-0 and .730018 for V15. The paired difference was −.051443 using unrounded values. The market scored .698100. Only three nearby dates contributed. Day-0 was reconstructed after outcomes were known, so the comparison cannot validate a new release or establish pregame performance.

## Matched market comparisons

Rechecked the [original training sources in Gambling and the archived NHL Model chat](2026-12-29-nhl-original-training-sources.md). Use one target per physical game per market. For ML it is a home win, for PL a home cover after adding its quoted signed handicap, and for OU an Over conditional on no push. The market reference normalizes implied probabilities from both sides of that exact main market. Mean error is predicted minus observed frequency in percentage points. Lower Brier and natural-log loss are preferable.

| Target | Method | Mean probability | Observed | Mean error | Brier | Log loss |
|---|---|---:|---:|---:|---:|---:|
| Home win | Market | 52.87% | 55% | −2.13 | .247134 | .689017 |
| Home win | Day-0 | 53.21% | 55% | −1.79 | .243409 | .680774 |
| Home cover | Market | 48.44% | 40% | +8.44 | .222030 | .636088 |
| Home cover | Day-0 | 48.40% | 40% | +8.40 | .219259 | .630472 |
| Over | Market | 50.53% | 85% | −34.47 | .252474 | .698100 |
| Over | Day-0 | 52.10% | 85% | −32.90 | .242748 | .678574 |
| Over | V15 | 49.03% | 85% | −35.97 | .268259 | .730018 |

There were 11 home wins, eight home covers and 17 Overs. On the nine integer totals, Day-0 expected .982 pushes, V15 expected 1.437 and none occurred. Retaining push mass in the three-way score gives .730541 for Day-0 versus .808281 for V15. The two-sided market prices alone do not determine push mass. V15 was evaluated on totals only. No secondary challenger was compared.

## How much does one date matter?

Each entry is Day-0 log loss minus the comparison method. Negative favors Day-0. Equal weighting of dates gives the lone November 24 game one third of the weight.

| Comparison | By game | By date | Omit Nov 21 | Omit Nov 22 | Omit Nov 24 |
|---|---:|---:|---:|---:|---:|
| ML vs market | −.008244 | −.016105 | −.008061 | −.010294 | −.006683 |
| PL vs market | −.005616 | −.008829 | −.012694 | −.003133 | −.005341 |
| OU vs market | −.019526 | −.028682 | −.017362 | −.022819 | −.017609 |
| OU vs V15 | −.051443 | −.046878 | −.045407 | −.053104 | −.052038 |

The direction also holds for Brier. The large Over miss is common to all three methods. A higher Over estimate was advantageous in this particular sample. Fourteen games were on November 21, five on November 22 and one on November 24. Whole-date omissions do not supply independent calendar-block uncertainty. This is descriptive research with no selection tests, significance claims, tier changes, portfolio sizing or returns. No holdout outcomes opened. Do not merge these games with the [archived web comparison](2026-12-29-nhl-november-benchmark.md), which shares 19 physical games and uses different observations.

## Evidence and chronology

- The October 25 Day-0 V1 release through season end 2025 used 20,470 historical quote rows and 22 parameter groups. Scorer SHA-256 ae1f9c5bf3b26deb5b421a235c14bbb28a259429edfa198db422f05265107579, controls 4b6119a04f2b4129b4fda4e3511d5c5b3dc9b083ed5368cf2d52c42a28be8b15, parameter export 32461fb1adf0e3dfa8ede4e2109522f6b00465bd7f2c94b8bc2a181c28e42437. Python 3.11 accurate summation reproduced the archived coefficients and six historical score files. The unmodified golden replay checked 132 rows and 22 columns with maximum numeric difference below 5e-16. Its excluded date fields were verified separately for this study against the actual game and receipt records.
- Reran the [V15 verification](2026-12-29-nhl-direct-v15.md) and checked the [three full response and workbook hashes](../reproduction/nhl-2026-12-04/direct_v15_sources_verified.csv). All 120 primary price observations reconcile. Each receipt preceded both the official and bookmaker starts. Excluded alternate coupon observations and all other dates. Used the official Central slate and recorded book start. The wrapper's fixed October date and BetUS source text cannot establish provenance.
- The [matched rows](../reproduction/nhl-2026-12-04/direct_day0_games.csv) contain 60 market outcomes on 20 physical games. [All 35 metric rows](../reproduction/nhl-2026-12-04/direct_day0_metrics.csv) include each weighting and omission. The original SQLite model rows are unscored. Only V15 has recovered standalone totals exports. Independent model issue times remain unknown. Neither the reconstruction nor the exports supply a native pair.
- [November package supplement](../results/2026-12-29-nhl-package-v3-november-pins.json) adds 53 non-watch CSVs to the 22 previously pinned. [Package checks](../reproduction/nhl-2026-12-04/test_november_package.py) verify all 75 hashes and row counts. The 218 historical boards are distinct from these 20 games. The Day-0 rollout trained on 204 of those 218 historical games. Their original issuance and v0.1 replay gates stay closed. No new dated registry, exact endpoints or dispatch supplied by this analysis.
- Next use the [earlier November audit protocol](2026-12-29-nhl-earlier-november-protocol.md) to verify the November 7 retry and November 12 coupon separately. Do not use the November 6 file timestamp as an authenticated feed clock.

## Verification

From repository root run `python tests/golden/replay.py --fixture NHL_DAY0_20261112 --require-execution`. From the [reproduction folder](../reproduction/nhl-2026-12-04/direct_day0.py) run `python november_day0.py accurate` and the following command with the private source folders. Both complete executions returned identical CSV hashes. [Six comparison tests](../reproduction/nhl-2026-12-04/test_direct_day0.py) verify clocks, signs, synthetic pushes, model and price alignment and all loss calculations.

```powershell
python direct_day0.py "$HOME/Documents/ChatGPT/Gambling/outputs" C:/Github/Sports-Betting/data
```

From repository root, `python -m unittest discover -s docs/research/reproduction/nhl-2026-12-04 -p "test_*.py"` passed 310 tests and `python -m unittest discover -s scripts/research -p "test_nhl*.py"` passed 34. Staged scope, local links, pregame ledger and `git diff --cached --check` passed. Registry audit command `python -m unittest discover -s tests -p "test_nhl*registry*audit.py" -q` passed ten tests. Verification completed at 6:39 a.m. Central.
