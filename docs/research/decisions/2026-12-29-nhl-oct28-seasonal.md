# October 28 seasonal totals and V15 reconstruction

December 29, 2026, 2:33–2:39 a.m. Central. [PR #80](https://github.com/jbergmann56/sports-betting/pull/80) at 96ce83858a6676d237528caef421814903aebffb. Main a49a4a255f3df1a775e8b55cc466081980d8decd. [Current pregame coverage](2026-12-29-nhl-prospective-watch.md).

**All 40 forecast rows reproduced. T0 matched all eight V15 Conditional Count V6 sides.** They represent four games, five models and two opposing sides. Day-0 had the lowest Brier and log loss that day. All four adjustments improved on T0 only in Calgary at Edmonton. The same four games were already part of the [October 29 experimental posterior training set](2026-12-29-nhl-october-kelly-cohort.md). They supply no independent evaluation of that posterior.

## Frozen forecast comparison

Use one Over, Under and Push vector per physical game. Brier is the sum of squared errors across those three categories. Log loss uses natural logs. Lower is better. The final column is T0 Brier minus variant Brier across the three games left after each possible single-game omission. Positive favors the variant.

| Model | Average goals | Brier | Log loss | Games better than T0 | Omit-one Brier gain range |
|---|---:|---:|---:|---:|---:|
| Day-0 V1 | unavailable in ledger | 0.48860 | 0.70351 | 3 | +0.01947 to +0.10265 |
| T0 / V15 Count | 6.301 | 0.53309 | 0.75950 | reference | 0 |
| T1 global scale | 6.251 | 0.54229 | 0.76953 | 1 | −0.01689 to −0.00626 |
| T4 year trend | 5.857 | 0.62512 | 0.86009 | 1 | −0.16152 to −0.04964 |
| T5 year and early season | 6.076 | 0.57699 | 0.80759 | 1 | −0.07891 to −0.03058 |
| T6 adds matchup mean | 5.953 | 0.60346 | 0.83590 | 1 | −0.12486 to −0.03533 |

[Game-level forecast and score table](../reproduction/nhl-2026-12-04/oct28_seasonal_games.csv) · [Score summary](../reproduction/nhl-2026-12-04/oct28_seasonal_summary.csv). The comparison includes one integer line with positive push probability. No game pushed. Dropping any game preserves the direction of each comparison against V15. This is a sensitivity range, not a confidence interval. One calendar block cannot support date-clustered uncertainty. The four related adjustments share inputs and games. No significance tests, selection among variants, promotion, segment search or new tiering.

## Why the trends shifted downward

The frozen T4 implementation encodes season **end** year minus 2023. For October 2026, the season ends in 2027, giving 4. The archived seasonal script supplies 4 directly. The scaling center is 0.49981 and standard deviation is 0.50000. The resulting value is 7.00038 training standard deviations above center. This reflects extrapolation from two training years. It is not a probability statement about scoring or evidence of a calendar bug.

The [year terms](../reproduction/nhl-2026-12-04/oct28_trend_terms.csv) multiply each raw rate by 0.9312 for T4, 0.9447 for T5 and 0.9321 for T6 before the intercept and other terms. The archived early-season indicator was one, consistent with the 30th day counting September 29 as day one. The 198 prior games averaged 6.258 goals. That descriptive average lacks matchup adjustments. The surviving files establish the fitted parameters and calculation, without independently verifying the original training rows.

The [Gambling training sources](2026-12-29-nhl-original-training-sources.md) were revisited, including Cleanup NHL Dataset Modeling, Continue NHL Model Progress, NHL Model and [Gambling Model overview](https://chatgpt.com/c/6adfd6ea-a168-83ea-97ca-49b504cbeaa4). The manifest records training as 2023–24. T5 and T6 parameters explicitly name the 2023 and 2024 labels and flag specification selection after inspecting 2025. The 2025 comparisons reported in message 33458362 are retrospective. No 2025 score was reclassified or counted as independent evidence.

## Reproduction and chronology

1. Use the [October package and target final receipts](2026-12-29-nhl-october-kelly-cohort.md). Private Gambling/outputs/NHL_RESEARCH_20261204/NHL_FORWARD_SCORE_AND_FREEZE_2026_10_28.zip SHA-256 5fcfd939ea528a281ab315c03023e6e3db786bf35c96120021b95b05f09c8ddf. Verify all six seasonal source digests and the original 40-row CSV digest 012130abe973ea38501459c9832fc64faf97eda30006f4e16d463489d5d98691.
2. [Reconcile the prior history](../reproduction/nhl-2026-12-04/oct28_history_sources.csv) by date and ordered teams against four official league schedule responses plus the original October 27 scoreboard. All 198 official regular-season games matched on team scores and regulation, overtime or shootout status. None omitted or added. Later official checks validate the values, without dating the original feature collection.
3. Rebuild ten features per game from the pre-October 28 history, archived prior-season SRS table and regular-season schedule. Verify game counts, rest, rolling 5/10-game offense and defense calculations, strength terms and season phase. Use the original two stored market covariates per game unchanged to reproduce the archived calculation. Their bookmaker and original capture time remain unverified. No new prices, EV, stakes, market-relative claims or historical enrollments.
4. The [replay](../reproduction/nhl-2026-12-04/oct28_seasonal.py) reads only the pinned V15 Count binary 88dde89dcd47d4264e455bbc313cc79571eaf4be3547faf9ef7ce6fd4f1166ff as bytes. It checks the release, feature order and scaler variance, then evaluates the standardized Poisson regression. The binary offsets are specific to that artifact. No archived program or serialized object is executed. Use the original scale or exponential adjustment per model. Sum Poisson masses directly for the total tails and push. All four raw means, 40 adjusted or baseline means and 120 outcome probabilities agree to 1e-12. Original Day-0 probabilities are read from its ledger.
5. The seasonal manifest records 18:43:31 UTC. Message 7b135cd6-4639-545a-8ed9-7c4ece1f2752 completed at 18:47:51 UTC and its five rounded means all match. First scheduled start was 23:30 UTC October 28. These timestamps establish pregame communication of the averages. They do not authenticate each individual forecast at bookmaker quote time. Only after the comparison of archived vectors does the replay read the target scores.
6. Private folder Gambling/outputs/NHL_OCT28_HISTORY_20261229T083502Z contains the four newly checked schedule bodies and receipts, manifest SHA-256 850ee8688d72eccf2cbdab8ba9f71621326175aa4c9135107a24ca9e2d9b3d8b. The private message extract has SHA-256 43649a7d58ff61fcd8c532dd1679fa6b455ac7c387a3dfd3f01749dad7ed7cc5.

Run from docs/research/reproduction/nhl-2026-12-04 with the private inputs. All four outputs reproduced.

```python
from pathlib import Path
from oct28_seasonal import reports
for name, body in reports(Path.home()/"Documents/ChatGPT/Gambling/outputs").items():
    assert Path(name).read_text(encoding="utf8") == body
```

LF SHA-256 for game rows, summary, official source ledger and trend terms respectively.

```text
62ad9933568c495f2d10ac0179716ca9324172a91c33ffe9230f3cff4af4cbe1
d03d99107cc06d35bc5d3e8082d50f695f8c7d6758a9ef9b71eebb9950692a34
537c49291a12166f0872cafd050ec4865b20270a3304f2fc7bca006d87f8ca56
5cc8fdb0e0c7bdbc31fd2a2fcf1e39aca11cfb3519e44d1525f1f295e2581ae5
```

The first replay stopped because T3 has three threshold-specific records. The corrected uniqueness check applies to the frozen T1 and T4 parameters and both seasonal fits. T3 stays excluded. [Six new tests](../reproduction/nhl-2026-12-04/test_oct28_seasonal.py) cover line handling, binary identity, cutoff, duplicate parameters, physical-game pairing and trend scaling. From the checkout, 160 reproduction tests and 34 scoped NHL research tests passed with no failures. Scope, watch ledger, added links and whitespace checks passed.

```text
python -m unittest discover -s docs/research/reproduction/nhl-2026-12-04 -p "test_*.py"
python -m unittest discover -s scripts/research -p "test_nhl*.py"
```

Next trace the original 2023 and 2024 estimation rows and compare the training moments for the saved V15 and seasonal parameters. Keep the 2025 results retrospective. Preserve the v0.1 replay block, the native prospective holdout and all existing releases.
