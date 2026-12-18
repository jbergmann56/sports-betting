# Day-0 and PuckCast home-win calibration, December 18 at 21:33 UTC

Base 75a59bd on PR #80. Does the previously observed Day-0 Brier advantage also correspond to a closer mean home-win probability on the same games? This run adds a descriptive calibration check to the [matched ML comparison and full input hash manifest](nhl-dec05-puckcast-paired-ml.md).

| December 2026 slate | Games | Home wins | Day-0 mean home probability | PuckCast mean home probability |
|---|---:|---:|---:|---:|
| 3 | 12 | 5 | 51.70% | 51.08% |
| 4 | 4 | 2 | 58.06% | 52.83% |
| 5 | 12 | 7 | 52.16% | 52.37% |
| All | 28 | 14 | 52.81% | 51.88% |

Each physical game contributes one home forecast from NHL-ML-DAY0-V1-2026-10-25 and one embedded PuckCast homeWinProb. Select the exact date, ordered teams, ML market, model and home selection before joining the December 17 results ledger. Use the December 5 snapshot's puckcast-dated.html. The undated page has a different digest and supplies no December 5 forecasts. All seven selected input digests matched the linked manifest. Day-0 pregame completion remains unverified.

Compute the signed calibration error as the game-weighted mean home probability minus the home-win fraction. Day-0 overpredicted by 2.81 percentage points and PuckCast by 1.88. Omitting each entire slate in turn gives signed errors ranging from −2.61 to +9.54 points for Day-0 and −3.77 to +7.77 for PuckCast. These are sensitivity ranges. All observations occupy one calendar week, precluding a between-week interval. The earlier paired Brier scores favored Day-0 (0.200216 versus 0.215610). PuckCast was closer on mean home probability in this sample. Neither result establishes prospective calibration.

No fitting, temporal split, candidate selection or multiple-hypothesis test was performed. The dates were previously evaluated. This analysis concerns outcome prediction only. No release or tier decision follows. Next apply the same comparison on independently timestamped later slates as they become available. A separate eligible task is a PL/OU audit of the three native slates, preserving pushes and model identities.

Verification used unique paired source rows and dated final scores. All 22 NHL research tests passed. The previously reported broader suite exceptions remain open.
