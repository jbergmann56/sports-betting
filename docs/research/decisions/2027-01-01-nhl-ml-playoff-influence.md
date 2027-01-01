# Playoff influence on the matched moneyline comparison

**Four games on May 7–8 accounted for 71.2% of Anchor's 2024–25 Brier gap between the earliest and later starts.** Removing both playoff dates reduced the gap from −0.03458 to −0.01217. Earlier starts retained an advantage relative to Bovada on the nine remaining dates and after each weekly omission. The same pattern did not hold in 2023–24. Keep existing authority unchanged.

## How the comparison works

Followed the [previously recorded plan](2027-01-01-nhl-ml-matched-starts.md#next-comparison), SHA-256 9a9c062073b3f62d523aff6389a8879a11c9e3b27a4536d4a4135fe715fa487c. Each NHL date had verified home moneylines for games sharing the earliest scheduled start and at least one later game. Within each group the score is the average model error minus the error of normalized two-sided Bovada prices. The gap subtracts the later score from the first. Negative favors earlier starts relative to the market. This comparison measures differences in forecast accuracy. It does not measure returns.

Each date has equal weight. The regular and playoff columns show averages within each phase. The two contributions multiply those averages by each phase's share of the season's dates. They add to the full gap before rounding. Removing the playoffs changes the denominator, so the remaining average differs from the regular contribution.

| Brier gap | Model | Regular | Playoffs | Regular contribution | Playoff contribution | Full |
|---|---|---:|---:|---:|---:|---:|
| 2023–24 | Anchor | +0.00123 | +0.02545 | +0.00092 | +0.00636 | +0.00728 |
| | Prior | +0.00725 | +0.02404 | +0.00544 | +0.00601 | +0.01145 |
| | Update | −0.00043 | +0.02635 | −0.00032 | +0.00659 | +0.00626 |
| 2024–25 | Anchor | −0.01217 | −0.13540 | −0.00996 | −0.02462 | −0.03458 |
| | Prior | −0.01291 | −0.16261 | −0.01056 | −0.02956 | −0.04013 |
| | Update | −0.01196 | −0.20316 | −0.00978 | −0.03694 | −0.04672 |

| Log-loss gap | Model | Regular | Playoffs | Regular contribution | Playoff contribution | Full |
|---|---|---:|---:|---:|---:|---:|
| 2023–24 | Anchor | +0.00666 | +0.05195 | +0.00499 | +0.01299 | +0.01798 |
| | Prior | +0.01705 | +0.04977 | +0.01279 | +0.01244 | +0.02523 |
| | Update | +0.00334 | +0.05338 | +0.00251 | +0.01334 | +0.01585 |
| 2024–25 | Anchor | −0.02610 | −0.27188 | −0.02136 | −0.04943 | −0.07079 |
| | Prior | −0.02760 | −0.32679 | −0.02258 | −0.05942 | −0.08200 |
| | Update | −0.02535 | −0.40922 | −0.02074 | −0.07440 | −0.09515 |

## Regular-season sensitivity

April 25 and May 17, 2024 and May 7 and 8, 2025 each had one priced game per group. Removing these four dates left 125 of 133 games. Within each season we then removed every represented Monday-based week once.

| Season | Regular dates | First / later games | Weeks | Dates remaining per omission | Games remaining |
|---|---:|---:|---:|---:|---:|
| 2023–24 | 6 | 22 / 32 | 5 | 4–5 | 38–50 |
| 2024–25 | 9 | 26 / 45 | 6 | 6–8 | 55–65 |

| Season | Model | Brier gap range | Log-loss gap range |
|---|---|---:|---:|
| 2023–24 | Anchor | −0.00882 to +0.01462 | −0.01676 to +0.03639 |
| | Prior | −0.00019 to +0.01590 | +0.00253 to +0.03614 |
| | Update | −0.01078 to +0.01067 | −0.02065 to +0.02837 |
| 2024–25 | Anchor | −0.01582 to −0.00794 | −0.03440 to −0.01722 |
| | Prior | −0.01578 to −0.00805 | −0.03403 to −0.01743 |
| | Update | −0.01435 to −0.00714 | −0.03067 to −0.01525 |

All three models trailed Bovada on regular-season Brier error in both groups in 2023–24 and beat it in both in 2024–25. Anchor's first and later differences were +0.01175 and +0.01052, then −0.01919 and −0.00702. All three 2023–24 Brier gaps changed sign across weekly omissions. The 2024–25 gaps favored first starts in every omission on both metrics. These small overlapping samples provide sensitivity ranges without confidence levels. No tuning, significance testing, subgroup selection or promotion.

## Sources and verification

Consulted [Cleanup NHL Dataset Modeling, Continue NHL Model Progress and archived NHL Model](2026-12-29-nhl-original-training-sources.md). Replayed all [matched dates](2027-01-01-nhl-ml-matched-starts.md) against the NHL-ML-DIRECT-V3-2026-10-07 master and selected pregame Bovada responses. Of 202 scheduled games, 39 lacked verified prices. A further 30 were on 11 dates without both groups priced. Preserved the [source and role distinctions](2027-01-01-nhl-ml-start-groups.md#source-and-chronology-checks). Anchor_probability retains original fits through 2023 and 2024 respectively. NHL-ANCHOR-PRIOR-v1 and NHL-ANCHOR-UPDATE-v1 are later research recalibrations. Update uses 100 games of prior-season weight plus results at least seven days old. The first season was development, the second a previously inspected test. Original model issuance before the captures remains unverified.

All three previous tables reproduced byte for byte with LF. A separate calculation used raw American price pairs, verified pregame capture, master start times, differences of squares and log probability ratios. It matched all 12 phase rows and 33 weekly comparisons within 1e−12. No native holdout outcomes, cash P&L, sizing, tier change or operational release.

## Reproduction

[Run report and commands](2026-12-29-nhl-prospective-watch.md#january-1-playoff-influence). SHA-256 uses LF for repository text.

- V3 master 17573bed423f4f428ce4603d868b370572abb1c9777f80c5bf8defa5f160b8a8
- [Bovada contracts](../reproduction/nhl-2026-12-04/anchor_market_pairs.csv) 79b2cf2195be4d63db9059fd9b5711ac36a136b6863b4018a50c34f2ac8cb419
- [Matched dates](../reproduction/nhl-2026-12-04/ml_matched_starts_days.csv) 4d1064475e05149e459c0336446a698c625cb20e0b6d0f03257fec30b2be5d83
- [Calculation](../reproduction/nhl-2026-12-04/ml_playoff_influence.py) 9258ab05c720deb87b4fe972f7b0cb968cdf984812de4cbe7f479b79a89afe91
- [Fixtures](../reproduction/nhl-2026-12-04/test_ml_playoff_influence.py) bfcc9edcd7826e6abd535ea02ac8d9e8057f6a39db5c47cc350c3375d6d41922
- [Phase scores](../reproduction/nhl-2026-12-04/ml_playoff_influence.csv) d7c00469665b34ad0ae9f904a991a5becc1cfe2f73d64a2b58757845928cd717
- [Weekly checks](../reproduction/nhl-2026-12-04/ml_playoff_influence_weeks.csv) 8483d384fe1d53522020b62ff4f0637485fdede6716e694b0c486908d6545c80

## Next comparison

Check whether the 133 archived moneylines on these exact dates came from common captures. Compare capture UTC, earliest scheduled instant, individual deadline and response hash. Report shared and distinct captures by date and the distribution of lead times in each start group. Separate the later-minus-first lead difference into schedule spacing and capture-time differences, using equal date weights within season and phase. Preserve the original contracts. No reconstructed issue times, new price selection or prospective outcomes.
