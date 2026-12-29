# December 29 pregame totals freeze

December 29, 2026 from 7:19:58 a.m. Central. [PR #80](https://github.com/jbergmann56/sports-betting/pull/80) start 9cf164bc66be53bf551009254300ce4da6c1812d. Main a49a4a255f3df1a775e8b55cc466081980d8decd. [Registered ordered totals study](2026-12-20-nhl-prospective-ordered-totals.md) · [Separate 6.5 cohort](2026-12-19-nhl-prospective-totals-cohort.md).

**All 11 official games have complete native Day-0 V1 and V15 V6 totals forecasts in the same run.** Six at 6.5, four at 6 and one at 5.5. Preserve the first complete set before play. Include 11 in ordered totals and only the six at 6.5 in the separate fixed-line study, pending independent remote receipt, actual start and matching official settlement. Keep the [December 21 five](2026-12-21-nhl-native-recovery.md) separate. Freeze new observations without changing them on later runs. No grading, model comparison, P&L, promotion, sizing or app change. The 28-day study remains sealed through January 17. Keep the separate eight-week study on its own endpoint.

## Evidence

- The prior watch had no December 29 match. At 13:20 UTC the expected-empty check stopped on a new research run. The SQLite catalog had two NHL pipeline runs, 18 model registrations and 558 score rows. The new registration has no direct model score links. The saved inputs include all native outputs. Checked 44 manifest and member references for NHL_V11_RESEARCH_2026-12-29_6796531045f2, registered at 13:13:54.025243 UTC against NHL_V11_BETSHEET_AUTHORITY_20261128. The [source ledger](../reproduction/nhl-2026-12-04/dec29_native_sources.csv) preserves individual file times and digests. The first pinned registration is a local clock. Use the first verified GitHub receipt as a separate conservative upper bound on availability. Do not backdate the forecasts to the bookmaker capture.
- The shared feed was as of 13:13:14 UTC, received 13:13:35.475268 UTC. Native processing began 13:13:36.124361 UTC. Retained original response and metadata at data/daily/NHL/runs/2026-12-29/20261229T131321Z/capture/captures/20261229T131333Z_7e4d7f, attempt 0004_NHL_v2_league_prematch. Full body SHA-256 9b040a78b957493e1bfb3c235ae01719e1cfd68768c36fa294d93958a3e92ea3. Manifest a97dfe6a8e1e4f85df5351da0d8f195d051e6d6abc892408379ad843c1886844. Both main Game sides matched event, market, outcome, price, line and odds. The saved-input release remains research only. No price-based conclusions.
- [Pregame pairs](../reproduction/nhl-2026-12-04/dec29_native_pairs.csv) SHA-256 83fcce803d16f8cdc3a53ed6b6bb30335bad11493a1dbfb9be60b662b7397eb8 normalized to LF. All 22 primary and 11 descriptive Week 8 vectors agreed with the combined file on both sides, with finite probabilities summing to one within 1e-10. Used original release and artifact identities. No regenerated forecast. The input state listed 625 prior games through December 28 with an exclusive December 29 cutoff. Examined dates only, without evaluating earlier holdout results. All 22 team history dates precede the cutoff. Full-game settlement including overtime and the shootout goal must be verified at closeout.
- [Watch ledger](../reproduction/nhl-2026-12-04/dec29_slate_enrollment_20261229T132004Z.csv) preserves original first checks. Both official captures and the registered schedule agree on ordered teams, NHL IDs and scheduled starts. All were FUT. Earliest scheduled puck drop December 30 00:00 UTC. Continue monitoring for changes and preserve competing evidence separately. No interval, significance test, effect estimate or discovery applies to enrollment. Frozen v0.1 still lacks dated definitions and dispatch.

## Verification

From the [reproduction directory](../reproduction/nhl-2026-12-04/dec29_native.py) run

```powershell
python dec29_native.py "$HOME/Documents/ChatGPT/Gambling/outputs" C:/Github/Sports-Betting/data
python -m unittest test_dec29_native -q
```

Two executions reproduced three identical ledgers. [Four checks](../reproduction/nhl-2026-12-04/test_dec29_native.py) passed. The new watch record replaces the no-match assumption for this date. No changes to bundled original evidence.

From repository root, `python -m unittest discover -s docs/research/reproduction/nhl-2026-12-04 -p "test_*.py"` passed 343 tests and `python -m unittest discover -s scripts/research -p "test_nhl*.py"` passed 34. Staged scope, local links, pregame ledger and `git diff --cached --check` passed. Registry audit command `python -m unittest discover -s tests -p "test_nhl*registry*audit.py" -q` passed ten tests. Verification completed at 7:27 a.m. Central.
