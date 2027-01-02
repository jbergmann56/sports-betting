# Parlay research 02:00 CT checkpoint — December 29, 2026
Night starting December 28. Opening plan at docs/research/plans/2026-12-28-parlay-validation.md, entry 8150e20d9f1173e8c3e9e3856d5f379d78fa1b67. PR31 closed unmerged; PR95 open draft, 100 commits/102 changed files at entry. Entry workflows Research path guard and Verify repository contracts both succeeded. Neither is evidence of full replay. No change to plan.

## E5.1 — recover pinned legacy runner dependencies
Hypothesis: restoring the three exact pinned lower-level runner dependencies permits the legacy orchestration group to execute real contracts and fixtures rather than report every case blocked. Baseline: previous 01:00 actual integrated partial run had 0/158 credited in legacy fixtures/contracts; 41/260 overall. Direct git ls-remote failed exit 128 (could not resolve host github.com). Local scratch was empty of prior reconstructed files; recovered six original files by connector at entry SHA and independently verified git hash-object for each:
| File (scripts/research/parlay/) | Git blob SHA |
|---|---|
| unified_regression_20261220.py | 7ce87250c8b123411a6c63f48f446194c20da06d |
| research_regression_runner.py | 5f48e91afb9a591ee0d0301fbbf7f8cf6d7c6b8f |
| regression_extension_20261220.py | 7ef84b5c7f9b53a5143ec9a6e66a17dce40e81c8 |
| test_research_regression_runner.py | 4e2ab769a08c06c8a65a31e1e6f78d11527506fa |
| redaction_collision_fixture.py | 84df111937b13899e4b0d53cf6649889a95d4bfa |
| historical_quote_record_join_20261220.mjs | 9b721d369d789440064a5b95a340db43f0aef8db |

Reproduce by copying only these six exact files into a fresh scratch directory, verifying the Git blob SHA above, then executing in that directory:
```sh
python -I -B unified_regression_20261220.py --root "$PWD" > legacy.json
```
Python 3.13.5 / Node 22.16.0. Exit 1 is expected with incomplete inputs. Final result: expected=158, verified_passed=27, passed_suite_cases=27, blocked_suite_cases=131, failed_suite_cases=0, error_suite_cases=0, success=false. Four suites passed, ten blocked. Earlier intermediate run credited 18; final result includes those 18, not additive.
| Suite | Expected | Credited | Status |
|---|---:|---:|---|
| Redaction collision | 3 | 3 | passed |
| Historical quote record join | 9 | 9 | passed |
| Runner contracts | 8 | 8 | passed |
| Extension contracts | 7 | 7 | passed |
| Lineage archive audit | 5 | 0 | blocked |
| Nested source audit | 6 | 0 | blocked |
| Prospective timestamp | 7 | 0 | blocked |
| Prospective manifest | 12 | 0 | blocked |
| Integrated anchor | 10 | 0 | blocked |
| Evidence sufficiency | 13 | 0 | blocked |
| Exposure risk | 18 | 0 | blocked |
| Offer consistency | 25 | 0 | blocked |
| Proper-score diagnostics | 20 | 0 | blocked |
| Paired-score duplicates | 15 | 0 | blocked |
| Total | 158 | 27 | incomplete |

Legacy group credit increased from 0 to 27 (17.09 percentage points) across different reconstructed workspaces. This is actual execution of the legacy group, not a new 260-case top-level adapter run. Last verified top-level result remains 41/260; do not add 27 to it as a consolidated result. No new distinct permanent tests, inventory 287, prior-night replay credit not counted again. All tests synthetic. Redaction collision test confirms that a short byte marker can remain in a timestamp even when the complete synthetic payload is removed, row count is zero, integrity is ok and original file is unchanged; retained-payload positive control detected. Quote join: order-independent selection/price alignment, unique exact record, matching snapshot, nonnegative lag <=120 seconds; test case uses 60 seconds, but output is always historical_record_only and empiricallyAuthenticated=false. Synthetic prices not observed offers. The two runner contract suites check missing/tampered files, assertion failure, skipped tests, count drift, malformed/duplicate output and process handling. No private account data used.

Remaining exact legacy dependencies: ten blocked fixtures above, plus lineage_archive_audit.py and nested_source_audit.py. Also recover the five remaining nightly reports and reassemble all prior top-level pins in the same workspace. Prior local scratch did not persist here. Avoid repeated partial reconstruction by using an authorized full checkout if available; no workflow or production edits. No additional code needed this run.

## E1/E2/E3/E4
Drive metadata query modified after 2026-12-29T07:00:00Z, names Phase7/phase7/scoreboard/availability/review/parlay: zero results. Search not exhaustive. Public Bovada primary/static booster pages currently show Dec28 promotional offers and conflicting advertised comparison prices for some combos; excluded. Rules page reference only, not a contemporaneous combined quote. https://www.bovada.lv/sports/specials/parlay-booster ; https://static.bovada.lv/sports/specials/parlay-booster ; https://www.bovada.lv/help/sports-faq/parlay-betting . No qualifying source admissions. Carry previous 34 forward games (10 strict, 1 supplemental, 7 provisional, 16 pending); 60/6/42 settlement sides, 95 candidate games, 204 singles quotes, zero qualified empirical parlay observations. Phase6 Joint Analog vs Phase7 Joint Tilt; Dec15 16:18 CT declared feature cutoff, Dec19 21:41 quote capture and 22:48 commitment; independent feature availability and quote executability unverified. No new predictive metrics, calibrated joint-dependence estimates, or actual cash P&L.

## Status
7/16 milestones (43.75%) unchanged. E5.1 partial: legacy dependency recovery and 27/158 child group execution; top-level 41/260 last verified at 01:00. E5.2 partial integration verified, full success path pending. E1/E2 partial; E3 pending eligible joint observations; E4 blocked by genuine offer/eligible joint observations; E5.3 pending complete CI verification. Next: reconstruct remaining legacy and nightly pins together or obtain authorized full checkout. Then run identity-aware adapter on entire 260-case target and separate 27 wrapper/classifier/identity tests. No production edits, refit, promotion, wagers, account data or secrets. New report CI not verified at write.
