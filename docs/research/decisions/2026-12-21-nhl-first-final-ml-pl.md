# First December 21 final and paired forecast scores

At 21:43:17 UTC the [official scoreboard](https://api-web.nhle.com/v1/score/2026-12-21?refresh=2143) reported Washington 3, Toronto 0, FINAL in regulation, game 2026020585. The four later games were FUT with Day-0 and V15 pairs already preserved. Private raw file Gambling/outputs/NHL_DEC21_STATUS_2143/score.json SHA-256 07de6743e557e415e51d513dcf61e92b23c169e36890383b2c63dd130289f7ec. This is the first settled forecast pair of five. On the original full-game lines Washington won, Washington -1.5 covered and 6.5 settled Under. The [registered totals comparison](2026-12-20-nhl-prospective-ordered-totals.md) awaits the full window. This run records its settlement only.

| Frozen forecast | Winning event | Probability | Binary Brier | Log loss |
|---|---|---:|---:|---:|
| Day-0 V1 | Washington win | .606560 | .154795 | .499951 |
| Week 8 Structural | Washington win | .632939 | .134734 | .457382 |
| PuckCast early / game-day | Washington win | .619800 | .144552 | .478358 |
| MomentumNHL | Washington win | .589000 | .168921 | .529329 |
| Neutral reference | Washington win | .500000 | .250000 | .693147 |
| Day-0 V1 | Washington -1.5 cover | .370556 | .396200 | .992752 |
| Week 8 Structural | Washington -1.5 cover | .348919 | .423907 | 1.052917 |

Native ML/PL release identities are in the [forecast ledger](../results/2026-12-21-nhl-native-first-pairs.json), file SHA-256 b0a31662dae69995021bd18612700a0d4b2ffec0364bc14fe27f530e3c16c662. Pregame source capture 16:04 UTC, feature cutoff December 21 exclusive, [actual start](2026-12-21-nhl-wsh-tor-start.md) 19:08 UTC. Join both PuckCast editions and MomentumNHL from the [publisher comparison](2026-12-21-nhl-ml-pregame-agreement.md) by official ID, away/home order and scheduled UTC start. Both PuckCast ledgers have the same digest and values, so count one physical game in each horizon. Native PL selection is stored as WSH -1.5 with numeric line -1.5. With both tabulated events realized, compute (1-p) squared and minus natural log(p), using unrounded probabilities. Matched identity, official REG final, both PL lines and the totals line were verified. The native PL and ML models order differently on this game. One game and one date yield no estimable between-date uncertainty, multiplicity-adjusted ranking or model decision. No price or wager evidence used.

Base ee7e47b. All 32 scoped tests passed with python -m unittest discover -s scripts/research -p "test_nhl*.py" -q. Next reconcile the four later actual starts and finals and keep the ML and PL comparisons paired by physical game.
