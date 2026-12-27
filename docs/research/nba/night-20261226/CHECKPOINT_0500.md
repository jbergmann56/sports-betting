# NBA Plan B checkpoint — December 27, 2026, 5 AM Central

Night 20261226. Resume verified 4 AM checkpoint 1b89b301851b1898fcf5598410dbe2bfdbe670b1. Original PLAN.md unchanged. [Draft PR60](https://github.com/jbergmann56/sports-betting/pull/60).

## N26-04 objective and preregistered method

Hypothesis: the independent authorized Library catalog contains a clearly relevant original V27 authority/coefficient/fitting artifact. Baseline: frozen dataset identity established at 3 AM; retained SQLite metadata tracing at 4 AM found zero exact source/run-input links. Original final-fit and selection chronology unresolved.

[LIBRARY_PROTOCOL_0500.md](LIBRARY_PROTOCOL_0500.md), b19d5d63656732d8dee99d86e5047c9b60eecd5a, preceded the search. Five quoted filename/title queries, Library-only scope, metadata_only, top_k=100:
NBA_DB_MASTER_RECONSTRUCTED_V27_AUTHORITATIVE.csv; v27_coefficients.json; NBA_MODEL_AUTHORITY_V2_V27; NBA V27 authority; NBA final fit.

No date, outcome or model-performance filter. Search is a union without returned per-query attribution. Inspect metadata only, deduplicate by file identity, classify exact filename and narrowly matching authority names. The returned next_cursor is null, warnings empty. This establishes exhaustion of this returned search, not completeness of all saved files or archive interiors. No broad fallback needed after relevant leads were found.

## New numerical evidence

| Returned class | Distinct catalog identities | Catalog size per item |
|---|---:|---:|
| Exact declared dataset filename | 1 | 5,794,202 bytes |
| Authority CONFIG JSON candidates | 4 | 20,581 bytes |
| Authority MANIFEST TXT candidates | 2 | 1,693 bytes |
| Authority workbook candidates | 4 | 66,411 bytes |
| Total | 11 | Not summed as unique content |

Eleven returned rows, eleven unique file identities. Zero exact v27_coefficients.json filenames in the returned union. No source payloads read or recovered. Equal sizes and numbered filename copies do not establish byte identity or independence.

Exact declared dataset filename NBA_DB_MASTER_RECONSTRUCTED_V27_AUTHORITATIVE.csv is present. Unsuffixed NBA_MODEL_AUTHORITY_V2_V27_CONFIG.json, NBA_MODEL_AUTHORITY_V2_V27_MANIFEST.txt and NBA_MODEL_AUTHORITY_V2_V27.xlsx are present alongside numbered copies. Catalog-created timestamps span October 8, 2026 00:20:27.000471 UTC through October 21, 2026 22:20:03.882341 UTC. These are catalog dates, not training or original receipt dates. No data coverage, sample size or split membership is established by these filenames.

Private search receipt SHA256 6e8c2e171bf91cd97b164bbc1f1edaf58206a507670c15d623cffb3a38e61511 retained privately. It preserves exact source identities and references; these are excluded from public Git. Private Library receipt metadata verified. Use the exact unsuffixed manifest/config references in that receipt for the next bounded inspection.

## Interpretation and next decision

This run advances beyond the retained snapshot's negative result: independent catalog metadata identifies concrete authority-source leads. It does not verify that their contents match frozen coefficients or dataset bytes. Original final-fit/selection record remains missing. No promotion or OOS certification is supported.

Next bounded task, before the 6 AM reconciliation: preregister inspection of the unsuffixed original V27 manifest and CONFIG only. Retrieve via the authorized Library workflow using retained identities. Hash exact bytes; compare configuration with frozen coefficient hash df214c5ce427f4d39a86afd2fa301f3498e5eef77617a55e9b9e7b37f8d04771 and dataset declaration f55989eca558908e6eb7d9075921a17a2fdc9853e0298a14c4b3c36353270485. Inspect selected authority/fit/split metadata, excluding operational policy, sizing and market aggregates. No workbook or dataset-row parsing, refitting or original-timing inference from catalog dates. If sources differ, record exact identity mismatch rather than substitute them.

## Earlier identities, chronology and metrics — unchanged

Frozen R3 NBA_AUTHORITATIVE_R3_20261029 and R4 NBA_PREVIOUS_PRODUCTION_R4_20261030 share authority NBA_MODEL_AUTHORITY_V2_V27 coefficients. Core pins remain d416e0652cab1f25d3ff2b5cee2a4b52268f72b814d80d66a49eeb47343f376e / 774d6be233793179e86b8c818108ef0d2bdeb155d96eea0a2b0acde1d1c08864. Metadata declarations of 7,588 development, 6,276 chronological OOS and 1,321 holdout games remain unverified; no addition to certified samples.

Verified cumulative evidence remains 65 retrospective games in separate 9/17/28/11 cohorts, 390 reproduced forecasts, 3,640 independently checked feature values and zero certified untouched OOS. This run added zero games, forecasts, features, fits or prospective/cash observations.

| Earlier Nov 6 n=9 | R3 | R4 |
|---|---:|---:|
| Margin MAE | 11.880177156 | 13.195627491 |
| Margin RMSE | 16.837697697 | 17.916613865 |
| Brier | 0.111675976 | 0.144720890 |
| Log loss | 0.398529641 | 0.473441168 |
| Total MAE | 12.803358189 | 12.803358189 |

All four R3 rankings survived nine single-game deletions. These are prior retrospective diagnostics, not confidence intervals or prospective validation. Error/calibration changes this run, returns, Kelly/portfolio and actual cash P&L are unavailable.

Processed references cover October 16, 2018–November 5, 2026; all nine board-matched November 6 games included without outcome selection, 7–9 prior games per team. Quote captures November 6 21:57:05.950647–22:04:41.160960 UTC precede R4/R3 freezes 22:11:50.257752/22:11:53.081143 UTC. Source fields remain USER_BOVADA_UNTIMESTAMPED, so original feature/quote availability remains uncertified. Official final body retrieved December 27 supports later retrospective comparison only.

## Tests, artifacts and full status

Function scripts/research/nba_v27_catalog_summary.py SHA256 232cbf0a716172bb650245636424df4ed317f27299a7657735b17b7d4f31394f. Aggregate CATALOG_0500.json SHA256 bff72fd3b4bbefd953dbab4cd23d0cc4ed07ffcd37c605b8e5f7770eb5341f56. Run against retained private receipt. Determinism, two positive and two negative name fixtures, duplicate-identity handling and private-ID exclusion passed. Source payloads untouched. Public readbacks verified; research-path diff and CI checked after publication.

N26-01 replay complete for scope. N26-02 independent feature parity complete for scope. N26-03 comparison/source/deletion diagnostics complete for scope, original chronology/OOS gate blocked. N26-04 catalog discovery complete, original manifest/config inspection next. N26-05 pending 6 AM December 27 close. Original nightly plan unchanged, no newly missing slot.

Formal Plan B MOD-01 in progress, FEAT-01 partial; EXT-01–10, MOD-02–09, FEAT-02–11 and SIZE-01–09 pending. Zero of 39 complete, one in progress, one partial, 37 pending. Global blockers remain original inputs/provider receipts, final-fit/selection/split records, historical clocks and quote provenance, real zero-day/20/25-game transition validation, 33 bridge exact-key gaps, original receipts for 47 bridge inputs. No immediate user input required for the newly identified source inspection.

Frozen R3/R4/V3, Plan A scoring, roles, tiers and sizing preserved. No merge or promotion. Public writes restricted to docs/research and scripts/research. Raw/private/account data remain outside public Git. Standing detailed reporting instructions remain persisted in docs/engineering-policy.md.
