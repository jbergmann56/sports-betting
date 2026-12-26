# NBA Plan B checkpoint • December 26, 2026, 2 AM Central

Night 20261225. [Opening plan](PLAN.md) unchanged. Resumed the 1 AM checkpoint d7dc564f1bbb4445a46093c5173c177d1152a3b8 with both CI checks passed. [Draft PR #60](https://github.com/jbergmann56/sports-betting/pull/60) remains open for review. Five checkpoints now recorded through this slot.

## N25-02 objective and hypothesis

Test whether the original NBA_R4_history_through_20261105.csv input or a named November 5–6 NBA history reference survives in the retained December 15 modeldata snapshot. The prior package contains verified R3/R4 code, coefficients and corrected master, but its default histories end October 28–29. The November 6 process supplied an explicit history override to both lanes.

The [protocol](HISTORY_SEARCH_PROTOCOL_0200.md) was recorded at e8c0bb4f9bf63d1ef551c01d0dfbabde56fff29a before source search. This is a metadata and retention audit with no performance-based selection.

## Sources and rules

Private December 15 snapshot, 250,294,272 bytes, SHA-256 0e903234109cf8f44f04fcbdde4b5b7b720ba1483b3c1e18c2a29735e742dc0f. SQLite mode=ro and query_only enforced. Fingerprint verified before and after.

Select md_source_files whose original name or member path contains NBA and history, legacy source_files with NBA/history names, and md_run_inputs joined to sport NBA md_model_runs with history paths or November 6 date tokens. Compare exact basename case-insensitively with Windows/POSIX separators. Also inspect NBA history filename references with normalized November 5–6 dates. Include all matching metadata, with no probability, EV, outcome, tier or result filter.

Read only selected names/paths, source hashes, parent hashes, byte/chunk counts and run IDs used for aggregate counts. For selected history hashes, query count(*) and sum(length(data)) in md_source_file_chunks. No payload contents, account records, environment_json, scorer_json, notes or historical game rows were read.

## Findings

| Metadata measure | Result |
|---|---:|
| Exact filename in named source metadata | 0 |
| Exact filename in legacy source metadata | 0 |
| Exact filename in NBA run input references | 0 |
| Nearby November 5–6 NBA history source references | 0 |
| Nearby November 5–6 NBA run input references | 0 |
| NBA-named history sources | 15 |
| Legacy NBA history sources | 0 |
| NBA runs with history references | 21 |
| NBA history input references | 21 |
| Distinct referenced history hashes | 8 |
| Distinct path/hash groups | 9 |
| Selected hashes, named sources plus run references | 16 |
| Selected hashes with matching stored lengths/counts | 16/16 |
| Total retained bytes for selected hashes | 13,671,518 |
| Source payload bytes read | 0 |

The 21 run references use filenames labelled through November 27 and December 7, 9, 10, 11 and 12. They comprise nine path/hash groups and eight distinct hashes, including one hash referenced under two through-date paths. These are filename labels and cannot authenticate actual content dates or availability.

The eight separately named retrospective source hashes have labels from November 30 through December 7. Seven of the eight run-reference hashes overlap the fifteen named NBA history sources; one additional run-reference hash brings the selected union to sixteen. All sixteen have matching stored chunk lengths/counts. Length/count parity does not verify payload digests or completeness of historical coverage, because payloads were not read.

## Interpretation, missing evidence and next action

No exact original November 6 history was found within the inspected metadata surfaces. That narrows the blocker to original archive/member or differently named source recovery. It does not prove universal absence, nor permit treating a later history as the original. The original extension hash is unknown, so a renamed exact-content match cannot be recognized from metadata alone.

Next N25-02 action is the known November 7 saved archive pointer libfile_6e1b925328e48191933bbaeace270213 from the 11 PM ledger. Inspect its NBA history/manifest/adapter inventory for a retained original November 6 extension or an explicit provenance link. If none is present, compare independently reconstructed history only under a preregistered protocol with provider receipts and clear provenance.

The nine November 6 games and 54 forecasts from midnight remain candidates with no new admission, feature replay or outcome evaluation. New MAE, RMSE, calibration, Brier/log loss, confidence intervals, returns, portfolio/Kelly, prospective and actual cash-P&L metrics are unavailable for this iteration.

Stored package revisions remain NBA_AUTHORITATIVE_R3_20261029 and NBA_PREVIOUS_PRODUCTION_R4_20261030, with both cores and parameter/master fingerprints verified at 1 AM. Original November 6 recorded quote captures span 21:57:05.950647–22:04:41.160960 UTC, R4 freeze 22:11:50.257752 and R3 freeze 22:11:53.081143. Quote-source fields remain USER_BOVADA_UNTIMESTAMPED. Feature cutoffs, quote consumption, process identity and prior-team game counts remain unauthenticated.

Previously established retrospective evidence remains 56 games across separate 17/28/11 game samples, 336 reproduced forecasts and 3,136 features. December 14 n=11 R3/R4 margin MAE remains 10.7453/10.8561, Brier 0.19660/0.22421. Certified untouched OOS remains zero.

## Reproduction, tests and scope

Run validate(private_snapshot_path) from scripts/research/nba_nov06_history_search.py. Serialize sorted keys, indent 2 and a final newline to reproduce HISTORY_SEARCH_0200.json. Function SHA-256 c376dac1036b80076f4b95209cb4e84fa4dbec13b1e255d85c26b9673103366c. Aggregate SHA-256 83458e2cd730dc2794cbf813408ac488382d05a5c9412a4ee1554b563ba9b191.

Deterministic replay, unchanged full snapshot fingerprint, five positive and seven negative filename fixtures passed. Fixtures cover path separator/case handling, dashed dates, suffix/prefix false positives, wrong sport, wrong date, non-history file and missing values. The safe aggregate contains selected-source retention metadata, with no raw history, probabilities or account contents. New files were read back exactly after publication. Final path review and CI checked separately.

## Full status

N25-01 complete for catalog inventory. N25-02 partial, now with the retained-metadata recovery route checked. N25-03 awaits original history and chronology. N25-04 ledger-discovery step complete. N25-05 awaits the 6 AM close. No plan change and no formal task newly complete.

Formal Plan B remains MOD-01 in progress, FEAT-01 partial; EXT-01–10, MOD-02–09, FEAT-02–11 and SIZE-01–09 pending. Across 39 tasks, zero complete, one in progress, one partial and 37 pending.

Remaining blockers include original history and historical clock authentication, final-fit/selection provenance, representative zero-day/first-ten coverage, 33 bridge exact-key gaps and original receipts for 47 inspected bridge inputs. No user action is needed for the identified next archive lead.

Preserve frozen NBA_R3_20261029, NBA_R4_V27_20261030 and NBA_V3_FULL_MARKET_20261122. No promotion, merge, Plan A scoring, role, tier or sizing change. Only docs/research and scripts/research files were written. Raw/private/account data stay outside public Git. Canonical detailed reporting persists in docs/engineering-policy.md.
