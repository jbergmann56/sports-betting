# October 27–28 model rankings and the stale Kings input

December 29, 2026. Began 1:32 p.m. Central. [Research PR #80](https://github.com/jbergmann56/sports-betting/pull/80) starting head 1b491577abe280f248c0b1d11fdc85f64dcd0895, main a49a4a255f3df1a775e8b55cc466081980d8decd. [Protocol](2026-12-29-nhl-oct27-influence-protocol.md).

**Removing Kings at Chicago changes none of the six rankings.** For pooled totals Brier score, it has the smallest influence of all 14 individual omissions. Giving each date equal weight instead of each game changes the puck-line ranking. October 27 and 28 favor opposite models in every comparison. Preserve Day-0, the original 14-game fitting record and the stale input flag. This experiment cannot estimate what the models would have predicted with corrected data.

## Results

First reproduced [the original two-date comparison](2026-12-29-nhl-october-kelly-cohort.md) before exclusions. Both game and summary files matched exactly. The table reports Day-0 loss minus challenger loss. Positive favors the challenger. For ML and PL this is the V15 joint family, with different labels on the two dates. For OU it is V15 Conditional Count. Brier is the sum over win, loss and push. Natural log loss uses the original 1e-12 floor. Average both sides once per physical game and market. The one totals push, Florida at Winnipeg, remains in both main samples.

| Market and loss | Original 14 | Without LAK, 13 | Oct 27 without LAK, 9 | Oct 28, 4 | Equal dates, original | Equal dates, without LAK |
|---|---:|---:|---:|---:|---:|---:|
| ML Brier | +.006918 | +.005665 | +.009378 | −.002689 | +.004036 | +.003344 |
| ML log | +.006836 | +.005567 | +.009627 | −.003570 | +.003714 | +.003029 |
| PL Brier | −.010389 | −.005880 | −.021599 | +.029486 | +.001573 | +.003944 |
| PL log | −.012122 | −.007089 | −.023423 | +.029663 | +.000414 | +.003120 |
| OU Brier | +.023229 | +.023421 | +.053605 | −.044493 | +.002913 | +.004556 |
| OU log | +.031430 | +.034788 | +.075134 | −.055988 | +.005205 | +.009573 |

[Both models' losses and daily breakdown](../reproduction/nhl-2026-12-04/oct27_influence_summary.csv) · [All 168 omission contrasts](../reproduction/nhl-2026-12-04/oct27_influence_omissions.csv) · [Influence ranks and ranges](../reproduction/nhl-2026-12-04/oct27_influence_impact.csv).

Omit each game from both models in all markets in turn. With equal game weights, zero of 84 omissions reversed a ranking. For totals Brier, the 13-game gain ranged from +.014213 to +.038458. With equal weights per date, 17 of 84 reversed a ranking. By Brier and log respectively, ML reversed 1 and 1 times, PL 4 and 5, OU 4 and 2. Toronto at Seattle was the sole game whose removal reversed both equal-date moneyline comparisons. These are correlated diagnostics on the same games.

Enumerating four possible sign flips of two whole dates gives a two-sided sensitivity p-value of 1.00 in every original and LAK-excluded comparison, also 1.00 after Bonferroni correction across six measures. This assumes date-level sign symmetry. Two adjacent dates are insufficient for reliable inference. No holdout, evidence of equivalence, market edge or sizing conclusion follows.

## Original and later inputs

- **October 27 first freeze.** Verified the same 60 Day-0, 20 V15 count and 60 joint contracts against their source records. Only the first two and the 40 joint ML and PL contracts enter that day's comparison. The joint totals are separate. The [recovered feature file](2026-12-29-nhl-feature-vintage-results.md) and all ten joint input goal means agree. It missed LAK's previous game. The saved joint ML and PL outputs agree with the candidate fields across all 40 sides. The joint manifest describes a mean constraint and a separate ML adjustment. The original joint engine remains absent, so the link to the file cannot quantify a probability change or prove that each ML output depended on the missed game.
- **Day-0.** The original manifest and October 28 scoring manifest share coefficient digest 32461fb1adf0e3dfa8ede4e2109522f6b00465bd7f2c94b8bc2a181c28e42437. The recovered Day-0 scorer, ae1f9c5bf3b26deb5b421a235c14bbb28a259429edfa198db422f05265107579, takes games and coefficients. Its ML, PL and OU scoring uses market terms, without the rolling history file. The original October 27 manifest pins the coefficients but does not independently identify the original engine bytes. There is no evidence Day-0 used the stale file.
- **Later October 27 revision.** Code digest 56c51cfdf32f1cc7024fa8231ce4c74311739f33c5d846cb3282dd3d0ab4032f. The three recorded results appended to the 184-game history reproduce the subsequent 187-game receipt byte for byte. The script passes that history to V15 and the resulting means to the joint function. The [11-game display](2026-12-29-nhl-oct27-delivery.md) adds Buffalo at San Jose. The actual revised output file is unverified, so exclude it and the separate BetUS ten. No comparison of unverified prices.
- **October 28.** The 198-game history contains the prior three results. The archive carries forward a byte-identical October 27 candidate table. Its joint wrapper uses tie and empty-net parameters from the earlier table with new game inputs. Preserve the distinct V15_JOINT_ANCHORED_RESEARCH label. The joint module SHA-256 240db4cd6a868296a223148de7ce0bd4bc1f66b7b00020688267319bb6ca4472 is still missing. All four matchups enter the paired analysis. The eight PL V1 rows without a forecast remain excluded.

[Matchup and inclusion ledger](../reproduction/nhl-2026-12-04/oct27_influence_coverage.csv). None of the 14 games becomes independent validation of the posterior that used them. No new probabilities, stakes, historical prices, economic returns or daily application changes.

## Reproduction

The [read-only audit](../reproduction/nhl-2026-12-04/oct27_influence.py) pins both original comparison files, feature evidence, display ledger and protocol. Private inputs from [the earlier cohort](2026-12-29-nhl-october-kelly-cohort.md) and recovered feature directory are required. Reopened the [Gambling historical sources](2026-12-29-nhl-original-training-sources.md) and Gambling Model overview. See also the [serialized registry verification](2026-12-29-nhl-champion-binary.md). The original dispatch remains missing. Keep v0.1 replay and discovery blocked. The [current watch](2026-12-29-nhl-prospective-watch.md) stays sealed.

From docs/research/reproduction/nhl-2026-12-04, 18 tests passed before evidence generation. All 20 [influence](../reproduction/nhl-2026-12-04/test_oct27_influence.py) and [registry](../reproduction/nhl-2026-12-04/test_champion_binary_audit.py) tests passed with the output checks added. All seven output digests reproduced.

```text
python -m unittest test_oct27_influence test_champion_binary_audit -q
python oct27_influence.py "$HOME/Documents/ChatGPT/Gambling/outputs" --save
python champion_binary_audit.py "$HOME/Downloads" --save
python dec29_native.py "$HOME/Documents/ChatGPT/Gambling/outputs" C:/Github/Sports-Betting/data
python market_coverage_registry.py C:/Github/Sports-Betting/data/gambling.sqlite
```

SQLite SHA-256 2e2ba9cda3f8f965daf844a11dc63c300ed4c26b6ee49d7da9b64920c457ac20. From root, `python -m unittest discover -s tests -p "*pre2023*.py" -q` passed four tests and `python -m unittest discover -s tests -p "test_nhl_run_pins.py" -q` passed eleven.

From repository root, `python -m unittest discover -s docs/research/reproduction/nhl-2026-12-04 -p "test_*.py"` passed 660 tests and `python -m unittest discover -s scripts/research -p "test_nhl*.py"` passed 34. Staged scope, local links, pregame ledger and `git diff --cached --check` passed. Registry audit command `python -m unittest discover -s tests -p "test_nhl*registry*audit.py" -q` passed ten tests. Verification completed at 1:42 p.m. Central.
