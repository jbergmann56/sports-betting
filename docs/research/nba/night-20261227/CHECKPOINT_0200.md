# NBA Plan B checkpoint — December 28, 2026, 2 AM Central

Night 20261227. Opening PLAN.md unchanged across midnight. Resume verified e37d8efdbf7b8467e4348f670c44ee550368dcf4 with both CI checks passed. [Draft PR60](https://github.com/jbergmann56/sports-betting/pull/60). Five checkpoints present this night.

## N27-03 objective, baseline and recorded adjustment

Hypothesis: exact raw columns Date and _date represent identical valid calendar dates for every record. Baseline: 61-field header, no exact duplicates but normalization collapsed Date/_date and failed the 1 AM schema gate. Preserve exact names and positions; no renaming or source repair. This is the recorded implementation adjustment, not a change of nightly priorities.

[DATE_PROTOCOL_0200.md](DATE_PROTOCOL_0200.md), 9e5a9a060c86062f3071048cdfb046ed0d81cf04, preceded row access. Original NBA_DB_MASTER_RECONSTRUCTED_V27_AUTHORITATIVE.csv, 5,794,202 bytes, SHA256 f55989eca558908e6eb7d9075921a17a2fdc9853e0298a14c4b3c36353270485. Header SHA256 7c8dd930f10c3c91c273afb58ef18fcf010c9d1e744d4d16b72dba86623550cb.

Exact positions 2 and 59 (one-based), Date and _date. All records included; no outcome/feature/eligibility filtering. CSV framing traverses other fields, but only these two date values are interpreted, retained temporarily and aggregated. No other field values analyzed, no raw examples published. Limits 20,000 records, 1 MiB per logical record, fixed 61-column width. Strict ISO calendar dates or midnight UTC timestamps; no locale guessing, coalescing or imputation.

## New numerical findings

| Date integrity measure | Date | _date |
|---|---:|---:|
| Records framed | 8,909 | 8,909 |
| Valid ISO YYYY-MM-DD dates | 8,909 | 8,909 |
| Missing/invalid/unrecognized values | 0 | 0 |
| Outer whitespace | 0 | 0 |
| Non-midnight/non-UTC timestamps | 0 | 0 |
| Earliest date | 2018-10-16 | 2018-10-16 |
| Latest date | 2025-06-22 | 2025-06-22 |

All 8,909 raw string pairs and parsed calendar-date pairs agree, 100%. Zero differing or noncomparable pairs. No rows excluded or repaired. This count is dataset records, not yet verified unique physical games or training/validation membership.

The total equals the earlier declared 7,588 development plus 1,321 validation records arithmetically. No partition was tested this run; agreement of total alone does not validate either split, the declared 6,276 OOS subset, or actual fitting chronology. Do not count these records as new model evaluations.

## Decision and next task

Date-alias gate passes for this exact pinned version. Preserve Date and _date distinctly; record Date at exact position 2 as the chronology field for later aggregates, with _date verified as an identical alias. This resolves the local normalization ambiguity without changing source bytes. Original final-fit/selection/split execution and historical availability remain blocked.

Next task N27-03: preregister a metadata-only season/eligibility distribution using exact Season, Date, Holdout_2024_25, Holdout_Flag and Training_Eligible columns. Confirm exact header positions before reading. Inspect bounded categorical values/counts and date minima/maxima by season/flag, no outcomes or model metrics. Cap distinct season and flag categories, stop rather than infer undocumented encodings. Compare declared 7,588/1,321 only after explicit observed encoding is documented. No October/calendar season rule or training inclusion assumption from labels. Header/schema and date identity work is complete for scope and should not be repeated absent changed evidence. No immediate user input required.

## Model identities, chronology and earlier metrics — unchanged

Frozen R3 NBA_AUTHORITATIVE_R3_20261029 and R4 NBA_PREVIOUS_PRODUCTION_R4_20261030 share authority NBA_MODEL_AUTHORITY_V2_V27 and original CONFIG coefficient fingerprint df214c5ce427f4d39a86afd2fa301f3498e5eef77617a55e9b9e7b37f8d04771. Core R3 d416e0652cab1f25d3ff2b5cee2a4b52268f72b814d80d66a49eeb47343f376e; R4 774d6be233793179e86b8c818108ef0d2bdeb155d96eea0a2b0acde1d1c08864. V3 preserved. Source dates are dataset coverage, not feature availability or fit-execution dates.

Earlier processed references cover October 16, 2018–November 5, 2026, 10,347 games per lane, distinct from this original 8,909-record source. Nine fixed November 6 board matchups included without outcome selection, 7–9 prior games per team. Quote captures November 6 21:57:05.950647–22:04:41.160960 UTC precede R4/R3 freezes 22:11:50.257752/22:11:53.081143 UTC. USER_BOVADA_UNTIMESTAMPED provenance leaves original feature/quote availability uncertified. Official final body retrieved December 27 supports retrospective outcomes only.

| Earlier Nov 6 retrospective n=9 | R3 | R4 baseline |
|---|---:|---:|
| Margin MAE | 11.880177156 | 13.195627491 |
| Margin RMSE | 16.837697697 | 17.916613865 |
| Brier | 0.111675976 | 0.144720890 |
| Log loss | 0.398529641 | 0.473441168 |
| Total MAE | 12.803358189 | 12.803358189 |

All four R3 loss rankings survived nine single-game deletions. Overlapping retrospective diagnostics are not confidence intervals or prospective validation. Cumulative evidence remains 65 outcome-evaluated retrospective games in separate 9/17/28/11 cohorts, 390 reproduced forecasts, 3,640 independently checked features and zero certified untouched OOS. No pooled performance. This run adds zero evaluated games, fits or certified OOS. New error/calibration estimates, prospective validation, returns, portfolio/Kelly and actual cash P&L unavailable.

## Tests, artifacts and full plan status

Function scripts/research/nba_original_date_reconciliation.py SHA256 34ddba23c88a18794f60402ca02b24d5854096be12434eb720d159a55764f230. Aggregate DATES_0200.json SHA256 32d379446c3bfe55f10012f005bdc9a11835019e87e673cd6720afe21cba8167. Call validate(original_dataset_path), serialize sorted keys indent2 JSON plus newline. Six fixtures cover ISO equivalence, locale rejection, invalid calendar, nonmidnight, empty and mismatched dates. Deterministic aggregate repeat and unchanged-source checks pass. Synthetic fixtures validate parser semantics, not model performance. Public readbacks and research-only path review verified; CI checked after publication.

N27-01 workbook inventory complete; N27-02 authority/receipt fields complete for scope, fit gate unresolved; N27-03 source identity/header/date reconciliation complete for scope, season/eligibility metadata next; N27-04 evidence-permitted remaining gate pending; N27-05 December 28 6 AM close pending. No missing opening/slot identified. Preserve failed 1 AM normalized gate as historical evidence; current exact-name date gate passes.

Formal MOD-01 in progress, FEAT-01 partial; EXT-01–10, MOD-02–09, FEAT-02–11 and SIZE-01–09 pending. Zero of 39 complete, one in progress, one partial, 37 pending. Global blockers original inputs/provider receipts, final-fit/selection/split execution records, historical feature/quote clocks, real zero-day/20/25 transitions, 33 bridge exact-key gaps and receipts for 47 bridge inputs.

Frozen R3/R4/V3, Plan A scoring, registry roles, tiers and sizing preserved; no merge, promotion or refit. Raw/private/account bytes outside public Git. Public writes only docs/research and scripts/research. Standing detailed reporting persists in docs/engineering-policy.md.
