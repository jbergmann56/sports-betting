# V3 home moneyline calibration by season phase

December 29, 2026, 12:08–12:14 a.m. Central. PR #80 base eef050790d3d8bdcd4068190f621dce4bb139b36, main a49a4a255f3df1a775e8b55cc466081980d8decd. Historical research v1.

**Keep the existing authority.** The original OffsetLinear challenger trailed MarketAnchor in both regular-season phases. Its lower playoff loss held up when removing individual teams, but the interval included zero. No test met the 5% family-wise threshold. This one previously studied season cannot establish a seasonal switch.

## Evidence and chronology

Revisited [Cleanup NHL Dataset Modeling, Continue NHL Model Progress and NHL Model](2026-12-29-nhl-original-training-sources.md). The first distinguishes the direct V3 moneyline repair from PL and OU. The latter two support keeping chronological market comparisons and seasonal calibration separate from live authorization. The [protocol](2026-12-29-nhl-v3-phase-protocol.md) was fixed before phase outcome calculations, after the [season results](2026-12-29-nhl-v3-ml-validation.md) and [training sensitivity](2026-12-29-nhl-v3-training-sensitivity.md) were known. Protocol SHA-256 b2dd44ea8f38a3daccd294650f8a13becb7910b2a71587c501788f30f13dd7fc.

- Compare archived NHL-ML-AUTH-2026-10-07 forecasts fitted through 2022–23. October 10, 2023 through June 24, 2024 supplied 1,398 eligible home outcomes from 1,400 physical games. Chicago at Buffalo and New Jersey at Buffalo lacked paired V3 prices. No 2024–25 or native holdout outcomes entered the calculations.
- Matched each forecast to the V3 master and a distinct SportsbookReview observation by game, scheduled time, teams, book, page URL and hash, selected price pair and snapshot. Repeated the original six-book selection, including two opening fallbacks. All 1,398 market probabilities reproduced within 1e−8 by normalizing implied probabilities. These historical page records have no verified contemporaneous Bovada quote or forecast receipt. The consistency filter cannot date a quote.
- Verified the original phase and feature date for all games. Team histories end before the game date. The original model uses previous-season strength through analysis week 7, then current pregame strength. The first seven model weeks overlap eight Monday–Sunday calendar blocks. Calendar weeks spanning phase boundaries enter each applicable phase separately. No pooling of phase tests as independent evidence.

## How much did the linear adjustment help?

A negative paired change means lower natural log loss for OffsetLinear. Intervals are pointwise 95% intervals using paired observations clustered by calendar week.

| Phase | Games / weeks | Market loss | Offset loss | Offset minus market | Brier change |
|---|---:|---:|---:|---:|---:|
| Weeks 1–7 | 326 / 8 | .672287 | .674333 | +.002046 [−.005201, +.009294] | +.000863 |
| Week 8 to regular-season end | 984 / 21 | .650927 | .651326 | +.000399 [−.004724, +.005522] | +.000152 |
| Playoffs | 88 / 11 | .664453 | .656884 | −.007569 [−.017707, +.002569] | −.003613 |

| Phase | Actual home wins | Market mean | Offset mean | Market slope | Offset slope |
|---|---:|---:|---:|---:|---:|
| Weeks 1–7 | 172/326 (52.76%) | 52.56% | 52.72% | 0.873 | 0.718 |
| Later regular season | 536/984 (54.47%) | 53.44% | 52.60% | 1.154 | 0.969 |
| Playoffs | 42/88 (47.73%) | 54.11% | 53.53% | 2.041 | 2.144 |

OffsetLinear nearly matched the mean home win rate early, yet had higher Brier and log loss. Its slope below one suggests the probabilities may be too spread out. Later its slope was near one but it understated average home wins by 1.87 points. During the playoffs it overstated home wins by 5.80 points. The playoff slope above one suggests too little separation among games even though the mean is high. These estimates describe two different aspects of calibration.

Fit a logistic intercept and slope to each archived forecast logit for diagnosis only. For the slope use the inverse information matrix and week sums of scores. For mean bias and paired loss use centered week sums. Apply G/(G−1) and t reference with G−1 degrees of freedom to G weeks. Holm correction covered 15 two-sided tests across three phases, two slopes vs one and two biases vs zero per phase plus one paired loss difference. The smallest nominal p was .0314 for the OffsetLinear playoff slope (95% interval 1.125 to 3.162), adjusted p .4705. All three adjusted loss p values were 1.00. Early and playoff estimates have fewer than 12 weeks. Repeated opponents and dependence across weeks further limit precision.

