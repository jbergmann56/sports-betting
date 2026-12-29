# NHL structural calibration against archived Bovada markets

December 29, 2026, from 4:09:47 a.m. Central. [PR #80](https://github.com/jbergmann56/sports-betting/pull/80) starting head c4dc24cceffe8a29d92f15ec3397ed9350e0df0d, main a49a4a255f3df1a775e8b55cc466081980d8decd.

**Keep all current scoring authority unchanged.** Each market reversed direction across the two seasons. The 2024–25 moneyline and puck line estimates favored the structural model and totals favored Bovada. All three week-clustered intervals include zero. These historical comparisons cannot establish that a forecast was issued before its price was observed.

## Which historical records qualify

Rechecked the [Gambling cleanup and progress chats and the archived NHL Model conversation](2026-12-29-nhl-original-training-sources.md). Used the [original archive](../results/2026-12-22-nhl-segment-archive-identity.json), separate from later workbook repairs. The [predeclared protocol](2026-12-29-nhl-structural-calibration-protocol.md) SHA-256 bd06626316c6d5098d53b4fdbef2826fc15ec5ce27a69ec876c705bf9bd52f0d fixes the forecast, book, dates, exclusions and tests. The historical structural model is distinct from current Day-0 authority.

Rechecked forecast chronology, prior team histories and feature timing, both clubs' official results, the 24-hour screen and [original receipt identities](2026-12-29-nhl-edition-market-provenance.md) for 792 two-sided markets across 39 responses. Used only the originally selected 218 games (654 markets). Excluded 21 games in the 2022–23 schema-selection season, then required exact contract and market-specific feature eligibility. No other edition, inferred line or price-specific forecast substituted. The [structural totals model](2026-12-29-nhl-structural-totals-replay.md) uses completed team histories and does not need league strength. Ten validation and one test totals records could therefore qualify despite pending games elsewhere.

Reproduced 12,594 archived outcome probabilities across 4,198 games using stored ML/PL base inputs and the totals reconstruction. Maximum absolute error below 1.012e-10. The comparison covers **326 contracts on 174 physical games, 35 dates and 28 captures**. The periods span November 28, 2023 to June 15, 2024 (83 games) and October 4, 2024 to June 4, 2025 (91 games). This sparse coverage limits generalization to other dates and lines.

## Results

Natural binary log loss, lower is better. Market probabilities normalize the two original implied probabilities to sum to one. Each cell lists structural model / market. Seasons remain separate. The second season was previously inspected.

| Contract | 2023–24 forward validation | 2024–25 historical test | Test difference and 95% interval | Test weeks |
|---|---|---|---|---|
| Home win, schema 1 | 73 games · 0.66503 / 0.64215 | 90 games · 0.65784 / 0.66854 | −0.01070 [−0.03341, +0.01201] | 9 |
| Home −1.5, schema 0 | 41 games · 0.73472 / 0.71195 | 54 games · 0.68251 / 0.68600 | −0.00349 [−0.04647, +0.03948] | 8 |
| Over 6.5, schema 0 | 41 games · 0.69379 / 0.69590 | 27 games · 0.70682 / 0.69181 | +0.01501 [−0.02532, +0.05534] | 7 |

One paired difference per physical game within each market, equally weighted. Monday weeks keep games and dates intact. Applied G/(G−1) to clustered variance and used t intervals with G−1 degrees of freedom. All three primary two-sided tests had Holm-adjusted p=0.9264. Every comparison has fewer than 12 weeks. Omitting one week at a time changed the sign only for puck line (−0.01513 to +0.00789).

In 2024–25 the structural averages exceeded observed rates by 4.84, 4.50 and 1.78 percentage points respectively. Market averages exceeded them by 5.37, 6.67 and 4.36 points. Better agreement in the average did not guarantee better individual forecasts. For example, all 27 totals fell in the 40% to under 60% market band and the model's log loss was worse. Among 29 moneyline favorites at 60% or above, model, market and actual rates were 62.0%, 66.2% and 58.6%. Home −1.5 hit 15/31 times below 40% market probability and 3/23 in the middle band. The negative fitted slope is unstable. These bands are descriptive only.

## Registry and live watch

The [read-only SQLite check](../reproduction/nhl-2026-12-04/release_snapshot_20261229.py) found eight NHL registrations, including three scoring champions, four challengers and one research entry. None authorize wagers. All three Day-0 releases matched the registered authority file and scorer in both checkouts. SHA-256 values are e1190a673ef54a42b1145c83add783ff30bc56bf6f6179c7068b27e795808424 and ae1f9c5bf3b26deb5b421a235c14bbb28a259429edfa198db422f05265107579 respectively. No release, status, alias or linked artifact metadata matched the four v0.1 markers. This does not rule out evidence outside these tables.

The source inventory reproduced the [prior 411-file search](2026-12-26-nhl-live-catalog-registry-search.md) fingerprint across 360 internal and 51 market files totaling 36,487,226 bytes. This was a metadata comparison. No new scan of those files. See [separate catalog scope](2026-12-26-nhl-complete-catalog-marker-scope.md). The first inventory calculation failed before output when sorting SQLite rows. Sorting the digest strings instead reproduced the prior hash and a regression test covers the correction.

[4:10 a.m. watch](2026-12-29-nhl-prospective-watch.md) found 0/11 new native pairs and five already sealed overall. First scheduled start 6 p.m. Central. No prospective outcomes accessed. **v0.1 and dependent discovery remain blocked** by the missing original dated registry with endpoint, missing-input and dispatch rules and verified historical forecast receipts. No tier, promotion, authorization, P&L, sizing, daily application or frozen release changes. Next [isolate the contribution of the historical schema adjustment](2026-12-29-nhl-structural-anchor-protocol.md).

## Reproduction

From docs/research/reproduction/nhl-2026-12-04 run [the study](../reproduction/nhl-2026-12-04/structural_calibration.py) and the inventory against the original private files. Repeated runs produced identical hashes. [Four calibration tests](../reproduction/nhl-2026-12-04/test_structural_calibration.py) and [three inventory tests](../reproduction/nhl-2026-12-04/test_release_snapshot_20261229.py) passed.

```powershell
python structural_calibration.py "$HOME/Downloads/NHL_SEGMENT_CHAMPION_CHALLENGER_PACKAGE.zip" C:/Users/jberg/Documents/ChatGPT/Gambling/outputs
python release_snapshot_20261229.py C:/Github/Sports-Betting
python -m unittest test_structural_calibration -v
python -m unittest test_release_snapshot_20261229 -v
```

| Evidence | SHA-256 |
|---|---|
| [Reproduction errors](../reproduction/nhl-2026-12-04/structural_calibration_reproduction.csv) | 854fbca3cc2e8ae393ed08c312234bc671d3ffc944787cae574fa5ed9249273f |
| [Matched pairs](../reproduction/nhl-2026-12-04/structural_calibration_pairs.csv) | 561e1b89347d14159738bab08c795a66486f8a13d29f769b939c6d00470cb2f8 |
| [Calibration, Brier and log loss](../reproduction/nhl-2026-12-04/structural_calibration_summary.csv) | c1f3440988114de8e5a30639f26f604a6682e7badbb544def45df4e1545f6784 |
| [Probability bands](../reproduction/nhl-2026-12-04/structural_calibration_bands.csv) | 8e13e4dab5f7e72aa6c13a39e287812271d4c38758bf5d7eb9c8c9f214b86d0d |
| [Paired tests](../reproduction/nhl-2026-12-04/structural_calibration_tests.csv) | 7df9665052b4857a7d2fa22a3c784a5388664394b20a478d442b3d2ebefdcb43 |
| [Registered releases](../reproduction/nhl-2026-12-04/release_snapshot_20261229_releases.csv) | d03b064ee9291da7a476e9d0b5f89ec5974cacaaa5f7c3180a6b5f8671245eeb |
| [Source inventory](../reproduction/nhl-2026-12-04/release_snapshot_20261229_sources.csv) | 4c97a203cf25e8e591f245b41aeda22e5851e3f05d8c96f17e0933652b59fae5 |

From repository root, `python -m unittest discover -s docs/research/reproduction/nhl-2026-12-04 -p "test_*.py"` passed 224 tests and `python -m unittest discover -s scripts/research -p "test_nhl*.py"` passed 34. Staged scope, local links, pregame ledger and `git diff --cached --check` passed. All final checks passed at 4:20 a.m. Central after the documented catalog digest sort correction.
