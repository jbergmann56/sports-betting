# Parlay research 01:00 CT checkpoint — December 29, 2026
Night starting December 28. Read opening plan and midnight checkpoint at 8c4153ecab5b43b449054387ef128b7503afe6b7. PR31 closed unmerged, PR95 open draft (99 commits/101 changed paths at entry); previous head workflows Research path guard and Verify repository contracts both completed successfully, not consolidated certification. No plan change.

## E5.1/E5.2 — actual subprocess integration, partial workspace
Hypothesis: the identity-aware adapter correctly retains verified passing cases and classifies missing inputs as blocked when actual pinned child processes return nonzero. Baseline original replay_inventory_20261228.py, candidate replay_identity_20261229.py. Direct git ls-remote failed exit 128 (could not resolve github.com); reconstructed eight exact files via repository connector at entry commit, with independent local git hash-object matches. These are synthetic research fixtures, no observed prices, historical model refit, or additional empirical observations. Files and Git blob SHA:
- scripts/research/parlay/replay_inventory_20261228.py 34133992b7f37c43f095f2a58285d97eae690278
- scripts/research/parlay/replay_child_status_20261228.py 0091032f8cf5ef36e1d1c9b7ba9c2f1dbeed0f7f
- scripts/research/parlay/replay_identity_20261229.py 3fd2f33abbaeac50760beb0fb11353fb17d31001
- scripts/research/parlay/unified_regression_20261220.py 7ce87250c8b123411a6c63f48f446194c20da06d
- scripts/research/parlay/night_regression_20261226.py dcca55943157adc8a3421044ac61b7129baeb0e0
- scripts/research/parlay/test_night_regression_20261226.py d04a563443c1add62d6d3fe83c3f2937e88e8630
- scripts/research/parlay/test_cohort_identity_calendar_20261228.py f964f24db0d1004af8cf9d30dc628cd851d95358
- docs/research/implementations/2026-12-25-parlay-snapshot-provenance-2200.md 3c5fc5bac6b0474a6fe7086e158089cb71cfabeb

Reproduce from a fresh scratch directory containing only these exact files in their original relative paths (not the full checkout), Python 3.13.5 / Node 22.16.0. Commands, with ROOT the scratch directory:
```sh
python -I -B "$ROOT/scripts/research/parlay/replay_inventory_20261228.py" --root "$ROOT" > baseline.json
python -I -B "$ROOT/scripts/research/parlay/replay_identity_20261229.py" --root "$ROOT" > adapter.json
```
Both processes exit 1, success=false, expected=260. Actual output:
| Parent suite | Expected | Original credited | Original status | Adapter credited | Adapter status |
|---|---:|---:|---|---:|---|
| legacy_fixtures_contracts | 158 | 0 | failed | 0 | blocked |
| legacy_orchestration | 9 | 9 | passed | 9 | passed |
| night_fixtures | 69 | 0 | failed | 8 | blocked |
| night_orchestration | 12 | 12 | passed | 12 | passed |
| cohort_calendar | 12 | 12 | passed | 12 | passed |
| Total | 260 | 33 | incomplete | 41 | incomplete |

Actual structured child payloads: legacy counts passed=0 blocked=158 failed=0 error=0 (all 14 suite IDs validated; three lower runner dependencies absent). Night counts passed=8 blocked=61 failed=0 error=0 (six suite IDs validated; one exact source report present, five absent). The eight snapshot chronology assertions run successfully; original wrapper discards that credit. Adapter credits 41/260 (15.77%) vs original 33/260 (12.69%), +8 or +3.08 percentage points; 219 genuinely blocked, no observed assertion failures. Not one complete replay, not empirical certification. The two comparison runs repeat existing tests; no new distinct permanent test cases. 287 total inventory, 260 target unchanged. Prior 268 cumulative passing cases not added again. Earlier partial reconstruction intermediate produced 21 credited before remaining pins were recovered; only final comparison counted here. Adapter actual subprocess integration verified on two structured groups in partial input conditions, full pass path still unverified. Non-JSON classification and startup dependency handling limitations remain.

Next exact reconstruction: research_regression_runner.py (5f48e91afb9a591ee0d0301fbbf7f8cf6d7c6b8f), regression_extension_20261220.py (7ef84b5c7f9b53a5143ec9a6e66a17dce40e81c8), test_research_regression_runner.py (4e2ab769a08c06c8a65a31e1e6f78d11527506fa), their pinned fixtures/support files, plus remaining five reports named in NIGHT SPECS. Need reconstruct exact sources in one workspace or run in authorized complete checkout. Do not add CI workflows to this research-path-only branch without checking guard and workflow permissions. No new code required by this run.

## E1/E2/E3/E4
Drive metadata query modified after 2026-12-29T06:00:00Z for names Phase7/phase7/scoreboard/availability/review/parlay returned zero records. Not exhaustive evidence of absence. Public primary and static Bovada booster pages on this run show Dec 28 promotional offers and differing historical comparison prices, excluded; standard rules are settlement reference, not offer receipts. https://www.bovada.lv/sports/specials/parlay-booster ; https://static.bovada.lv/sports/specials/parlay-booster ; https://www.bovada.lv/help/sports-faq/parlay-betting . No new qualifying forecasts, outcomes or offers. Carry previous 34 forward games (10 strict, 1 supplemental, 7 provisional, 16 pending), 60/6/42 settlement sides, 95 candidate games, 204 singles quotes, zero qualified empirical joint parlay observations. Phase6 Joint Analog vs Phase7 Joint Tilt, Dec15 feature cutoff and Dec19 quote/commitment; independent feature availability and quote executability unverified. No new empirical calibration, dependence estimates, or cash P&L.

## Status
7/16 formal milestones unchanged (43.75%); E5.1 partial (41/260 integrated partial execution); E5.2 actual nonzero/partial child integration confirmed; E5.3 pending; E1/E2 partial; E3 pending evidence; E4 blocked. Continue pinned reconstruction and complete consolidated execution; prioritize empirical source evidence once regression gate complete. No production edits, promotion, wagers, account data or secrets. New report CI not verified at write.
