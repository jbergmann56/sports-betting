# NBA Plan B · December 28, 2026 · 10 PM opening

Night 20261228. Opening [plan](PLAN.md) recorded before analysis at 117237cf00c7c37379428726076c8f83b38be853. Latest verified base 610a5beffa4ebe9d8d0019280759ab05cb94004f has both GitHub workflows passing. Original December 27 close and morning follow-up are carried forward separately. No missed opening or change to tonight's plan.

## N28-01 result

Four targeted metadata searches produced 92 results across queries and 60 distinct Library files. Six candidates merit bounded metadata/schema inspection. Source-hash queries returned 11 and 3 matches; execution/split and fold/cutoff queries returned 39 each. Each query used top_k=100, metadata_only, no filters, no cursor or warning returned, none saturated the requested limit. [Safe aggregate](DISCOVERY_2200.json) commit cfb47c6f9e1f8bbaecb9b86679cc282837017c5a records exact full queries and candidate metadata.

| Candidate | Catalog bytes | Basis for next review |
|---|---:|---|
| NBA_V27_2026_10_24_PREGAME_FREEZE_MANIFEST.json | 1,307 | Returned by both exact SHA256 searches |
| NBA_V27_1_RETROSPECTIVE_REPLAY_MANIFEST.json | 624 | Returned by original source SHA256 query |
| NBA_V27_1_REMEDIATION_MANIFEST.json | 1,704 | Returned by original source SHA256 query |
| NBA_V27_1_RECOVERY_FINDINGS.json | 762 | Returned by fold/cutoff query |
| nba_v27_1_independent_wf.py | 16,781 | Returned by both execution terminology queries |
| nba_v27_1_recovery_audit.py | 2,983 | Returned by fold/cutoff query |

All six catalog entries are version 1, created October 24, 2026. Catalog timestamps do not establish fitting times. These six are candidates from this query scope. They are not claimed to be newly created, globally undiscovered or original executed records. Contents, byte hashes, exact covered game dates and execution sample sizes remain unavailable for these candidates. No source code was executed. Account, wagering and unrelated file results were excluded from the shortlist without reading contents.

Hypothesis partially supported at discovery level. Candidate records exist, but exact source or coefficient identity inside each file remains unverified. Search relevance is not an exact-string proof. The catalog does not demonstrate fold memberships, original availability, fit/selection timestamps or frozen parameters. No untouched OOS gate passed.

## Sources, comparison and limitations

Eligible provenance identifiers are original NBA_DB_MASTER_RECONSTRUCTED_V27_AUTHORITATIVE.csv SHA256 f55989eca558908e6eb7d9075921a17a2fdc9853e0298a14c4b3c36353270485 and NBA_MODEL_AUTHORITY_V2_V27_CONFIG.json SHA256 df214c5ce427f4d39a86afd2fa301f3498e5eef77617a55e9b9e7b37f8d04771. The original CSV has 8,909 games spanning 2018-10-16–2025-06-22. Source-marked development is 7,588, holdout 1,321. Morning start-year mapping matched 6,276 declared records for five seasons with zero count discrepancy, five software tests passed. It is prior evidence, excluded from tonight's advancement totals.

No new game rows included or excluded, no model evaluation sample this run. The searches included all returned metadata and selected six plausibly relevant NBA provenance artifacts, excluding already inspected authority documents, operational sheets, accounts and unrelated projects. The December 8 catalog triage and December 12 reconstruction manifest recovery were reviewed to preserve completed scopes. These targeted fingerprint queries do not repeat their filename inventory or manifest analysis. Indexed ranked retrieval has incomplete coverage of unindexed or inaccessible files. There is no universal absence conclusion.

Frozen R3 NBA_AUTHORITATIVE_R3_20261029 and R4 baseline NBA_PREVIOUS_PRODUCTION_R4_20261030 share V27 authority. Core SHA256 R3 d416e0652cab1f25d3ff2b5cee2a4b52268f72b814d80d66a49eeb47343f376e and R4 774d6be233793179e86b8c818108ef0d2bdeb155d96eea0a2b0acde1d1c08864. V3 preserved. No feature or quote cutoff is established for the candidates. Prior November 6 retrospective comparison uses histories through November 5, 2026, 10,347 processed games per lane. Quote captures 21:57:05.950647–22:04:41.160960 UTC precede R4/R3 freezes 22:11:50.257752/22:11:53.081143 UTC. USER_BOVADA_UNTIMESTAMPED and absent original clocks prevent point-in-time certification.

| Prior November 6 retrospective, n=9 | R3 | R4 baseline | R3 minus R4 |
|---|---:|---:|---:|
| Margin MAE | 11.880177156 | 13.195627491 | -1.315450335 |
| Margin RMSE | 16.837697697 | 17.916613865 | -1.078916168 |
| Brier | 0.111675976 | 0.144720890 | -0.033044914 |
| Log loss | 0.398529641 | 0.473441168 | -0.074911527 |
| Total MAE | 12.803358189 | 12.803358189 | 0 |

These unchanged retrospective metrics do not certify prospective calibration or returns. The four retrospective cohorts (9/17/28/11) remain separate. No confidence interval estimated here. Calibration curves, prospective results, return, portfolio, Kelly and actual cash P&L metrics unavailable.

| Evidence measure | Previous verified checkpoint | This opening | Change |
|---|---:|---:|---:|
| Retrospective evaluated games | 65 | 65 | 0 |
| Reproduced forecasts | 390 | 390 | 0 |
| Checked feature values | 3,640 | 3,640 | 0 |
| Certified untouched OOS games | 0 | 0 | 0 |
| Newly verified execution receipts in this run | — | 0 | 0 |

Validation performed for discovery includes successful response parsing, query count arithmetic, distinct Library-ID aggregation, distinct shortlist names and no supplied continuation. No analysis script changed, no model/synthetic tests were needed for this metadata iteration. Exact query text and snapshot counts support audit, while future indexed search results may change.

## Status and next action

N28-01 complete for bounded discovery. N28-02 pending, next run. N28-03 pending conditional independent membership tests. N28-04 pending next evidence-supported real gate. N28-05 pending December 29 close. No plan amendments.

Next task is to retrieve the exact version-1 NBA_V27_2026_10_24_PREGAME_FREEZE_MANIFEST.json privately, verify catalog size and content hash, and preregister a top-level key/schema inventory followed only by source/coefficient identity and execution/fit/split/selection/cutoff fields. Exclude operational recommendations, wagers, prices and performance values. Record field names and missing evidence before deciding any further inspection. If insufficient, review the next named candidate under a new bounded protocol. Do not infer executed history by running recovered training code.

MOD-01 remains in progress and FEAT-01 partial. Zero of 39 formal tasks complete, 37 pending across EXT-01–10, MOD-02–09, FEAT-02–11 and SIZE-01–09. Exact blockers are original executed folds and final-fit/selection provenance, original November 6 inputs/provider receipts and historical clocks, real zero-day/20/25 transitions, 33 bridge exact-key gaps and original receipts for 47 bridge inputs. No immediate user input required for candidate inspection.

Detailed reporting remains in docs/engineering-policy.md with unchanged blob 730b27d89aff1a7b4d5c8f6143f56fd3c1e13f40. Safe records stay on draft PR60. Frozen R3/R4/V3, Plan A scoring, roles, tiers, authorization and sizing unchanged. Private file contents are absent from public output.
