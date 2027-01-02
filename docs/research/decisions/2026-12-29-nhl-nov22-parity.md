# Why the three November 6 V15 forecasts differed

December 29, 2026 from 5:48:18 a.m. Central. [PR #80](https://github.com/jbergmann56/sports-betting/pull/80) at d538dc134ca60173bb4de2625a013f67006c75c6. Main a49a4a255f3df1a775e8b55cc466081980d8decd. [Current watch](2026-12-29-nhl-prospective-watch.md).

**All three reported V15 probabilities and all three projected goal means reproduce at published precision.** The November 19 report described a discrepancy of 0.20 to 0.94 percentage points. Using the afternoon board reproduces that range. Using the prices in the two morning messages removes it. This identifies a sufficient explanation without proving which file the earlier analyst used. No native morning receipt or original unrounded output has been recovered.

## Morning versus afternoon

Reopened the [Gambling training sources](2026-12-29-nhl-original-training-sources.md), including Cleanup NHL Dataset Modeling, Continue NHL Model Progress and the archived NHL Model. For November 6 use the [Gambling Model overview](https://chatgpt.com/c/6adfd6ea-a168-83ea-97ca-49b504cbeaa4) board in b18b5a36 at 13:38:25 UTC and the comparison in 9b1a8cd1 at 13:46:33 UTC. The two displays agree on both prices for each total. Neither is a raw morning bookmaker feed. The [afternoon archive](2026-12-29-nhl-integer-totals-results.md) recorded file time 21:57:04 UTC. Keep this separate as a diagnostic control.

| Under 6.5 | Morning Over / Under | Reported | Morning replay | Afternoon Over / Under | Afternoon replay | Afternoon gap, points |
|---|---|---:|---:|---|---:|---:|
| Columbus at Buffalo | −103 / −117 | 58.20% | 58.2046% | +100 / −120 | 58.3960% | +0.1960 |
| Anaheim at Calgary | +100 / −120 | 55.45% | 55.4456% | −110 / −110 | 54.7954% | −0.6546 |
| San Jose at Minnesota | +105 / −125 | 59.34% | 59.3441% | −110 / −110 | 58.4010% | −0.9390 |

[Feature and probability comparisons](../reproduction/nhl-2026-12-04/nov22_morning.csv) use NHL-OU-CONDITIONAL-COUNT-AUTH-V6-2026-10-22, the rounded frozen 2025–26 team ratings and 261 earlier regular-season results. Match the daily scorer's rolling 5/10-game calculations, rest, consecutive days, weekly flag, line and proportional no-vig Over probability. The other 11 inputs remain identical when switching price observations. The market input changes the Poisson mean even when the threshold stays fixed. The morning means round to 6.15, 6.32 and 6.08. No parameter search, probability inversion or backfilled forecast. This compares model calculations to the same three previously reported cases, without testing predictive accuracy.

## History and November 22

[November 19 follow-up and November 22 replay](https://chatgpt.com/c/6afdbaed-7a00-83ea-98a5-12a8db688a02) items 997e0b2f, 8a4e337f and c08d690d locate the original report, price display and named archive. Use NHL_2026-11-22_MODEL_REPLAY_AUDIT_PACKAGE.zip. November 22 dates are established by the messages, game IDs and official schedule. The package audit's November 21 as-of text conflicts with those dates.

- Compared all 372 staged games through November 21 against the [first 198](2026-12-29-nhl-oct28-seasonal.md), [October 28 to November 17 schedule receipts](2026-12-29-nhl-november-linkage.md) and [November 18–24 NHL schedule](https://api-web.nhle.com/v1/schedule/2026-11-18). All dates, ordered teams, goal pairs and regulation, overtime or shootout codes match. This independently verifies the 144 manual entries from October 29 through November 18 in the recovered staging file. Together with the preceding 202 games they account for the 346 games before the November 19 cutoff. It cannot timestamp the original feature generation.
- Verified both V15 binary and prior table across the recovered daily scorer, October 28 freeze and November 22 package. Independently reproduced all 60 feature values, five means and ten V15 side distributions. Maximum feature error 1.78e-15 and maximum forecast error 3.89e-16. [Per-game checks](../reproduction/nhl-2026-12-04/nov22_features.csv).
- Verified all 22 Day-0 fitted groups against 20,470 original control sides and reproduced the scorer fields on 60 archived rows including unscored challengers. Verified Week 8's ten team histories, rest, current SRS with a five-game prior, seven-day change and prior ratings from 1,312 regular-season finals. Checked its model package identity. Week 8 forecast computation was outside this check. V15 retains its separate frozen prior SRS in Week 8.
- The [November 22 board comparison](../reproduction/nhl-2026-12-04/nov22_comparison.csv) identifies a labeling conflict. The Day-0 output inherited BetUS text and a generic Bovada evidence label. The actual source board specifies 20 chat-reported Bovada sides and ten NHL Sharps puck-line references. Do not pool those sources. The archived internal event numbers differ from bookmaker IDs.
- The chat board appeared at 13:09:50 UTC. The private Bovada feed was observed at 13:20:13 UTC. The chat linked the replay at 17:09:26 UTC before the 17:30 UTC first scheduled start. Compared to the timed feed, both ML prices agreed only for Pittsburgh–Dallas. Four of five totals matched both prices and line, with Buffalo–Tampa Bay differing. The NHL Sharps puck-line prices matched zero of ten Bovada sides. A matching price does not identify a receipt. The dated replay is credible pregame display evidence but cannot be assigned the later feed's timestamp.

## Historical source coverage and decisions

[Three timed Bovada observations](../reproduction/nhl-2026-12-04/nov22_clocks.csv) contain 120 sides on 20 unique games. All were open, main, full-game and observed before the earlier start. Nineteen starts agreed, and the November 24 bookmaker start was ten minutes later. Nine totals were at six, nine at 6.5 and two at 5.5. None extends the seven-goal sample. Two other snapshots had no NHL capture and one had a rejected payload. All 240 paired score slots in Gambling/bovada_history.sqlite explicitly lacked the model artifact. Zero stored forecast pairs. This separate private archive supplies source checks only. The project export stays unchanged.

The six embedded registries are the later 2026-11-17.audit.1 chat-evidence version. The 27 text members of the replay ZIP and five chat messages have no literal v0.1, V0_1, SEGMENT_ROUTER, PL_EARLY_COMPOSITE or OU_LATE_OVER_CONSENSUS marker. The frozen Week 8 segment estimator does not establish the absent v0.1 dispatch. Replay and dependent discovery remain blocked. No promotion, production changes, authorization changes, retrospective enrollment, payouts, sizing or stake decisions. No outcome comparison, clustering or multiplicity tests apply to deterministic reconstruction. Five prospective pairs remain sealed.

Next trace the November 19 API attachment from message b4dd3cff in NHL Betsheet OLD and the linked phase report. Check matching original market IDs before any additional pregame comparisons. Continue the Day-0 OU V1 and V15 V6 watch through January 17.

## Reproduction

Run [nov22_parity.py](../reproduction/nhl-2026-12-04/nov22_parity.py) with `python nov22_parity.py OUTPUTS DOWNLOADS` in docs/research/reproduction/nhl-2026-12-04. OUTPUTS is Gambling/outputs and DOWNLOADS contains the original NHL_MODEL_CURRENT_AUTHORITATIVE and November 22 ZIPs. Private schedule and five-message evidence in NHL_LATE_NOVEMBER_20261229T114951Z. Frozen feature calculations read only the pinned model parameters. Original archived evidence is unchanged. Two runs reproduced all four tables. Five focused tests passed with `python -m unittest test_nov22_parity -v`. Tests include a separate Poisson CDF, price normalization, duplicate-date rejection and same-day outcome exclusion.

| Artifact | SHA-256 |
|---|---|
| November 19 phase report | ea49b49e55bd78cce3def39cf163d29665fc40f88e19794aac57cde44cf6d0d7 |
| November 22 package | b68f1f86125e806106d4c195403f3f299921cd77364293cc49f62f6e51dfbb31 |
| Staged results | 4015ff395daa6972d443cb72b87dc46fdca056f9aeb778921b22941f42bfaa94 |
| NHL schedule received December 29 at 11:49:52.204876 UTC | 51a8d692b23f282933eefce5d77aa0f253b07d6e4ed360810407c6f2b63f9a91 |
| Chat messages | 4724d24bef02367998d0826d7ad3000f3a5e0a7c9bf5b83073885f3e3d3499f0 |
| V15 estimator | 88dde89dcd47d4264e455bbc313cc79571eaf4be3547faf9ef7ce6fd4f1166ff |
| V15 prior table | 717d8b0cd167a6ebfc0c3baa2e6541ee9ad8a70a5a142d0ee2245b02edc8acea |
| Day-0 implementation | ae1f9c5bf3b26deb5b421a235c14bbb28a259429edfa198db422f05265107579 |
| Week 8 estimator | 88002c603be3a74feb3b0f3e3d5b1fa891a0a45b7c369ee72a8ddb347c19f3e0 |
| Private SQLite | 6b01eebfde94bfe1051fe21b29edd9f20344e904e91cea684c9d578742c6982a |
| Morning replay, LF | f088a54763f2c37ed6063827b5dde1fd30eb9711cd108125c0c66bc646685b96 |
| November 22 features, LF | 55b54b27cbe003a160fcf57e69626bb3397320c01ad255fb4c38b6a063fcdf72 |
| Price comparison, LF | 96a056fa8b2c05ade30d7cab83b8da95afb2d68864428822f631a4588bfa0cba |
| Timed sides, LF | 85a40b6af01b265edd0a2a32c4c70d2c0abbffcbc80993d380f52e85b098a7db |

The original November 19 thread shows one attached file in message b4dd3cff but returned no file contents. Neither of the two local Pasted text files contains an NHL reference. Search for a separate copy of the November 19 API payload or its named export before connecting those scores to book records.

From repository root, `python -m unittest discover -s docs/research/reproduction/nhl-2026-12-04 -p "test_*.py"` passed 285 tests and `python -m unittest discover -s scripts/research -p "test_nhl*.py"` passed 34. Staged scope, local links, pregame ledger and `git diff --cached --check` passed. Registry audit tests passed 10 via `python -m unittest discover -s tests -p "test_nhl*registry*audit.py" -q`. Initial inspection assumed every snapshot had a raw filename. The last snapshot has no such field. Verification uses actual feed payloads and checksums, preserving each observation time. No test failures. Checks completed at 5:59 a.m. Central.
