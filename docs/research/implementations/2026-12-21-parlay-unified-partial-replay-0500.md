# Parlay validation — 2026-12-21 05:00 CT
Research night 2026-12-20. D1–D5 plan unchanged. Incoming PR #95 verified open/draft, branch research/parlay-validation-20261218, base main, 47 commits, 49 changed files. Incoming checkpoint and opening plan read from branch. Source revision pinned to 4d78479737e61dfe6877892ecf0344c2928e877b; both incoming workflows Research path guard and Verify repository contracts completed successfully.

## D1 / V4.2d — partial unified execution
Hypothesis: the previously reported 158 cumulative checks can execute under one exact pinned runner. Baseline 15/158 single unified run, 158/158 cumulative earlier replay, nine separate orchestration tests. Acceptance remains all 158 and nine self-tests, exact pins, exit zero. Direct git ls-remote again failed DNS, raw public source inaccessible via web; research library filename search did not identify a source bundle. Connector retrieved all 18 source file metadata and the required content for eight files. Eight were manually staged in a clean local directory and individually checked with git hash-object. One extra newline in evidence_sufficiency_20261219.mjs was detected, removed, and exact committed blob SHA verified before execution; mismatch run not credited for that suite.

Environment Python 3.13.5, Node v22.16.0, OpenSSL 3.5.5. Actual commands from staged directory: python unified_regression_20261220.py --self-test (9/9, exit 0); python unified_regression_20261220.py (final result below, exit 1). Intermediate runs 39 and 42 passing; do not add these to final count.

| Suite | Expected | Verified passed | Status |
|---|---:|---:|---|
| Original runner contract | 8 | 8 | passed |
| Extension adapter contract | 7 | 7 | passed |
| Historical quote record join | 9 | 9 | passed |
| Paired score duplicate blocks | 15 | 15 | passed |
| Redaction collision | 3 | 3 | passed |
| Evidence sufficiency | 13 | 13 | passed |
| Lineage archive | 5 | 0 | blocked |
| Nested source | 6 | 0 | blocked |
| Prospective timestamp | 7 | 0 | blocked |
| Prospective manifest | 12 | 0 | blocked |
| Integrated authentication | 10 | 0 | blocked |
| Exposure risk | 18 | 0 | blocked |
| Offer consistency | 25 | 0 | blocked |
| Proper score diagnostics | 20 | 0 | blocked |
| Total | 158 | 55 | incomplete |

Final JSON summary: scope synthetic_only, expected 158, verified_passed 55, passed_suite_cases 55, failed_suite_cases 0, blocked_suite_cases 103, error_suite_cases 0, success false. Single-run coverage improved from 15/158 (9.49%) to 55/158 (34.81%), +40 checks / +25.32 percentage points. Zero newly authored tests; prior cumulative replay remains 158/158, self-tests 9/9 reverified, not additive. Four fixture suites plus two contract suites actually executed. No claim of full success; the nonzero exit is correct for missing source.

### Exact local source pins
- unified_regression_20261220.py 7ce87250c8b123411a6c63f48f446194c20da06d
- research_regression_runner.py 5f48e91afb9a591ee0d0301fbbf7f8cf6d7c6b8f
- regression_extension_20261220.py 7ef84b5c7f9b53a5143ec9a6e66a17dce40e81c8
- test_research_regression_runner.py 4e2ab769a08c06c8a65a31e1e6f78d11527506fa
- historical_quote_record_join_20261220.mjs 9b721d369d789440064a5b95a340db43f0aef8db
- paired_score_duplicate_blocks_20261220.mjs 79f44c4d7c110e57eaa204d25aa3096121c3d965
- redaction_collision_fixture.py 84df111937b13899e4b0d53cf6649889a95d4bfa
- evidence_sufficiency_20261219.mjs 40014689d9023b8554000229658dec8fe3208baa

Remaining staging: eight fixture scripts and two supporting modules:
- test_lineage_archive_audit.py 12e739272fbebb8dee593cec7569cdc316f09350
- test_nested_source_audit.py f359f5d0429f4f29da50c9cc402caf1014c87183
- lineage_archive_audit.py 1df063fe481f37c6278a97d28762f014cb0e370c
- nested_source_audit.py 1045096e1a8e04839ec14c044451bef5848ae6e6
- prospective_timestamp_fixture.py cbf25ac4b2c1b07cf892bd18fa245d63f3a9bdff
- prospective_manifest_fixture.py 78617931e3bc456dc5184288ff69d0333ae507c8
- integrated_anchor_fixture.py 466f3f65074f8f8e9e5f068423f90511147eed46
- exposure_risk_fixture_20261219.mjs 55ae3a9d26db69328ad19d632f89cc6eb318f824
- offer_consistency_gate_20261219.mjs 984b9c22d7776ace4ab30566f24a73108b6ea5e5
- proper_score_diagnostics_20261219.mjs fabcc50cb05fea0c8a7ed859e805576ee15d7434

Local carry-forward ZIP parlay_regression_partial_stage_20261221_0500.zip, SHA256 41526be07e250fd79070656305e25e51dfa05ee2dc5dad6ddd8f333f41d1e54f, 10 members (8 exact public research sources, manifest and result JSON), CRC verified. Local artifact only, not uploaded to repository. No private files included.

## Empirical scope and decision
No new empirical samples, feature cutoffs, model releases, or sportsbook prices analyzed; no calibration, joint dependence or portfolio return inference. V3 independence and matched-exposure singles unchanged. Prior checkpoint reports 941 candidate records / 939 exact quote joins across three separate populations (Nov 25–26 NCAABB and Nov 22–23 NBA), zero authenticated predictions, zero authenticated offers. Counts are not independent games. Prior 51 canonical paired NBA market observations are research diagnostics only. Public rules rechecked Dec 21 at https://www.bovada.lv/help/sports-faq/parlay-betting : standard pushes/no action remove legs, all removed refund; live same-game rules differ. No historical price proof from public rules. No actual cash P&L analyzed.

## Status / next
D1 advanced but partial; D2 advanced earlier, native ledger and immutable time evidence missing; D3 blocked; D4 awaits qualified evidence; D5 closing assessment pending. Formal status unchanged: complete V1,V2,V3,V4.1,V4.2a,V4.2c; partial V4.2b,V4.2d,V4.3,V4.5,V4.6,V4.7,V4.8; blocked V4.4,V4.9; pending V4.10. Next stage remaining 10 files from pinned commit, verify all hashes, run unified and self-tests in one environment; reconcile opening plan at closing checkpoint regardless of remaining source transfer gap. No production source, champion, CI configuration, wager or private account data changed.