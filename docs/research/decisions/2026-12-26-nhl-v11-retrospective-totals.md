# V15 versus Day-0 ordered totals on the five intervening December dates

At base b18d5f7cdf56b916f30675c58de9e94232838d04, the [prior 30-game replay](2026-12-20-nhl-ordered-totals-score.md) covered December 11–13 and 19. The verified V11 files cover five disjoint dates, December 14–18. With one edition per date and one total per physical game, their 35 retrospective pairs give mean normalized ranked probability scores of .247482 for Day-0 and .250245 for V15. Lower is better. V15 minus Day-0 is +.002764, with descriptive 95% date-block resampling limits of −.004846 to +.013089. The V15 advantage seen in the earlier four-date sample did not repeat on average.

| League date | Games | V15 minus Day-0 |
|---|---:|---:|
| Dec 14 | 5 | −.007048 |
| Dec 15 | 11 | −.001445 |
| Dec 16 | 4 | +.013120 |
| Dec 17 | 8 | −.005807 |
| Dec 18 | 7 | +.020264 |

Use the [verified file pairs](2026-12-26-nhl-v11-output-identities.md), collapsing identical pairs and excluding registrations explicitly labeled superseded. These edition rules use no outcomes. Require one unique Over row on the identical game and line for NHL-OU-DAY0-V1-2026-10-25 and NHL-OU-CONDITIONAL-COUNT-AUTH-V6-2026-10-22. Check each win/push/loss vector is nonnegative and sums to one within 1e-9. Join league date and ordered team abbreviations to a unique official ID and FINAL/OFF. All 35 pairs reconciled. Sum the official final scores and compare with the saved total. The [NHL schedule](https://api-web.nhle.com/v1/schedule/2026-12-14?check=20261226T061008Z) is retained at Gambling/outputs/NHL_V11_FINALS_20261226T061008Z/schedule.json, SHA-256 f4e7ac8311a12cb28a08e97df3d50a096da5c20914ce3d2bcbcfe07133d390df.

The [game-level fixture](../results/2026-12-26-nhl-v11-retrospective-totals.csv) stores half the sum of squared Over and Under indicator errors. Preserve paired scores and average by game. Resample the five dates in all 3,125 ordered draws of five dates with replacement; use inclusive 2.5th and 97.5th percentiles. Five adjacent dates provide limited uncertainty information. One exploratory comparison, no tuning or multiplicity claim. These dates predate the registered prospective study. Forecast delivery time and bookmaker quote time remain unverified. The results assess archived outcome predictions and do not support a promotion, tier or price-relative claim.

Replayed the previous 30-game baseline: Day-0 .246081, V15 .236387, delta −.009694. All 34 scoped NHL research tests passed. Next continue the fixed prospective comparison on future enrolled dates. The historical frozen registry remains outstanding.
