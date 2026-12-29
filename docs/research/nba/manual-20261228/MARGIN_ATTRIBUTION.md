# MOD-01 | Why the historical margin estimates differ

December 28, 2026 Central, manual follow-up to [the preceding replay](SAME_DAY_R3_R4.md), separate from scheduled work. [Protocol](MARGIN_PROTOCOL.md) recorded before calculating attribution. [Script](../../../../scripts/research/nba_margin_attribution.py) imports the pinned structural replay helper on this branch. Call run with the two original Gambling archive paths NBA_AUTHORITATIVE_R3_20261029.zip and NBA_PREVIOUS_PRODUCTION_R4_20261030.zip. SHA-256 and shared coefficient checks passed.

## Findings and decision

The dominant source of R3’s lower retrospective margin error is the sign assigned to home minus away differences for back-to-backs, three games in four days and four games in six days. R3 reverses these three signs relative to R4. Together these account for 84.5% and 76.2% of the net mean absolute error reduction under the specified attribution. This is a model implementation finding. Whether these signs match the original training convention and generalize must still be checked independently. No live model or role change is justified.

| Season | Eligible games | R3 MAE | R4 MAE | R3 minus R4 | Schedule contribution, 95% interval |
|---|---:|---:|---:|---:|---:|
| 2024/25 | 1,319 | 11.0661 | 11.3159 | −0.2498 | −0.2111 [−0.3220, −0.0982] |
| 2025/26 | 1,313 | 11.4099 | 11.5627 | −0.1528 | −0.1164 [−0.2094, −0.0232] |

The exponentially weighted margin contributed −0.0329 and −0.0401 points. Both intervals span zero. On swapping the history files every predicted margin changed numerically, yet the contribution to mean absolute error was below 0.00003 points in each season. Among 10,224 matched game identities through June 13, 2026, 82 earlier score pairs disagree (9 in 2018/19, 36 in 2019/20 and 37 in 2021/22, eight exact home/away swaps, last on May 19, 2022). Neither target season has a disputed result. Investigate the source versions before certifying training history. The summary does not assign either release historical truth.

## Method and checks

Use the original two inspected cohorts, October 23, 2024 to June 22, 2025 and October 22, 2025 to June 13, 2026. No new observations. Exclude two stale opening games per season. Forecast all games before consuming that date's scores. Cross both original implementations and histories. Hold R4 history fixed when allocating feature effects across all six orders of three groups using shared linear weights. The history term changes the R3 engine from R4 to R3 history. This decomposition depends on the specified reference history. Resample Monday calendar weeks in pairs within each season using seed 2911 and 3,000 draws. Intervals are descriptive given prior inspection and selection. No independent postseason claim.

Both season MAEs matched the previous replay within 0.000001. The contributions reconciled for each game within 1e-10. Negative controls gave zero schedule contribution in all 617 and 621 games with no schedule differential. No new fit, probability adjustment, live score, stake, price-based return, registry change or promotion.

## Handoff

The historical attribution is complete. MOD-01 remains open with zero certified untouched pairs. Keep 65 capture games separate. Continue N28-03 membership tests and N28-04 independent post-freeze, pregame and quote evidence. Trace the original sign convention against the recovered V27 features, and reconcile 82 older scores if independent evidence permits. Preserve the separate last-night summary and current tracker. Do not repeat this attribution as a new sample.

## Aggregate output

Each estimate lists the mean and two interval endpoints, in points. Lower error is better.

```json
{
  "history_rows": 10224,
  "history_score_conflicts": 82,
  "2024/2025": {
    "n": 1319,
    "weeks": 35,
    "excluded": 2,
    "negative_control": 617,
    "swapped_history_changed": [
      1319,
      1319
    ],
    "estimates": {
      "R3": [
        11.066107952990865,
        10.394362191068307,
        11.753181585371173
      ],
      "R4": [
        11.3158674830075,
        10.636123758391715,
        12.004763046653393
      ],
      "delta": [
        -0.24975953001663417,
        -0.3664931663233274,
        -0.1355926332624346
      ],
      "schedule": [
        -0.21110545230125635,
        -0.3219564807026804,
        -0.09817744720083087
      ],
      "ewma": [
        -0.032888016793726445,
        -0.09277101003912684,
        0.006595702801820343
      ],
      "remaining": [
        -0.005740437635697984,
        -0.019074548303726697,
        0
      ],
      "history": [
        -0.00002562328595338587,
        -0.00004963031853405964,
        -0.000004425535875953603
      ]
    }
  },
  "2025/2026": {
    "n": 1313,
    "weeks": 34,
    "excluded": 2,
    "negative_control": 621,
    "swapped_history_changed": [
      1313,
      1313
    ],
    "estimates": {
      "R3": [
        11.409893619208209,
        10.950367205215386,
        11.83457873834476
      ],
      "R4": [
        11.562709687016692,
        11.086560142216474,
        11.974503580323514
      ],
      "delta": [
        -0.15281606780848478,
        -0.25784357282110393,
        -0.05230418975965693
      ],
      "schedule": [
        -0.11637996567967292,
        -0.20939448813444994,
        -0.02315896164795597
      ],
      "ewma": [
        -0.04011302964355286,
        -0.0994401397454856,
        0.0034283124784204072
      ],
      "remaining": [
        0.003674888027048503,
        0,
        0.01212369118804523
      ],
      "history": [
        0.0000020394876925415623,
        -4.716681073693709e-7,
        0.000004629421445754011
      ]
    }
  }
}
```
