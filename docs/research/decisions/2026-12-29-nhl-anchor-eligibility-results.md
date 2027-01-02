# Why 264 NHL game-market records missed the same-date comparison

December 29, 2026. Started 9:41:05 p.m. Central. [PR #80](https://github.com/jbergmann56/sports-betting/pull/80) head 9789b5a841cccd2f8269347e66ff52ea1e015793 and main a49a4a255f3df1a775e8b55cc466081980d8decd. [Plan and progress](nhl-plan-a-current-progress.md).

**Different lines accounted for 155 of 264 exclusions (58.7%).** Another 89 had no selected paired price and 20 failed the original input timing rule. Of those 20, five totals also had a different line. Counting the timing failures first prevents double counting. No substitutes, new historical prices or promotion. Preserve Day-0 and existing approvals.

## Historical scope

Revisited [Gambling cleanup and progress and the archived NHL Model conversation](2026-12-29-nhl-original-training-sources.md). Applied the [fixed eligibility protocol](2026-12-29-nhl-anchor-eligibility-protocol.md), SHA-256 f4f0c30f8037ee1eb8dbb502d7fff6373023be9385458c5e94904d67291e65ce. Rechecked original package cf369649bcd18e23375f5903d1bcb89d38db06e0208b00d4a5539d344913ab96, [14 source ledgers](../results/2026-12-29-nhl-package-v3-seasonal-pins.json), five annual fits and 18 archived summaries. Maximum difference 5.1e−11. Anchor_probability is the original structural forecast. NHL-ANCHOR-PRIOR-v1 adjusts the intercept from the preceding season. NHL-ANCHOR-UPDATE-v1 uses that season with weight 100 and current results at least seven calendar days old. Keep 2022–23 as initialization only. The inspected 2023–24 and 2024–25 seasons include playoffs.

Reproduced the [326 original matches](2026-12-29-nhl-anchor-market-results.md), all [90 cohort summaries, 18 comparisons and 150 date contrasts](2026-12-29-nhl-anchor-coverage-results.md), using all 2,798 games before restricting each market to dates with at least one eligible match. Within these dates 590 game-market records cover 225 physical games. Verified the [edition file](../reproduction/nhl-2026-12-04/edition_market_pairs.csv) c01d044e0fd7a91fc0f2ea065faea65f1b85bf35bd840b3ddb80929848b227fb. Retained the selected edition only. Rechecked both IDs, ordered teams, start, pregame cutoff, price capture, lines and original clock flags. A selected pair is a research archive observation. Its absence does not establish what the bookmaker offered.

| Season and fixed event | Matched | No selected pair | Timing first | Different line | Both timing and line, included in timing |
|---|---:|---:|---:|---:|---:|
| 2023–24 home win | 73 | 19 | 0 | 0 | 0 |
| 2023–24 home −1.5 | 41 | 11 | 0 | 27 | 0 |
| 2023–24 Over 6.5 | 41 | 17 | 2 | 42 | 1 |
| 2024–25 home win | 90 | 14 | 6 | 0 | 0 |
| 2024–25 home −1.5 | 54 | 14 | 6 | 33 | 0 |
| 2024–25 Over 6.5 | 27 | 14 | 6 | 53 | 4 |

All 60 puck-line mismatches were home +1.5. Of 95 totals assigned to the different-line class, 63 were 6, 27 were 5.5 and five were 7. The original ML and PL filters require both team inputs and league results to be ready. Totals require the team inputs only. Eleven matched totals had other league results pending. No evaluation against an incompatible price. The forecast and realized event always refer to the original fixed outcome.

## Contributions to the original anchor log-loss gap

On each shared date, subtract each exclusion class's mean model loss from the matched mean and multiply by its share of excluded games that date. Average equally over all shared dates. An absent class has no estimated score and contributes zero that day. Positive contributions increase the measured error on matched games relative to the others. This compares the same forecast across game samples.

| Season and event | Shared dates | No pair | Timing | Line | Combined |
|---|---:|---:|---:|---:|---:|
| 2023–24 home win | 5 | −0.08779 | 0 | 0 | −0.08779 |
| 2023–24 home −1.5 | 7 | +0.02784 | 0 | +0.19153 | +0.21937 |
| 2023–24 Over 6.5 | 11 | −0.02081 | +0.00021 | +0.01197 | −0.00863 |
| 2024–25 home win | 4 | −0.05046 | +0.07635 | 0 | +0.02589 |
| 2024–25 home −1.5 | 11 | +0.02540 | −0.01894 | +0.01374 | +0.02020 |
| 2024–25 Over 6.5 | 12 | +0.00904 | −0.00516 | +0.04366 | +0.04754 |

- The 2023–24 puck-line difference was concentrated in games with the opposite handicap. The line contribution stayed between +0.14973 and +0.22624 when omitting each of seven dates. In 2024–25 it ranged from −0.01123 to +0.07263.
- The 2024–25 home-win result combined two dates with missing pairs and two with timing failures. Both contributions could change sign with one date omitted. The four shared dates cannot explain the full-season calibration gap.
- For 2024–25 totals, a different line contributed on 11 of 12 shared dates. Its omission range was +0.02427 to +0.05642. Small samples and repeated clubs limit interpretation. Shared calendar groups are counted in the cohort file. Omission ranges are descriptive, with no independent holdout, new significance tests or additional multiple-testing family.
- Reconstructed the unrounded log loss, Brier and calibration bias differences within 1e−12 on all dates and across all 18 comparisons. Totals in the table use unrounded contributions.

| Output | Rows | SHA-256 |
|---|---:|---|
| [Eligibility and overlap](../reproduction/nhl-2026-12-04/anchor_eligibility_ledger.csv) | 590 | fc7bc3d1e1597497bd602141690431a45c2f7be54c0e7a5bbad346ec2f934171 |
| [Forecast scores by class](../reproduction/nhl-2026-12-04/anchor_eligibility_cohorts.csv) | 72 | e39102e53c92876e7ff640f3fc24f214eba00b352617858aa04577db48b2df48 |
| [Shared dates](../reproduction/nhl-2026-12-04/anchor_eligibility_dates.csv) | 450 | a6898e5b273b1b979a7aa7cc9dec155c3a53985775fd31b486192517cd6a9ece |
| [Contributions and ranges](../reproduction/nhl-2026-12-04/anchor_eligibility_effects.csv) | 54 | f43d449a8a16e32b595d9ee7de476ab54e909418a5129a3f6bd34f9b63e47fdb |

## Watch and decision

[Prospective check](2026-12-29-nhl-prospective-watch.md). The December 29 start verification reproduced for all 11 games. December 30 remains 0/5 before the 3 p.m. Central opener. No grading. Live SQLite SHA-256 c96818a1e8adf578798e9ac5c47c15cb18b7c9eef971fd8c939bcab7a8a8539f. Verified the unchanged 2,080-object market/model inventory 91e3f64a8b0f748fb1244d361018ca5845504216caabe6417df9276759820ef8, with only the known generator hit. Original v0.1 routing rules and verified historical issuance remain absent. Leave replay and discovery blocked. No model, application, sizing or P&L change. Next [separate calibration and resolution in full-season probability errors](2026-12-29-nhl-anchor-brier-protocol.md).

## Reproduction

From docs/research/reproduction/nhl-2026-12-04 with the original private sources, the following checks passed. Seven focused tests passed before saving. Independent per-game arithmetic reproduced all three contributions and deletion ranges across all 54 rows within 1e−13.

```powershell
python registry_dec29_2230.py C:/Github/Sports-Betting/data/gambling.sqlite
python price_origin.py
python dec29_native.py "$HOME/Documents/ChatGPT/Gambling/outputs" C:/Github/Sports-Betting/data
python anchor_market.py "$HOME/Downloads/NHL_SEGMENT_CHAMPION_CHALLENGER_PACKAGE.zip" "$HOME/Documents/ChatGPT/Gambling/outputs"
python anchor_margin.py --save
python anchor_coverage.py --save
python dec29_close_clock.py "$HOME/Documents/ChatGPT/Gambling/outputs"
python -m unittest test_anchor_eligibility -q
python anchor_eligibility.py --save
```

From repository root, `python -m unittest discover -s docs/research/reproduction/nhl-2026-12-04 -p "test_*.py"` passed 881 tests and `python -m unittest discover -s scripts/research -p "test_nhl*.py"` passed 34. Staged scope, local links, pregame ledger and `git diff --cached --check` passed. Registry audit command `python -m unittest discover -s tests -p "test_nhl*registry*audit.py" -q` passed ten tests. Verification completed at 9:46 p.m. Central.
