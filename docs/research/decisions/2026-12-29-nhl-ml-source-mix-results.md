# Does bookmaker selection explain the week 8 moneyline reversal?

December 29, 2026, 1:23-1:27 a.m. Central analysis. [PR #80](https://github.com/jbergmann56/sports-betting/pull/80) base 3f8302a66555b2a787648bfac715e5044faf43d4, main a49a4a255f3df1a775e8b55cc466081980d8decd.

**The result held when we gave each book the same share across seasons and phases.** Day-0 had lower early loss and V3 had lower later loss in all four 2023-24 comparisons and zero of four in 2024-25. Removing DraftKings in the earlier sensitivity analysis also removed 474 games from the test season. Retaining those games and fixing the shares did not restore the reversal. Keep the current model assignments. There is no basis here for a week 8 switch or a bookmaker rule.

## Source and cutoff checks

Applied the [prespecified audit](2026-12-29-nhl-ml-source-mix-protocol.md) after reviewing the [original cleanup and model conversations and file map](2026-12-29-nhl-original-training-sources.md). Verified the direct V3 ZIP and master against those digests. SportsbookReview observation ledger SHA-256 a09cb6ab0922afb225cb2112595bba50672807638cf215f1699482fed8243278. Rebuilt the [earlier comparison](2026-12-29-nhl-common-ml-results.md) and [historical test](2026-12-29-nhl-ml-replication-results.md) and matched their eight reports. These compare the October 7 V3 moneyline paths with two Day-0 research histories. The paired checks retain the ordered teams, official final, common selected price, observation ID, league date, analysis week and exclusive cutoff.

- 2023-24 development validation used history through 2022-23 for fitting. Retained 1,310 regular games after excluding 88 playoff games and missing ML for 2023020691 and 2023021164.
- 2024-25 original test used history through 2023-24 for fitting. Retained 1,312 regular games after excluding 86 playoff games. This season had already been examined. The separate prospective outcomes remain sealed.

## Selection was usually tied

The [trace](../reproduction/nhl-2026-12-04/ml_source_trace.csv) links 2,622 games to 360 source page digests. Found 15,714 of 15,732 potential book rows. The selector retained all six books for 2,553 games, five for 34, four for 14, three for 15 and two for six. It used 2,604 latest consistent pairs and 18 opening fallbacks. Neither edition establishes the availability of a pregame Bovada quote.

Replayed the original plausibility and consistency checks. Both American prices must have magnitude at least 100 and combined implied probability between 0.98 and 1.25. Latest no-vig home probabilities must be within 0.08 of the median plausible opening probability. Fewer than two retained latest pairs trigger the opening fallback. The original calculation chose the nearest probability to the median with floating-point arithmetic and the order below for identical distances. All original selections matched.

| Book in priority order | Observed | Retained | Among nearest | Selected | Unique nearest |
|---|---:|---:|---:|---:|---:|
| DraftKings | 2,622 | 2,595 | 1,196 | 982 | 7 |
| FanDuel | 2,622 | 2,588 | 906 | 509 | 5 |
| BetMGM | 2,618 | 2,612 | 1,257 | 521 | 5 |
| Caesars | 2,612 | 2,598 | 1,107 | 294 | 4 |
| bet365 | 2,620 | 2,610 | 1,336 | 172 | 7 |
| BetRivers CO | 2,620 | 2,598 | 624 | 144 | 5 |

With the same candidates and exact fractions, only 33 selections were unique. On 541 games all nearest books gave the same probability. On 2,048 games the nearest set included different probabilities. With an even number of candidates the two middle probabilities are equally distant from their midpoint. In 505 cases the original choice differed from the first exact nearest book in priority order. All 505 remained equally close. Another book matched the selected no-vig probability on 899 games, including 894 exact two-price matches. The [coverage table](../reproduction/nhl-2026-12-04/ml_source_coverage.csv) separates these counts. No prices or attributions changed.

## Loss differences using all games

Mean single-home log loss for V3 minus Day-0. Positive favors Day-0. Early covers weeks 1-7. Fixed weights are each book's pooled selected count divided by 2,622. The mix column measures the contribution of changing book shares to the observed late-minus-early change.

| Season ending | V3 | Day-0 | Early | Late | Mix | Fixed early | Fixed late |
|---|---|---|---:|---:|---:|---:|---:|
| 2024 | OffsetLinear | short | +0.002310 | -0.000772 | -0.000167 | +0.001729 | -0.000876 |
| 2024 | OffsetLinear | expanded | +0.003595 | -0.000994 | -0.000394 | +0.002585 | -0.001115 |
| 2024 | SegmentChampion | short | +0.000732 | -0.000930 | -0.000203 | +0.000459 | -0.000952 |
| 2024 | SegmentChampion | expanded | +0.002017 | -0.001153 | -0.000430 | +0.001316 | -0.001191 |
| 2025 | OffsetLinear | short | -0.000978 | -0.001975 | -0.000071 | -0.001118 | -0.002099 |
| 2025 | OffsetLinear | expanded | -0.000514 | -0.001921 | -0.000027 | -0.000668 | -0.002084 |
| 2025 | SegmentChampion | short | +0.000335 | +0.001251 | +0.000036 | +0.000272 | +0.001276 |
| 2025 | SegmentChampion | expanded | +0.000799 | +0.001304 | +0.000081 | +0.000722 | +0.001291 |

All six books are present in every phase. Weight each book's change by its average phase share. Add the share change multiplied by its average phase loss difference. The two sums reproduce each observed change within 1e-12. The mix term pointed in the same direction as the change in all eight cases and accounted for 5.43-13.56% in 2023-24 and 1.89-16.01% in 2024-25. [Eight comparisons](../reproduction/nhl-2026-12-04/ml_source_decomposition.csv) and [48 book contributions](../reproduction/nhl-2026-12-04/ml_source_components.csv).

An independent check identified the nearest set via the middle order statistics for every game and verified all 16 fixed-share means to 1e-11 using per-game weights of pooled book count divided by 2,622 times the reciprocal of its phase-specific count. This descriptive accounting cannot isolate bookmaker effects from the games selected. No new significance tests, clustering claims or tier decisions. The earlier paired intervals and multiplicity controls still apply to their original comparisons.

## Reproduction

Run in docs/research/reproduction/nhl-2026-12-04 with the preserved local inputs. [Analysis](../reproduction/nhl-2026-12-04/ml_source_mix.py) and [six regression tests](../reproduction/nhl-2026-12-04/test_ml_source_mix.py).

```python
from pathlib import Path
import hashlib
root=Path.home()/'Documents/ChatGPT/Gambling/outputs'
folder=root/'NHL_RESEARCH_20261204/NHL_UNIFIED_MODEL_AUTHORITY_V9_PACKAGE/nested_NHL_ML_MODEL_CURRENT_AUTHORITATIVE_V3'
recovered=root/'NHL_RESEARCH_20261205_RECOVERED'
downloads=Path.home()/'Downloads'
from ml_source_mix import load,render
games,trace=load(Path('C:/Github/Sports-Betting/data/gambling.sqlite'),downloads,recovered,folder)
results=render(games,trace)
for name,body in results.items():print(name,len(body.splitlines())-1,hashlib.sha256(body.encode()).hexdigest())
for name,body in results.items():
    assert Path(name).read_text(encoding='utf8') == body
```

Reproduced LF SHA-256 for trace, coverage, decomposition and components respectively.

```text
ac70cdd295f48cb95e47b55732f503c3779bffdfda848c95f35c6cbeb5ff5238
7a6752b08bbe36e5504e88869acbdcc433e080b558a53fd1769795d5565cb5ed
5bcac75c8d34c29d3078e1041d0a29725aac5631ad31e95e900ca0492b406882
4625e272db8d5fe5dda7f37927cb547e4a76480cad99f6441046c9b952e8b28b
```

From the checkout, 99 reproduction tests and 34 research tests passed.

```text
python -m unittest discover -s docs/research/reproduction/nhl-2026-12-04 -p "test_*.py"
python -m unittest discover -s scripts/research -p "test_nhl*.py"
```

[Prospective watch](2026-12-29-nhl-prospective-watch.md) unchanged. Original v0.1 definitions, conventions, dispatch and pre-quote issuance remain unverified. Replay and dependent discovery stay blocked. No release, application, authorization, cash or sizing changes. Next, [evaluate the reconstructed V13 Grand Salami margin distribution](2026-12-29-nhl-gs-margin-protocol.md).
