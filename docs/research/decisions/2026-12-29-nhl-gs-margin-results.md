# Grand Salami V13 margin validation on 178 regular-season dates

December 29, 2026, 1:30-1:37 a.m. Central analysis. [PR #80](https://github.com/jbergmann56/sports-betting/pull/80) base a4cd0b4f073b127e2a2763ceb3f0ae03922b3a7c, main a49a4a255f3df1a775e8b55cc466081980d8decd. Applied the [protocol](2026-12-29-nhl-gs-margin-protocol.md) committed before this analysis.

**Keep current authority unchanged.** The reconstructed V13 margin distribution had lower average loss on all three measures than a pooled historical distribution. All intervals include zero. The largest point of concern is that V13 assigned 55.69% to home wins against 60.67% observed. This is historical model validation with previous exposure to the test season. It cannot establish a tradable advantage, a settlement rule or a new tier.

## Results

Each league date has equal weight. Negative differences favor reconstructed V13. Paired 95% intervals use 28 Monday-start calendar weeks with cluster sums of centered differences, finite-cluster correction and 27 degrees of freedom. Pointwise intervals and two-sided Holm-adjusted p-values over the three losses are reported separately. [Detailed summary](../reproduction/nhl-2026-12-04/gs_v13_tests.csv) and [one row per date](../reproduction/nhl-2026-12-04/gs_v13_dates.csv).

| Loss | Dates | V13 | Pooled | Difference | 95% interval | Raw p | Holm p |
|---|---:|---:|---:|---:|---|---:|---:|
| Ranked probability, full margin | 178 | 3.57037 | 3.62144 | -0.05107 | -0.18473 to +0.08259 | .440 | .440 |
| Home, tie, away Brier | 178 | .49728 | .51496 | -.01767 | -.04130 to +.00596 | .137 | .410 |
| Decisive home log | 169 | .63887 | .65864 | -.01976 | -.04729 to +.00777 | .152 | .410 |

Omitting each calendar week in turn kept the primary difference negative, ranging from -0.07603 to -0.02939. Those overlapping estimates do not provide independent replications. The conditional log score excludes the nine ties and divides the home probability by total decisive mass. No nonfinite losses. All nine single-game dates remained in the evaluation.

| Aggregate final | Count | Observed | V13 mean | Pooled mean |
|---|---:|---:|---:|---:|
| Home ahead | 108 | 60.67% | 55.69% | 55.02% |
| Tie | 9 | 5.06% | 5.64% | 5.64% |
| Away ahead | 61 | 34.27% | 38.67% | 39.34% |

The mean home-minus-away margin was +2.360 goals compared with +1.621 predicted by V13. Calibration gaps are descriptive. These are aggregate final scores including overtime and the recorded shootout goal. No grading of a sportsbook contract. We still lack historical aggregate-specific grading terms. [Earlier settlement audit](2026-12-22-nhl-gs-post-regulation-scope.md).

## Training and provenance

Reopened the [Gambling cleanup, progress and archived NHL Model conversations](2026-12-29-nhl-original-training-sources.md) and cross-checked the [Grand Salami research history](https://chatgpt.com/c/6b260128-c3d4-83ea-bdd8-8810b2aec754). A separate request for the related Grand Salami Model Work chat timed out. No result relies on that chat. The [November 14 reconstruction](2026-12-22-nhl-nov14-margin-replay.md) establishes numerical agreement at displayed precision. It does not establish original scorer identity or issuance on the historical dates.

Fetched [96 NHL club schedules](../reproduction/nhl-2026-12-04/gs_v13_clubs.zip) from 07:32:56 to 07:33:21 UTC. [Receipt manifest](../reproduction/nhl-2026-12-04/gs_v13_receipts.json) preserves each URL, independent receipt time and response hash. Each of 3,936 regular games appeared in both clubs' schedules. Matched the complete ID sets, ordered teams, start, date and scores against V13. All were final. The evaluation season includes 1,041 regulation, 194 overtime and 77 shootout finals. Zero incomplete dates or identity and result conflicts.

- Training used 2,621 ML-eligible games on 360 dates, October 7, 2022 through April 18, 2024. Missing training ML on 2022020485, 2023020691 and 2023021164 remains blocked. Five opening fallbacks and 2,616 latest consistent pairs. For 2022020949 the SportsbookReview event start is 20:00 UTC on February 26, 2023 and both clubs and V13 give 20:30 UTC. Retained and flagged this training input to preserve the documented fit. Event time does not certify quote time.
- The original holdout designation covers October 4, 2024 through April 17, 2025 here. All 1,312 regular games on 178 dates matched their source starts and prices. The 1,296 latest consistent observations and 16 opening fallbacks (13 dates) represent historical individual-game inputs. The source has no verified first-start availability for any of the 178 complete sets. On 167 dates, 917 games in total began after that date's first game. The [four separate same-capture Bovada comparisons](2026-12-22-nhl-v13-archived-spread-replay.md) used their own quotes. There is no new comparison with direct spread or moneyline prices here.
- [Game ledger](../reproduction/nhl-2026-12-04/gs_v13_games.csv) links the 3,933 eligible games to unique observation IDs and page hashes. Replayed the six-book selection, verified source URL, sides, snapshot and edition against the October 7 direct package, and checked the stored no-vig away probability to 1e-12. No substitutions or new quotes. All playoff games excluded by design.

## Method and verification

Frozen bins use right insertion at .35, .45, .55 and .65 on the stored away no-vig probability. Counts were 489, 754, 684, 494 and 200 in training and 215, 421, 312, 296 and 68 in evaluation. Clip training away margins at +/-12 (none exceeded nine). Add 100 pooled observations per bin in proportion to the global margin distribution. Convolve constituent distributions under independence and change sign for home margin. Compare with the same number of unconditioned draws from the pooled histogram. No refits or tuning. The ranked score sums squared CDF errors at integer thresholds. Three-way Brier sums all three squared errors.

The [second calculation](../reproduction/nhl-2026-12-04/gs_v13_crosscheck.py) used home-margin histograms, frequency-domain multiplication and the expected absolute distance identity for ranked probability. All 356 distribution scores, three-way probabilities and applicable conditional losses matched within 1e-10. The week membership matrix, leave-week-out means, standard errors, p-values and Holm calculations agreed within 1e-12. This checks the arithmetic on the same verified inputs.

### Reproduce

Run the [analysis](../reproduction/nhl-2026-12-04/gs_v13_margin.py) from docs/research/reproduction/nhl-2026-12-04 with the preserved private sources. All SHA-256 checks for text reports use LF.

```python
from pathlib import Path
import gs_v13_margin as v
from gs_v13_crosscheck import check
root = Path.home() / "Documents/ChatGPT/Gambling/outputs"
games = v.load(Path.home() / "Downloads", root / "NHL_RESEARCH_20261205_RECOVERED")
check(games, *v.evaluate(games))
for name, body in v.render(games).items():
    assert Path(name).read_text(encoding="utf8") == body
```

| Artifact | SHA-256 |
|---|---|
| V13 input NHL_DB_DAY0_MARKET_COMPLETE_AUTH_V13.csv | ae2b264667e91ea1fc16e2b35ca9f840ff8624750cd6d84bc5f65ee10ae5df12 |
| NHL_ML_DIRECT_RECONSTRUCTION_PACKAGE_V3.zip | 508bde322897706e25da16e6ccc4f13c4c863caa06382a3cee9e6be10ac65bd2 |
| Club schedule archive | 509b1af1f5b9b201a2729e81100fd51d4b51a8682b1b1cb7c54fcec17b0da9c4 |
| Receipt manifest | db8a42eca28e8302457b2dcd2aa72cb4427f78160dd719ce116d5d0c42b9929e |
| Protocol | bcf20c45d5405514680f189f3327ab3e89cf98ec21a4b0e7fdabb5033dc34831 |
| Game ledger | d5632cf9cdcc2064a538053446f5610ae91d8b6d24e93917c83d62636d12a3f7 |
| Date scores | d9f9a85386de54bf7a6cf03b546e897fbcce63e005ec6ad73eb3ad6d4039a321 |
| Paired tests | cb70c8ec1de09f9009e8e4444b67619ab19e4d1ff7af86520b0dc9a6ccfa002f |

[Eight new tests](../reproduction/nhl-2026-12-04/test_gs_v13_margin.py) cover club conflicts, bin boundaries, shrinkage and season separation, sign and convolution, discrete tails, ties, impossible outcomes, clustered uncertainty and incomplete dates. From the checkout, 107 reproduction tests and 34 scoped research tests passed with no failures.

```text
python -m unittest discover -s docs/research/reproduction/nhl-2026-12-04 -p "test_*.py"
python -m unittest discover -s scripts/research -p "test_nhl*.py"
```

[Pregame watch](2026-12-29-nhl-prospective-watch.md) remains separate. No native outcomes opened. Frozen v0.1 replay and dependent discovery remain blocked on dated definitions, conventions, dispatch and pre-quote issuance. No production, staking, cash or daily application changes. Next, [test V13 bias and within-date dependence](2026-12-29-nhl-gs-dependence-protocol.md).
