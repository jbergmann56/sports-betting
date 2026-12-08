# Week 12 moneyline uplift check — 2026-12-03

**Status:** Narrow, out-of-time paper-score check; descriptive only.  
**Rule:** Existing underdog probability = no-vig market anchor plus a fixed `+0.10` log-odds uplift when the favorite's published SRS is below 10.  
**Authority:** Research only. The Champion and Challenger share this moneyline component; neither has a distinct ML challenger here.

## Cohort and provenance

This uses the Nov. 17 Week 12 archive documented in the [paired spread check](WEEK12_PAIRED_SPREAD_CHECK_20261203.md). Of 66 games, seven ML selections had recorded probabilities and were labeled research-only positive EV under the existing rule. Each game is counted once, on the selected underdog side. These seven are a price-, SRS-, and positive-EV-selected cohort, not all FBS games or an unbiased calibration sample; the archived batch does not authorize Week 12 wagers.

| Selected underdog | No-vig P | SRS-adjusted P | Final score | Outcome |
|---|---:|---:|---|---|
| Ball State | 0.211082 | 0.228215 | Ball State 28, Ohio 35 | Loss |
| Kent State | 0.245687 | 0.264687 | Kent State 3, Miami (OH) 20 | Loss |
| Missouri State | 0.218094 | 0.235626 | Missouri State 20, Jacksonville State 25 | Loss |
| Coastal Carolina | 0.225201 | 0.243127 | Coastal Carolina 24, Louisiana 38 | Loss |
| NC State | 0.239024 | 0.257685 | NC State 28, Florida State 10 | Win |
| Troy | 0.259128 | 0.278784 | Troy 7, Georgia Southern 45 | Loss |
| Utah State | 0.252217 | 0.271540 | Utah State 24, Oregon State 31 | Loss |

Final scores are checked against the schools' official box scores: [Ohio](https://ohiobobcats.com/sports/football/stats/2026/ball-state/boxscore/9724), [Miami (OH)](https://miamiredhawks.com/sports/football/stats/2026/kent-state/boxscore/20846), [Jacksonville State](https://jaxstatesports.com/sports/football/stats/2026/missouri-state/boxscore/8715), [Coastal Carolina](https://goccusports.com/sports/football/stats/2026/louisiana/boxscore/24171), [NC State](https://gopack.com/sports/football/stats/2026/florida-state/boxscore/24547), [Georgia Southern](https://gseagles.com/sports/football/stats/2026/troy/boxscore/17436), and [Oregon State](https://osubeavers.com/sports/football/stats/2026/utah-state/boxscore/22719).

## Probability score

Each row is evaluated once as a binary selected-side outcome. No game pushed. The market-anchor and SRS-adjusted probabilities are scored on the exact same seven outcomes.

| Probability | Mean predicted P | Wins / games | Brier (lower is better) | Log loss (lower is better) |
|---|---:|---:|---:|---:|
| No-vig market anchor | 0.235776 | 1 / 7 | 0.130435 | 0.434568 |
| No-vig + 0.10 log-odds SRS uplift | 0.254238 | 1 / 7 | 0.134180 | 0.444775 |

The uplift is worse by 0.003745 Brier and 0.010207 log loss on this selected cohort. Six losses and one win are consistent with neither a reliable calibration estimate nor a stable comparison; the sample is too small and is selected on the very price/SRS rule being evaluated. The difference does not establish that the uplift should be removed. Both score comparisons are diagnostic, not release criteria.

No cash result is inferred. These were paper-scored model opportunities; the archive does not link them to actual wager tickets and settlements. No hypothetical P&L is calculated.

## Next evidence needed

Accumulate prospectively stamped cohorts across multiple seasons, preserve all model-scored ML rows including passes and blocked gates, use one physical game per observation, and evaluate calibration on an outcome set not selected only by positive EV. Compare the fixed uplift against the no-vig anchor with season-aware uncertainty analysis before considering any release change.
