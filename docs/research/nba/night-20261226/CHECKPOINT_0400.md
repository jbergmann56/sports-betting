# NBA Plan B checkpoint — December 27, 2026, 4 AM Central

Night 20261226. Resume verified 3 AM checkpoint 43f382b0f8aae10ab7384a11a5068124ee3ad8fd. Original [PLAN.md](PLAN.md) unchanged. [Draft PR60](https://github.com/jbergmann56/sports-betting/pull/60).

## N26-04 objective, hypothesis and baseline

Trace the newly verified frozen coefficient and declared dataset fingerprints through retained source metadata. Hypothesis: an exact source or parent pointer identifies the original V27 authority/fit artifact. Baseline: dataset-byte identity verified at 3 AM, training cutoff/final-fit/selection chronology unresolved. [LINEAGE_PROTOCOL_0400.md](LINEAGE_PROTOCOL_0400.md), commit 99e13972e49923ecc59121c549e75b2198109297, preceded queries.

## Exact source, population and eligibility

Private December 15 SQLite snapshot, 250,294,272 bytes, SHA256 0e903234109cf8f44f04fcbdde4b5b7b720ba1483b3c1e18c2a29735e742dc0f. Only metadata tables md_source_files, md_run_inputs and source_files were queried using mode=ro and query_only. No outcome rows, source chunks, accounts, environment or notes were accessed. No new source payload recovered.

Targets:
- Coefficient SHA256 df214c5ce427f4d39a86afd2fa301f3498e5eef77617a55e9b9e7b37f8d04771.
- Dataset SHA256 f55989eca558908e6eb7d9075921a17a2fdc9853e0298a14c4b3c36353270485.
- Exact declared name NBA_DB_MASTER_RECONSTRUCTED_V27_AUTHORITATIVE.csv.

Exact hash/name matches are evaluated before broad filename matches for v27, final_fit, fit_record and coefficients. Filename candidates are bounded to 100 per table; exceeding the bound fails instead of truncating. Token-aware filtering rejects the Nov27 substring false positive. No arbitrary provenance text or Library pointer is published. Counts describe catalog records, not unique games, and are not summed across tables.

The catalog is a retained snapshot, not an exhaustive current Library inventory. No metadata-date coverage range is inferred from its label. It cannot prove an artifact absent from all sources.

## New numerical results

| Metadata surface | Population | Exact target rows/links | Broad filename candidates | Qualified candidates |
|---|---:|---:|---:|---:|
| md_source_files | 555 | 0 | 1 | 0 |
| source_files | 216 | 0 | 0 | 0 |
| md_run_inputs | 586 | 0 | N/A | N/A |

Zero exact parent links were available. The single broad candidate is history-through-Nov27.csv, which matches v27 inside Nov27. It was rejected without payload inspection. No original authority/fit source pointer was recovered from these surfaces. This result closes this bounded catalog query; repeating it without new metadata would duplicate work.

No new evaluated games, reproduced forecasts, feature values, fits, OOS certification or cash evidence. The chronology gate remains blocked. An explicit original fit/selection receipt tied to exact coefficients, source identities and split membership is still required. Registration dates, wrapper releases and filenames are insufficient.

## Frozen identities, chronology and earlier comparison

Coefficient authority NBA_MODEL_AUTHORITY_V2_V27 is shared byte-for-byte by R3 revision NBA_AUTHORITATIVE_R3_20261029 and R4 revision NBA_PREVIOUS_PRODUCTION_R4_20261030. Core fingerprints remain d416e0652cab1f25d3ff2b5cee2a4b52268f72b814d80d66a49eeb47343f376e and 774d6be233793179e86b8c818108ef0d2bdeb155d96eea0a2b0acde1d1c08864. The prior frozen package audit links the declared V27 dataset to packaged previous_historical_master.csv bytes; it does not establish final-fit execution.

Earlier model metadata declares development 7,588, chronological OOS 6,276 and holdout 1,321 games. These remain unverified split declarations. Do not add them to certified validation samples. All fourteen searched fit/selection provenance categories were absent from the selected 3 AM metadata views.

Prior retrospective evidence remains 65 distinct games in separate 9/17/28/11-game cohorts, 390 reproduced structural forecasts, 3,640 independently checked feature values and zero certified untouched OOS games. No pooled metric is calculated.

| Earlier November 6, n=9 | R3 | R4 | R3 minus R4 |
|---|---:|---:|---:|
| Margin MAE | 11.880177156 | 13.195627491 | -1.315450335 |
| Margin RMSE | 16.837697697 | 17.916613865 | -1.078916168 |
| Brier | 0.111675976 | 0.144720890 | -0.033044914 |
| Log loss | 0.398529641 | 0.473441168 | -0.074911527 |
| Total MAE | 12.803358189 | 12.803358189 | 0 |

All four R3 rankings survived nine single-game deletions at 2 AM. These overlapping retrospective diagnostics are not confidence intervals, prospective validation or actual cash P&L. Calibration, return and portfolio/Kelly metrics remain unavailable.

Earlier processed histories cover October 16, 2018 through November 5, 2026. All nine board-matched November 6 games were included without outcome selection; teams had 7–9 prior games. Recorded quotes span November 6 21:57:05.950647–22:04:41.160960 UTC; R4/R3 freezes 22:11:50.257752/22:11:53.081143 UTC. Quote fields remain USER_BOVADA_UNTIMESTAMPED. Original feature/quote timing is uncertified. Official final body retrieved December 27 supports later retrospective outcomes, not original receipt availability.

## Tests, artifacts and decision

Reproducible function scripts/research/nba_v27_source_lineage.py SHA256 e9d8a635d9b273d0225df8a2b64a6feb00f04518a33d7affc2c653b5c46c269b, commit 2a410870308b155f7c133f062b2382024deec2cd. Safe aggregate [LINEAGE_0400.json](LINEAGE_0400.json) SHA256 471d81e6ebd3ef262aa196d152fea1e0c2efb16ef04b8996188ba05ffff0849f, commit 762ae031deaacf97e4099d67006b8e83cce3707b.

Run python nba_v27_source_lineage.py ORIGINAL_SNAPSHOT. Deterministic repeat, exact snapshot hash before/after, two positive and two negative filename fixtures pass. Public readbacks verified; research-path diff and GitHub CI checked after publication. Metadata audit adds no evidence favoring promotion.

Next bounded task: search the authorized Library catalog for the exact declared authority filename and narrowly named V27 authority/coefficient/fit artifacts. Inspect metadata first; retrieve only an unambiguously relevant original source. This is an independent catalog surface with the newly identified name/hashes, not another query of this closed snapshot search. No immediate user input required.

## Full status

N26-01 frozen replay complete for scope. N26-02 independent feature parity complete for scope. N26-03 retrospective source/comparison/deletion checks complete for scope; original chronology and untouched OOS blocked. N26-04 frozen metadata and bounded retained-catalog tracing complete for scope; Library authority-source search next. N26-05 pending 6 AM December 27 close. No nightly plan change, opening gap or newly failed slot identified.

Formal Plan B: MOD-01 in progress, FEAT-01 partial; EXT-01–10, MOD-02–09, FEAT-02–11 and SIZE-01–09 pending. Zero of 39 complete, one in progress, one partial, 37 pending. Exact global blockers remain original input/provider receipts, final-fit/selection records, historical clocks/quote provenance, real zero-day and 20/25-game transition validation, 33 bridge exact-key gaps and original receipts for 47 bridge inputs.

Preserve frozen R3/R4/V3, Plan A scoring, roles, tiers and sizing. No promotion, merge or operational change. Raw/private/account data remain outside public Git. Public changes only docs/research and scripts/research. Detailed standing reporting requirements remain persisted in docs/engineering-policy.md.
