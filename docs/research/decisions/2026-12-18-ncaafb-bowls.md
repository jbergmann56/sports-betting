# Postseason model decision, December 18, 2026

**Keep the original rules.** The win and margin candidates merit additional
forward observation. Reject the fitted total as a replacement. Research ID
`NCAAFB_BOWLS_SRS_PFPA_20261218_R1` has no production or wagering authority.
There is no change to R13, model registration, historical EV, or actual cash.

## What the historical results can establish

The question was whether regular-season features generalize to the first
postseason game played by each school. The input was 160 separately timestamped
[ESPN FBS scoreboard](https://site.api.espn.com/apis/site/v2/sports/football/college-football/scoreboard?dates=2025&seasontype=3&week=1&groups=80&limit=500)
responses covering ten seasons. Each season uses completed FBS vs FBS games
in regular weeks 1–15 with an audited set of conference identifiers.
The 2020 season was excluded for schedule disruption. The exploratory 2014
download had a missing season field and is excluded from the study.
No week 16 regular game enters training. The fixed 15-week window can omit
Army–Navy in longer seasons. Canceled games and repeat playoff participants
are excluded. All target scores are blank when calling the verified R13
feature computation. The midpoint between the last regular start and the
first postseason start separates the populations, with at least a 24-hour
gap required. These are later ESPN observations and retrospective features.

The training set contains 274 games in 2015–2019 and 2021–2022. Fitting
finishes and the coefficients are saved before evaluation on 119 games in
2023–2025. Each held-out game contributes once. No hyperparameter search
was run. The R13 source calculates slope and the scoring average PFPA.
Strength is a sum-to-zero least-squares rating on away-minus-home points,
adjusted by 2.5 for home advantage on non-neutral fields.

### Candidate results

| Outcome and loss | Baseline | Candidate | Seasons improved |
|---|---:|---:|---:|
| Margin, mean absolute error in points | 13.5321 | 13.1868 | 2 of 3 |
| Total, mean absolute error in points | 13.8962 | 14.0693 | 1 of 3 |
| Away win, Brier score | 0.244856 | 0.243390 | 2 of 3 |

The baseline margin uses the regular-season strength differential, the total
uses frozen PFPA and the win benchmark uses the training away win fraction.
The margin fit uses strength and slope without an intercept. The total fit
is an intercept and PFPA. The separate away win logistic fit uses strength
and slope with a unit L2 penalty and no intercept. Its mean predicted away win
rate was 46.75% against 38.66% observed. Away/home ordering at neutral sites
can be nonrandom. Interpret that calibration gap conservatively.

A separate evaluator matched all 119 predictions within 1e-10 and checked
the outcome of each against the archived ESPN response. Across three season
clusters the mean loss changes for margin, total and win were −0.3371,
+0.1778 and −0.00174 respectively. Exhaustive resampling of three seasons
with replacement produced ranges [−0.8214, +0.4511], [−0.1011, +0.4155]
and [−0.01784, +0.01433]. These small-sample ranges cross zero. The three
outcomes and five thresholds are exploratory comparisons, with no claim of
statistical significance or meaningful evidence for promotion.

### Market-specific decisions

- Only one held-out game reached absolute standardized slope 1.243.
  Seven reached 0.75, with four directionally favorable margin residuals
  relative to strength. Neither count includes the priced underdog gate.
  Lowering the threshold has insufficient evidence.
- The wider total candidate tested every game and increased total error.
  Retain the existing restricted PFPA Under rule, zero adjusted Kelly and
  research-only label. Error in predicted points does not yield cover EV.
- The Week 12 moneyline reconstruction requires a historical regular-season
  stage, paired prices, an eligible total and the favorite's point-in-time
  SRS. Week 13 probability authority is withheld in the frozen scorer.
  No postseason rule authorizes reusing the historical adjustment. Published
  SP+ probabilities remain a separate comparison.
- Local observed Bovada rows begin in November 2026. The historical seasons
  have no authenticated Bovada pregame lines and prices in this evidence.
  ATS, quote-level R13 shadow performance, historical market ROI and Kelly
  returns for 2015–2025 are unavailable. No other sportsbook was substituted.
  Actual archived 2026 research forecasts have their own settlement report.

## Reproduction

Run from the root with the project model environment. Use an unused output
directory. Preserve the local source files for exact re-execution.

```powershell
python -m scripts.research.bowl_history data/daily/NCAAFB/research_20261218/sources
python -m scripts.research.bowl_candidates data/daily/NCAAFB/research_20261218/sources data/daily/NCAAFB/research_20261218/validation
python -m scripts.research.bowl_verify data/daily/NCAAFB/research_20261218/sources data/daily/NCAAFB/research_20261218/validation
```

R13 SHA-256 is `01d61849512f9422078c7c451f17718b9da5c34fdf58d428da5479ea097fe247`.
Two runs with the same snapshots reproduced parameter SHA-256
`c24438cbf5e3bc4e5eee7f15e53016cc8a5abf42dd551a53fb2dd0f54766981e`.
The verifier pins this exact file. Local `validation/research_receipt.json`
includes source receipts, runtime and all output hashes. Training CSV SHA-256
is `d31aaf3a0cfa0be64e1d07a96807348543c4ba0c5e6227407fbaf38ae4bfd1cd`.
Holdout CSV SHA-256 is `e8575ace5a7895e7ce473e756d065d04dcfdabb6e343180c9730ebd453d06c3a`.