## Sensitivity and exploratory follow-up

Removing the two opening fallbacks on April 16 and 18 left 982 later regular-season games and a loss change of +.000398. Leaving out each book or week in turn gave the following ranges, with the original prices retained on remaining games.

| Phase | Omit one book | Omit one week |
|---|---:|---:|
| Weeks 1–7 | +.000229 to +.003863 | +.000598 to +.004294 |
| Later regular season | −.002372 to +.001888 | −.001253 to +.001369 |
| Playoffs | −.009106 to −.006495 | −.009197 to −.002784 |

The playoff result motivated a separate post hoc check of repeated matchups. OffsetLinear had lower average loss in 11 of 15 series. Weighting series equally gave −.007986. Removing each entire series in turn gave −.008548 to −.006332. Removing every game involving one team in turn gave −.010782 to −.005816. These overlapping samples describe influence only. They provide no additional independent validation.

## Reproduction and checks

Use the [private V3DIR and DIRECT definitions](2026-12-29-nhl-v3-ml-validation.md#reproduction-and-next-step) from the reproduction directory. [Analysis](../reproduction/nhl-2026-12-04/v3_phase_calibration.py) checks pinned authority and manifest, walk-forward SHA-256 6989cfc1220a52af9f463739013ff02633313ede1fc9c67a0400cf8465c70015, master 17573bed423f4f428ce4603d868b370572abb1c9777f80c5bf8defa5f160b8a8 and observation ledger a09cb6ab0922afb225cb2112595bba50672807638cf215f1699482fed8243278.

```python
from pathlib import Path
from hashlib import sha256
from v3_phase_calibration import ledgers
root = Path.home() / "Documents/ChatGPT/Gambling/outputs"
folder = root / "NHL_RESEARCH_20261204/NHL_UNIFIED_MODEL_AUTHORITY_V9_PACKAGE/nested_NHL_ML_MODEL_CURRENT_AUTHORITATIVE_V3"
direct = root / "NHL_RESEARCH_20261205_RECOVERED/NHL_ML_DIRECT_RECONSTRUCTION_PACKAGE_V3.zip"
for name, data in ledgers(folder, direct):
    assert data == Path(name).read_text(encoding="utf-8")
    print(name, sha256(data.encode()).hexdigest())
```

| Repeated output | SHA-256 with LF endings |
|---|---|
| [Phase metrics](../reproduction/nhl-2026-12-04/v3_phase_metrics.csv) | 938f2ccede70ce4ef33cc676ddf400fdad644f12d6020de9e145b18bbad28462 |
| [All 15 tests](../reproduction/nhl-2026-12-04/v3_phase_tests.csv) | 2e2b6263d89a892335b39c179de49c2eb729ffaf574729520842656c7b97c2c6 |
| [Book and week checks](../reproduction/nhl-2026-12-04/v3_phase_sensitivity.csv) | 7b4a8f43c867fb411fbb0f141862269240f1da4b2158e078d00397b87c9a92e2 |
| [Playoff follow-up](../reproduction/nhl-2026-12-04/v3_phase_playoff_influence.csv) | a77168cd3a7d75c5f200b54686b06aece6571e6e08ff310db83022c20aabf413 |

The initial join stopped on different decimal formatting of the same prices. Exact decimal equality resolved all 2,796 fields. Independent unpenalized logistic fits in scikit-learn matched all six slopes and intercepts within 1e−7. Phase-weighted Brier, log loss, forecast mean, home win frequency and bias matched both annual records within 1e−9. Repository root checks passed 50 tests with `python -m unittest discover -s docs/research/reproduction/nhl-2026-12-04 -p "test_*.py"` and 34 with `python -m unittest discover -s scripts/research -p "test_nhl*.py"`. [Regression tests](../reproduction/nhl-2026-12-04/test_v3_phase_calibration.py)

Next compare a predetermined gradual shift from previous to current team strength against the original V3 week boundary after confirming pregame availability. Continue [pregame enrollment](2026-12-29-nhl-prospective-watch.md). Original v0.1 definitions, dispatch order and timestamped issuance evidence remain unverified. Replay and dependent discovery remain blocked. No tier, release, Kelly, cash performance or application change.
