# NBA Plan B checkpoint — December 28, 2026, midnight Central

Night 20261227. Opening PLAN.md unchanged across midnight. Resume verified fdcafd09f3184981908e8f8e521bcff4f70a3165, both workflows passed. Opening, 11 PM and this midnight checkpoint present. [Draft PR60](https://github.com/jbergmann56/sports-betting/pull/60).

## N27-03 objective and protocol

Hypothesis: the independent original Library dataset is byte-identical to the authority-declared source and packaged previous historical master. Baseline: authority declarations and packaged dataset fingerprint verified; independent original CSV not yet verified. [DATASET_IDENTITY_PROTOCOL_0000.md](DATASET_IDENTITY_PROTOCOL_0000.md), commit 79c00de66d6bd1e1470a2adf52cb989b5299685d, recorded before materialization or dataset access.

Exact source NBA_DB_MASTER_RECONSTRUCTED_V27_AUTHORITATIVE.csv, selected by exact identity in pinned private catalog receipt SHA256 6e8c2e171bf91cd97b164bbc1f1edaf58206a507670c15d623cffb3a38e61511. Retrieved through authorized Library helper, no warnings. Raw source bytes remain private; source catalog IDs excluded from public Git.

Reference archive NBA_PREVIOUS_PRODUCTION_R4_20261030.zip, SHA256 41ba946be54fc4b6203df0f799b891ebd3a6164014bf070a713e187ce00193d6. Exact member nba_previous_production_r4/production/data/previous_historical_master.csv. Compare both hashes and complete byte arrays; no CSV decoding, header, row, date, season, outcome or account access.

## New quantitative identity evidence

| Identity check | Original Library CSV | Packaged historical master |
|---|---|---|
| Bytes | 5,794,202 | 5,794,202 |
| SHA256 | f55989eca558908e6eb7d9075921a17a2fdc9853e0298a14c4b3c36353270485 | Same |
| Matches original authority declaration | Yes | Yes |
| Direct full-byte equality | Yes | Yes |

Original file now independently verifies the source named by CONFIG, workbook and manifest. This is a new source-lineage result. It adds no training membership or fitting execution evidence. Filename, upload/catalog timestamp and effective date alone were not used to assert identity.

Rows parsed 0, header reads 0, new outcome evaluations 0, new fits 0 and new certified OOS 0. Data population, date coverage, season encoding, row keys, duplicates, training/validation membership and chronology remain unavailable from this raw-byte check. The previously declared 7,588 development, 6,276 chronological OOS and 1,321 validation counts remain unverified; do not add them to certified samples.

## Decision and exact next task

N27-03 byte-identity substep complete. Chronology substep still pending. Exact identity now permits a separately scoped inspection of the original dataset, without substitution or reconstruction.

Next task: preregister header-only decoding of this pinned CSV, at most the first logical CSV record with a fixed byte limit. Inventory column names/types of names only, identify candidate date/season/home/away/ID fields, and stop without row values. Then record exact eligible columns and season-boundary/counting rules before any later date/season/key membership aggregate. Exclude scores, margins, probabilities, prices, wagers, accounts and features from the initial metadata inspection. Fail on malformed/oversized header instead of expanding silently.

Original fit/selection/split execution receipt and historical availability requirements remain separate, unresolved gates. Byte identity supports a concrete source for the next bounded task; no promotion, refit, OOS label or Plan A scoring change.

## Earlier model, chronology and outcome evidence — unchanged

Frozen R3 NBA_AUTHORITATIVE_R3_20261029 and R4 NBA_PREVIOUS_PRODUCTION_R4_20261030 share NBA_MODEL_AUTHORITY_V2_V27, original CONFIG/coefficients SHA256 df214c5ce427f4d39a86afd2fa301f3498e5eef77617a55e9b9e7b37f8d04771. Core pins R3 d416e0652cab1f25d3ff2b5cee2a4b52268f72b814d80d66a49eeb47343f376e, R4 774d6be233793179e86b8c818108ef0d2bdeb155d96eea0a2b0acde1d1c08864. Original workbook 3a19e8ac08734764237cecde64738dc190b72325686c47b9dee4045da0ec0588. V3 preserved.

Prior seven selected workbook authority values exactly match CONFIG. In each A1:A40 label scan of AUTHORITATIVE_STATUS and VALIDATION, zero of fourteen explicit provenance categories found. Negative result bounded to those views, not whole-source absence.

Earlier processed references cover October 16, 2018–November 5, 2026, 10,347 games per lane. All nine fixed November 6 board games included without outcome/error selection, teams at 7–9 prior games. Quote captures November 6 21:57:05.950647–22:04:41.160960 UTC precede R4/R3 freezes 22:11:50.257752/22:11:53.081143 UTC. USER_BOVADA_UNTIMESTAMPED provenance leaves original feature/quote availability uncertified. Official final body retrieved December 27 supports later retrospective comparison only.

| Earlier Nov 6 retrospective n=9 | R3 | R4 baseline |
|---|---:|---:|
| Margin MAE | 11.880177156 | 13.195627491 |
| Margin RMSE | 16.837697697 | 17.916613865 |
| Brier | 0.111675976 | 0.144720890 |
| Log loss | 0.398529641 | 0.473441168 |
| Total MAE | 12.803358189 | 12.803358189 |

All four R3 rankings survived nine single-game deletions. These overlapping retrospective diagnostics do not provide confidence intervals or prospective validation. Cumulative verified evidence remains 65 retrospective games in separate 9/17/28/11 cohorts, 390 forecasts, 3,640 independently checked features and zero certified untouched OOS. No pooled performance. New error/calibration/return metrics unavailable. Prospective, portfolio/Kelly and actual cash P&L unavailable.

## Tests, artifacts and full status

Function scripts/research/nba_original_dataset_identity.py SHA256 e9a0b63f0599084a3dfad4145837790c51129216001cc32428a9576290ed5382. Aggregate DATASET_IDENTITY_0000.json SHA256 233baf28dd3d1194b26e3e80a3ca29a79872d074baf679b53598744f3a3498c1. Call validate(original_dataset_path, original_package_path), serialize sorted keys indent2 JSON plus newline. Deterministic repeat, original/archive immutability, identical-byte fixture and changed-byte/changed-size negative fixtures pass. Fixtures are identity tests, not model validation. Direct byte equality verified. Public readbacks and research-path diff verified; CI checked after publication.

N27-01 workbook metadata complete; N27-02 selected receipt declarations complete for scope, chronology gate unresolved; N27-03 byte identity complete, header/chronology work next; N27-04 evidence-permitted remaining validation gate pending; N27-05 December 28 6 AM close pending. Night plan unchanged, work advanced across midnight without duplicate outcome evaluation.

Formal MOD-01 in progress, FEAT-01 partial; EXT-01–10, MOD-02–09, FEAT-02–11 and SIZE-01–09 pending. Zero of 39 complete, one in progress, one partial, 37 pending. Blockers original input/provider receipts, final-fit/selection/split records, historical feature/quote clocks, real zero-day/20/25-game transition validation, 33 bridge exact-key gaps and original receipts for 47 bridge inputs. No immediate user input required for header metadata task.

Standing detailed reporting instructions remain persisted in docs/engineering-policy.md. Raw/private/account bytes outside public Git. Public writes only docs/research and scripts/research. Frozen R3/R4/V3, Plan A scoring, roles, tiers and sizing preserved. No merge, promotion or refit.
