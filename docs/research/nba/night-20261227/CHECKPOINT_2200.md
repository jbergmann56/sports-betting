# NBA Plan B opening checkpoint — December 27, 2026, 10 PM Central

Night 20261227. [PLAN.md](PLAN.md), 32ee91cd233e8d3a30d49f92a565e2608aab7203, recorded before analysis. Resume latest verified prior close e31b7414e7f45a9f845124ef6428716fd526bdad, both workflows passed. Opening present, no reconstructed gap. Preserve this plan through December 28 6 AM. [Draft PR60](https://github.com/jbergmann56/sports-betting/pull/60).

## N27-01 objective and eligible evidence

Hypothesis: original V27 workbook metadata identifies an explicitly relevant fit/validation receipt section. Baseline: original CONFIG/manifest match frozen coefficient identity but lack explicit execution/selection/split evidence. Eligible source only exact unsuffixed NBA_MODEL_AUTHORITY_V2_V27.xlsx from private catalog receipt SHA256 6e8c2e171bf91cd97b164bbc1f1edaf58206a507670c15d623cffb3a38e61511. Materialized via authorized Library helper, no warnings.

Workbook 66,411 bytes, SHA256 3a19e8ac08734764237cecde64738dc190b72325686c47b9dee4045da0ec0588. Only xl/workbook.xml and xl/_rels/workbook.xml.rels read. No worksheet cells, shared strings, formulas, outcome rows, accounts, scoring rules or sizing policy. Archive bytes hashed without parsing those sections. Original source remains private.

## New results and decision

| Workbook metadata | Count |
|---|---:|
| Worksheets | 10 |
| Visible | 10 |
| Hidden | 0 |
| Explicit fit/train/selection-named sheets | 0 |
| Candidate authority/validation sections | 2 |
| External worksheet relationships | 0 |
| Worksheet cells read | 0 |
| New evaluated games / fits / certified OOS | 0 / 0 / 0 |

Two candidate sections are AUTHORITATIVE_STATUS and VALIDATION. Other sheet names are SCORING_RULES, SEGMENT_EVIDENCE, FEATURE_ENGINEERING, ML_PARAMETERS, SPREAD_PARAMETERS, TOTAL_PARAMETERS, FOLD_METRICS and SCORING_PROTOCOL. No content or metrics are inferred from these labels. Candidate classification is a predeclared exact-name eligibility test, not evidence that a receipt exists. Workbook root contains only sheets metadata.

This establishes exact original workbook identity and identifies the next bounded inspection surface. It does not establish data coverage, sample membership, fitting dates, model parameter equivalence or validation results. Explicit original final-fit/selection/split records remain missing.

Next task N27-02: preregister exact metadata-cell inspection of AUTHORITATIVE_STATUS and VALIDATION. First inspect worksheet XML dimension and cell-type metadata without values; define bounded ranges and allowed authority/chronology fields before reading values. If sheets mix operational fields, filter by explicitly eligible keys and exclude policy, wagers, sizing, row outcomes and claimed performance metrics from chronology evidence. Do not open other sheets, evaluate formulas or refit. Stop at the declared range limit and report remaining evidence requirements.

## Earlier source identities, chronology and quantitative evidence

Frozen R3 NBA_AUTHORITATIVE_R3_20261029, R4 NBA_PREVIOUS_PRODUCTION_R4_20261030, V3 preserved. Shared coefficient authority NBA_MODEL_AUTHORITY_V2_V27, exact original CONFIG SHA256 df214c5ce427f4d39a86afd2fa301f3498e5eef77617a55e9b9e7b37f8d04771. Original manifest 48be9adc663de18e23c7df431d78ca52224e10cf4eaf358b0850bcfa7e4feb51. Declared dataset f55989eca558908e6eb7d9075921a17a2fdc9853e0298a14c4b3c36353270485 matches packaged previous master; independent Library dataset not yet verified. Core hashes R3 d416e0652cab1f25d3ff2b5cee2a4b52268f72b814d80d66a49eeb47343f376e, R4 774d6be233793179e86b8c818108ef0d2bdeb155d96eea0a2b0acde1d1c08864.

Prior manifest declares 7,588 pre-2024/25 development, 6,276 chronological OOS validation and 1,321 2024/25 validation games. These are unverified split declarations. October 7, 2026 effective date and Library catalog timestamps are not fitting receipts. No current workbook data range/sample count established by this metadata-only step.

Processed-reference histories cover October 16, 2018–November 5, 2026, 10,347 games per lane. Prior nine November 6 board-matched games included without outcome selection, teams at 7–9 prior games. Quote captures November 6 21:57:05.950647–22:04:41.160960 UTC precede R4/R3 freezes 22:11:50.257752/22:11:53.081143 UTC. Source fields USER_BOVADA_UNTIMESTAMPED, original feature/quote availability uncertified. Official finals newly retrieved December 27 support later retrospective comparison only.

| Prior Nov 6 n=9, unchanged | R3 | R4 baseline |
|---|---:|---:|
| Margin MAE | 11.880177156 | 13.195627491 |
| Margin RMSE | 16.837697697 | 17.916613865 |
| Brier | 0.111675976 | 0.144720890 |
| Log loss | 0.398529641 | 0.473441168 |
| Total MAE | 12.803358189 | 12.803358189 |

All four R3 loss rankings survived nine single-game deletions, no reversals. Overlapping retrospective diagnostics are not confidence intervals, prospective validation or cash results. No pooled performance across separate 9/17/28/11-game cohorts.

Cumulative verified totals unchanged: 65 retrospective games, 390 reproduced forecasts, 3,640 independent feature checks, zero certified untouched OOS. No new error/calibration/return estimate. Prospective, portfolio/Kelly and actual cash-P&L metrics unavailable.

## Tests and artifacts

Function scripts/research/nba_authority_workbook_inventory.py SHA256 b309d062e9e0a7ced6dca79df5ba1ed6ab3b8ee3fd66307d8e580899553c2480. Safe aggregate WORKBOOK_2200.json SHA256 f6e17ddeea11a65c3feb1af04c0bc49dbaa6b44e23cb0cbf029e3ccd7155be3a. Run validate(original_workbook_path), sorted-key indent2 JSON plus newline. Deterministic repeat, unchanged source hash, two positive/two negative name fixtures pass. No archived macros or formulas executed. Public readbacks and research-only path diff verified; CI checked after publication.

## Plan status, blockers and exact next action

N27-01 complete for metadata-only scope. N27-02 selected receipt inspection next. N27-03 dataset identity/chronology pending if workbook insufficient. N27-04 evidence-permitted remaining validation gate pending. N27-05 December 28 6 AM close pending. Completed prior-night work is carried forward and not repeated. No change to tonight's plan.

Formal MOD-01 in progress, FEAT-01 partial; EXT-01–10, MOD-02–09, FEAT-02–11 and SIZE-01–09 pending. Zero of 39 complete, one in progress, one partial, 37 pending. Blockers original input/provider receipts, final-fit/selection/split execution records, historical feature/quote clocks, real zero-day/20/25-game transition validation, 33 bridge exact-key gaps and original receipts for 47 bridge inputs. No immediate user input required for N27-02.

Raw/private/account bytes outside public Git. Frozen R3/R4/V3, Plan A operational scoring, registry roles, tiers and sizing preserved. No merge, refit or promotion. Public changes only docs/research and scripts/research. Standing detailed reporting instructions remain persisted in docs/engineering-policy.md.
