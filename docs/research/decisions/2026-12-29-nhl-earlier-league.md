# Which 2021–22 prices preceded inputs to the original model?

December 29, 2026 · [PR #80](https://github.com/jbergmann56/sports-betting/pull/80) starting at 44c006fd1b351934f2d1933b9f0228c41c2446c8 · [Run and tests](2026-12-29-nhl-mean-attribution-results.md)

**Five games fail the team and strength timing screen, up from one under the team-only check.** All five were on the partial March 1 slate. Fifteen of 20 games pass, including all nine games from the three complete dates. A broader screen for models requiring every prior league result would also exclude the two May 18 games.

The [previous audit](2026-12-29-nhl-early-boards.md) verified all 120 archived bookmaker sides, actual start minutes and both teams' last games. This audit extends the input checks without revising any observations. The original model's feature definitions are identified in the [Gambling source register](2026-12-29-nhl-original-training-sources.md). No issued forecast or v0.1 registry was found in the model-building code checked here. The 20 games are separate from the later 218.

## What was known at each capture

[Game ledger](../reproduction/nhl-2026-12-04/earlier_league_games.csv) · [154 checks against earlier results](../reproduction/nhl-2026-12-04/earlier_league_clock.csv) · [102 official game reports](../reproduction/nhl-2026-12-04/earlier_league_reports.csv)

| League date | Games | Prior regular games | Prior playoff games | Pending league results | Team and strength ready |
|---|---:|---:|---:|---:|---:|
| Nov 7, 2021 | 5 | 173 | 0 | 0 | 5 |
| Nov 9, 2021 | 5 | 181 | 0 | 0 | 5 |
| Feb 28, 2022 | 1 | 843 | 0 | 0 | 1 |
| Mar 1, 2022 | 5 | 846 | 0 | 3 | 0 |
| May 17, 2022 | 2 | 1,312 | 51 | 0 | 2 |
| May 18, 2022 | 2 | 1,312 | 53 | 2 | 2 |

The March 1 capture at 02:41:22 UTC preceded the end of [New Jersey–Vancouver](https://www.nhl.com/scores/htmlreports/20212022/GS020847.HTM), [Washington–Toronto](https://www.nhl.com/scores/htmlreports/20212022/GS020849.HTM) and [Los Angeles–Boston](https://www.nhl.com/scores/htmlreports/20212022/GS020850.HTM). The conservative end times were 03:09, 03:12 and 06:16 UTC respectively. The third game had not started. Omitting all three from the strength calculation changes the home-minus-away rating in every one of the five matchups, by 0.000718 to 0.094778 goals in absolute value. The largest change is New Jersey at Columbus. These are diagnostics only. Do not substitute the reduced ratings for the frozen inputs. Three of the 15 exact workbook price pairs fall on this date, leaving 12 that pass this screen.

The May 18 games were captured before [Tampa Bay at Florida](https://www.nhl.com/scores/htmlreports/20212022/GS030211.HTM) and [St. Louis at Colorado](https://www.nhl.com/scores/htmlreports/20212022/GS030231.HTM) on the previous league date. Neither game involves a May 18 team. The original strength calculation freezes after all regular-season games. Team form updates through the playoffs. Neither pending game changes these specific inputs. A model using every previous league result would need to exclude both May 18 games, including the Edmonton–Calgary workbook match. That stricter screen leaves 13 games overall, seven on complete dates.

## Reconstruction and limits

Checked both official club schedules for 6,551 games. In NHL_ANALYSIS_AND_AUDIT_BUNDLE.zip pinned scripts/rebuild_nhl.py at 761bd9e1a345672f79edd2f150dc1aeca5b06b8c7ffcf633e29f0005ee337b3b and nhl_validation/apply_dataset_conventions.py at 537c8ce497874d60f224844dd099b9f9625c5f0b01dac54637fe7802f72f9cbd. Rebuilt prior strength on the 868 regular games ending 2021. The original schedule has four disconnected opponent groups. Seven early games compare teams from separate groups, two compare within group and Seattle has no prior rating. Reproducing the model's centering and Seattle default cannot establish historical comparability across those groups.

For each target, restrict results to earlier league dates. Verify the prior rating where present, regular-season rating with a five-game prior, seven-day rating change, recorded week and corresponding model rating, and five- and ten-game GF and GA. All 40 team records agree within 1e−8. Checked official end minutes for the teams' last games, all playoff games preceding each playoff date, all earlier league games starting within 48 hours before capture or later, and the last prior league date even after longer breaks. Checked season boundaries separately. This is a bounded timing screen. It does not independently verify the end minute of every older regular-season result.

Reused 45 reports and obtained 57 more from NHL.com at 15:11:21–15:11:47 UTC, each with a separate receipt and hash. All 57 returned HTTP 200. Local Gambling/outputs caches NHL_PRIOR_DATES_20261229T151121Z, NHL_2022_RECEIPTS_20261229T150252Z/ends and NHL_V13_SELECTION_CLOCK_20261229T140525Z. Ran [python earlier_league.py](../reproduction/nhl-2026-12-04/earlier_league.py) twice. All three ledgers repeated by hash. Game ledger SHA-256 98fc8f8853260adc036e9e7b7433a34ace0d50b4ab31a866acb8db787ace5341. No fitted hypotheses, payouts, replay, discovery or changes to release authority.
