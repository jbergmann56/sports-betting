# November 6.5-goal calibration hypothesis on later December slates

Base 3aa1d238fcf64427da5e0cbbbcdae88f79eaf267. The November benchmark singled out underprediction of Overs at 6.5. Retained that exact line and both registered forecast labels across all five previously studied December slates. Each physical game contributes one Over outcome and one archived probability per model. Compute the binary Brier score against seven or more final goals.

| Window | Overs / games | Observed | Day-0 mean P(Over) | V15 mean P(Over) | Day-0 / V15 binary Brier |
|---|---|---:|---:|---:|---|
| Nov 14 and 17, hypothesis source | 8/11 | 72.73% | 49.34% | 43.45% | .261953 / .284734 |
| Dec 3–5 | 7/11 | 63.64% | 49.79% | 43.94% | .246296 / .270991 |
| Dec 15–16 | 4/6 | 66.67% | 49.55% | 44.01% | .247310 / .278395 |
| December combined | 11/17 | 64.71% | 49.70% | 43.96% | .246654 / .273604 |

Both December weeks repeated the direction of the November finding. December observed minus forecast was +15.00 percentage points for Day-0 and +20.74 points for V15. Omitting each entire December week gives gaps of +13.85 to +17.12 points for Day-0 and +19.70 to +22.66 points for V15. Day-0's pooled Brier was slightly below the .250000 even-probability baseline. Two calendar blocks provide insufficient information for a reliable week-level confidence interval. No calibration parameter was fitted.

The November figures are the original totals_performance_by_line.csv rows in the [graded archive](https://chatgpt.com/space/file/libfile_ecf6f19685588191a063e60d63438fef), SHA-256 1f934868ef4ab81caf0c7ca85833be61516af2356f9c93584c5db5af33b7c152. The [extended December verifier](../reproduction/nhl-2026-12-04/december_totals_push_audit.py) takes the private Gambling outputs directory. It checks the five delivery manifests, all ten score files and the December 18 final-score ledger through December 17, matching ordered teams and exact lines. Eligible December versions were NHL-OU-DAY0-V1-2026-10-25 and NHL-OU-CONDITIONAL-COUNT-AUTH-V6-2026-10-22. The other 26 of 43 December games had different totals and were excluded.

The line was selected after examining multiple November lines. December outcomes had previously been inspected in broader analyses, and forecast completion times remain unverified. These are retrospective calibration diagnostics, with no untouched validation or multiplicity-adjusted discovery claim. They supply no segment tier or authority change. The next validation requires a separately reserved chronological cohort with pregame evidence. The script reproduced the existing full-cohort scores and all 24 NHL research tests passed. Broader-suite exceptions are documented separately.
