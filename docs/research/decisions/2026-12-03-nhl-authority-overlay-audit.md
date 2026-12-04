# NHL authority overlay audit

December 3, 2026. The local project export contains a dated directional authority registry and several NHL research reports. These sources advance the evidence search, but they do not recover the frozen v0.1 segment registry.

The registry 08_GAMBLING_DIRECTIONAL_AUTHORITY_REGISTRY_2026_11_23_V2.json has SHA-256 248f7070fb1acb626c4702198b1741086a75057d0bfd76fc17ef89cff8309a9c. It identifies a later authority overlay with a November 10 actual-ticket cutoff and separate paper cutoff. Its NHL entries include:

- Total Under, 49 settled tickets and 48 decisive bets, with one push and positive net P&L. This is explicitly labeled current-model-proxy directional performance because original model attribution is absent.
- Puck line, 39 settled tickets across both directions, labeled a market watchlist. Mixed directions are not an atomic directional model segment.
- Total Over, 31 paper bets and 30 decisive outcomes for Week 8 Structural Lean. This is paper research authority only, with no actual stake or original positive-EV verification.

These entries are useful for locating source cohorts, but they cannot satisfy the unchanged v0.1 replay. The registry’s own fallback rule says that current-model labels must not be treated as frozen original recommendations. The paper row is not actual-ticket authority, and the mixed-side puck-line row cannot replace direction-specific segments.

The supporting reports preserve the model boundaries:

| Source | SHA-256 | Evidence |
| --- | --- | --- |
| 12_NHL_SRS_TRANSITION_REVIEW_2026-11-19.md | 78da7d18d61b6adfbc2a4f9dbc726779f026b03c33c311f2c01e67b871be302a | Legacy Structural Segment Champion uses previous-season weeks 1–7 and blended current-season week 8+ inputs. Day-0 is a distinct market-anchored scorer. |
| 15_NHL_PHASE1_2_EXECUTION_REPORT_20261119.md | ea49b49e55bd78cc3def39cf163d29665fc40f88e19794aac57cde44cf6d0d7 | Week 8 Structural remains research Challenger. Day-0 remains unchanged. V15 is a separate replay. |
| 17_NHL_OCT27_29_MATCHED_CHALLENGER_AUDIT_20261118.md | f2efa786a2ad0ad11c63a6d937d1e89cc47b658bcd456ec16ab729c2d5595bce | Day-0 narrowly beats V15 on a 25-game totals comparison. The sample is too small and quote times are unverified. |

## Decision

Use these records to seed a source-recovery checklist, not as the frozen registry. The next gate is exact v0.1 segment keys, score-row identifiers, and contemporaneous quote records. Preserve the later authority overlay separately. No model release, probability, tier, authorization, or daily betsheet changes.

Targeted local and connected-Drive searches for NHL_PROSPECTIVE_CHALLENGER_REGISTRY, PROSPECTIVE_CHALLENGER, and a Drive filename containing CHALLENGER returned no NHL registry artifact. The named registry remains a reference to missing evidence, not evidence that its contents are available.

## Additional source inventory (December 4, 2026)

The search was extended to the synchronized repository history and the two prior NHL research chats. A name/path scan of every reachable branch and tag, plus every unreachable commit still present in the local object database, found no registry file or tree entry matching `NHL_PROSPECTIVE_CHALLENGER_REGISTRY`, `PROSPECTIVE_CHALLENGER_REGISTRY`, or an NHL segment-registry artifact. The unreachable commits contained only the already-known Day-0 adapter, model registry migrations, and NHL betsheet fixtures. This scan is an evidence inventory, not a claim that GitHub or local object retention is permanent.

The referenced ChatGPT chats `6ac4f9bb-3918-83ea-8b87-5916eaaf1d5f` (NHL Bet Model Old) and `6adfd6ea-a168-83ea-97ca-49b504cbeaa4` (NHL Model Work) were read with bounded output. They preserve the 2022–25 price-reconstruction plan and small-sample Day-0/V15/MomentumNHL/PuckCast comparisons, but no exact v0.1 registry keys, row IDs, quote IDs, or frozen segment export. The chat records therefore remain prior discussion and research context, not executable authority.

The frozen replay gate is unchanged. Do not infer segment membership, prices, probabilities, tiers, or P&L from the workbook, overlay, chat text, or a reconstructed quote source. Continue with independent official-results and market-coverage audits while the exact registry and provenance-complete quote cohort remain unavailable.

## SQLite authority boundary

The synchronized `data/history.sqlite` was audited as the source of truth for observed quote and model records. Its SHA-256 is `55e8774b2c286df6d9f80c12b6afd81b2960ae8d37a63366df666a4868773577`. The NHL rows contain 60 events, 59 pregame physical games, and seven quote cohorts spanning `2026-11-06T21:57:04.862622Z` through `2026-11-11T06:34:56.673313Z`. `market_quotes` contains 118 rows per Moneyline, Spread, and Total market, including two `SPECIAL_NON_GAME` rows per market. The model ledger contains current NHL Day-0, ML V3, PL V1, and V15 records, with 64 spread rows lacking a quote ID because they are unquoted compatibility rows.

This database is therefore provenance-complete for the archived November 6–11, 2026 operational cohort, but it has no historical 2022–23, 2023–24, or 2024–25 quote records. It can validate frozen operational-row linkage and missing-input states, but it cannot fill the historical market slate or prove the v0.1 segment definitions. No historical quote, probability, tier, or P&L field was synthesized from it.

## Later authority-package recovery (December 4, 2026)

The connected Drive search recovered later, separately versioned authority packages. These are preserved as research evidence and are not substitutes for the missing frozen v0.1 registry:

| Package | Drive artifact | SHA-256 | Boundary |
| --- | --- | --- | --- |
| Unified authority V9 | `NHL_UNIFIED_MODEL_AUTHORITY_V9_PACKAGE.zip` (`1O2lzvWLUPX0nnsfNqdPYmx33NT6M-btc`) | `d085f66a6b28f809aa5746b9c13c9d6219ccd79e61a8611c236fb30caa4f3d48` | Later ML/PL/OU authority overlay; no production promotion beyond its stated releases |
| ML authority V3 nested package | `NHL_ML_MODEL_CURRENT_AUTHORITATIVE_V3.zip` | `17573bed423f4f428ce4603d868b370572abb1c9777f80c5bf8defa5f160b8a8` (manifest master hash) | MarketAnchor benchmark/champion research; no residual challenger promotion |
| PL authority V1 | `NHL_PL_MODEL_AUTHORITY_V1_PACKAGE.zip` (`1g1WSGr31whhyZAWSLREyKQH9OiKqx1PP`) | `004723f17b196fa125aee6b2357b61f69aee453882e8a626800ff4e1afb12366` | 2025 score export; README reports only 12 paired 2025 prices and no independent 2024 price validation |
| Total authority V2 | `NHL_TOTAL_MODEL_AUTHORITY_V2_PACKAGE.zip` (`1EUS0KdEr5o_xsN3-xaL3O527x-ZEpE7x`) | `2ee416d4e51e6d70ef0bcd49982484b01b7ebe4abb192e1bf1480d310148eecd` | 59 2025 quote rows, all timing-unverified; GradientResidual remains a Lean value shadow |
| Prospective Day-0 freeze | `NHL_FORWARD_SCORE_AND_FREEZE_2026_10_28.zip` (`1LsAM3HxZ4iyi4n3mgOL-xWphDjg_9EPy`) | `5fcfd939ea528a281ab315c03023e6e3db786bf35c96120021b95b05f09c8ddf` | 2026–27 prospective parameters; not a v0.1 historical segment registry |

The ML V3 walk-forward export is stronger market evidence than the prior workbook-only layer, but it is not yet offline provenance-complete under the project policy. For 2022–23, 2023–24, and 2024–25 it has direct selected observations for 1,399, 1,398, and 1,398 rows respectively (4,195 rows total), each with a source URL, page SHA-256, observation ID, selected book, SBR game ID, and snapshot type. The package does not include the raw page snapshots, so the hashes cannot currently be independently re-fetched and verified from the repository. The corresponding official-results target slate contains 4,198 physical games; the three missing ML rows are:

- `2022020485` (2022–23, Ottawa at Detroit, December 17, 2022);
- `2023020691` (2023–24, Chicago at Buffalo, January 18, 2024); and
- `2023021164` (2023–24, New Jersey at Buffalo, March 29, 2024).

All three target-slate rows remain explicitly `BLOCKED` for ML/PL/OU with `NO_VERIFIED_PAIRED_PREGAME_BOOKMAKER_QUOTE`. No price was filled from the later package for these games.

The PL and OU packages remain insufficient for the requested historical slate reconstruction: PL has no price columns in its frozen score CSV and documents sparse paired prices; OU labels all 59 available 2025 quote rows as historical timing unverified and has no independent 2024 validation. The prospective `DAY0_2026_27_FROZEN_SEGMENT_PARAMETERS.json` is a forward parameter freeze with unverified sportsbook timing, not the requested frozen v0.1 registry.

No exact `NHL_PROSPECTIVE_CHALLENGER_REGISTRY`, `PROSPECTIVE_CHALLENGER_REGISTRY`, or equivalent v0.1 segment export was found in these packages. Therefore the frozen registry replay and Champion-independent discovery pass remain gated. The recovered packages are retained as candidate source-recovery leads only; no model, probability, tier, authorization, Kelly, or daily-betsheet behavior changes are authorized.

The package audit is reproducible with `docs/research/reproduction/nhl-2026-12-04/authority_package_audit.py`, which accepts the external ML walk-forward CSV, official target slate, PL export, and OU export and emits hashes, per-season coverage, explicit missing IDs, and timing-unverified counts. Its offline tests are in `tests/test_nhl_authority_package_audit.py`. Against the current external artifacts it reports 1,399/1,400 ML rows for 2022–23, 1,398/1,400 for 2023–24, and 1,398/1,398 for 2024–25; the missing IDs are `2022020485`, `2023020691`, and `2023021164`. PL has 59 recorded-source-week rows, while OU has 59 price rows and all 59 are timing-unverified. The runner treats these as coverage evidence only and never promotes or synthesizes a quote.

## Season-keyed historical market-slate audit (December 4, 2026)

The same runner now emits a season-keyed slate map against the official target file `target_market_slate.csv` (SHA-256 `6641f642fc1efacd5aae1fe0420d4ebcf6a6fd04979c69f5e939ef76235f30f4`). The target contains 4,198 physical games: 1,400 in 2022–23, 1,400 in 2023–24, and 1,398 in 2024–25. The ML result is unchanged: direct-selected rows with complete package provenance are 1,399, 1,398, and 1,398 respectively; the three absent game IDs remain explicitly `BLOCKED`.

The PL export (`NHL_PL_2025_FROZEN_SCORES_V1.csv`, SHA-256 `4c26563dbaa1c8a802913c16c18e523218ef3c0045766c024d216d627da36748`) has no rows for 2022–23 or 2023–24. It has 1,398 outcome/model rows for 2024–25, including 59 `recorded_source_week` rows, but no price fields; these are outcome-only research records, not paired Bovada quotes. The OU export (`NHL_TOTAL_2025_FROZEN_SCORES_V2.csv`, SHA-256 `d6415cf64170b743df418ffffe9d313b58ca129043481eab8ca7889c196e8fe3`) has the same 1,398-row 2024–25 coverage and no rows for the earlier two seasons. Its 59 `price_available=true` rows all carry `Historical quote timing unverified; research only`. The 2022–23 and 2023–24 PL/OU slate fields therefore remain `BLOCKED`; no price, book, event ID, quote ID, or timing was inferred from these exports.

This season-keyed output closes the package-coverage accounting question but not the historical quote-reconstruction requirement. It does not alter the frozen registry gate, current champion probabilities, production roles, tiers, Kelly, P&L, or daily betsheet behavior.

## Independent chronological segment discovery gate (December 4, 2026)

Because the immutable v0.1 segment registry and its quote-linked rows remain unavailable, the later ML walk-forward ledger was tested only as a separately versioned research dataset. `ml_champion_independent_discovery.py` predeclares seven non-anchor candidate models and six single-field segment families (`phase`, `market_role`, `odds_band`, `disagreement_band`, `srs_alignment`, and `rest_regime`). It uses 2022–23 for discovery, calendar-week clusters for the paired Brier test against `MarketAnchor`, Holm step-down and Benjamini–Hochberg correction across all discovered hypotheses, and reserves 2024–25 for holdout evaluation only after a corrected discovery result passes.

On walk-forward input SHA-256 `6989cfc1220a52af9f463739013ff02633313ede1fc9c67a0400cf8465c70015`, the pass produced 175 hypotheses. The smallest unadjusted one-sided clustered p-value was 0.015842 (`OffsetLinear`, `rest_regime=Home B2B`), but the minimum Holm-adjusted p-value was 1.0 and the minimum BH q-value was 0.997939. No hypothesis passed the discovery gate; therefore no holdout candidate was selected and every research-only result was assigned `Pass`. This is a multiplicity-controlled no-promotion result, not evidence that every model is equally calibrated. The output preserves model-vs-anchor Brier/log-loss and calibration-gap diagnostics, but no production tier, probability, EV, Kelly, P&L, or authority changed.

## Chronological calibration and feature-regime audit (December 4, 2026)

The companion `ml_calibration_audit.py` evaluates all eight later ML probability columns by chronology, ten fixed probability bins, and 500 deterministic calendar-week bootstrap replicates. It reports Brier, log loss, calibration gap, ten-bin expected calibration error, reliability cells, and market-relative paired Brier intervals. On the same walk-forward SHA, MarketAnchor is the best of the listed models on the 2023 schema-selection slice (Brier `0.232416`); MarketPlatt is narrowly best on 2024 forward validation (`0.232482` versus MarketAnchor `0.232532`) but its paired bootstrap interval is `[-0.000649, +0.000569]`; OffsetLinear is best on the 2025 frozen test (`0.232101`) but its interval is `[-0.002142, +0.000730]`. GradientResidual is materially worse than MarketAnchor in the 2024 comparison (`+0.003111`, interval `[+0.000480, +0.006076]`).

The descriptive SRS-regime split contains 1,300 `previous_season` rows and 4,296 `current_season_pregame` rows. OffsetLinear's Brier is `0.237212` versus MarketAnchor `0.235958` in the former and `0.229421` versus `0.229934` in the latter. These are conditional diagnostics, not a causal proof that current-season weighting is superior; the regime labels and model parameters are inherited from the later package, and no refit or production change was performed. External PuckCast/MomentumNHL forecasts and verified historical quote timing remain unavailable.

## PL/OU 2025 market-specific calibration audit (December 4, 2026)

The separately versioned `pl_ou_calibration_audit.py` evaluates the later 2025 PL and OU score exports with the same fixed-bin calibration and deterministic 500-replicate week-block bootstrap controls. The PL file (SHA-256 `4c26563dbaa1c8a802913c16c18e523218ef3c0045766c024d216d627da36748`) has 1,398 outcome/model rows, zero price fields, 59 `recorded_source_week` rows, and zero quote-eligible rows. Its anchor Brier is `0.225981`; the Offset challenger is `0.225581` (difference `-0.000400`, interval `[-0.002860,+0.002019]`), while Legacy is `+0.000403` and Gradient is `+0.001599`; all intervals cross zero. These are outcome calibration comparisons, not priced puck-line performance.

The OU file (SHA-256 `d6415cf64170b743df418ffffe9d313b58ca129043481eab8ca7889c196e8fe3`) also has 1,398 rows, with 59 `price_available=true` rows; every one is marked historical quote timing unverified and zero rows meet the complete quote-provenance contract. Against the champion total probability, AdaptiveShadow has Brier difference `-0.000162` (interval `[-0.001741,+0.001842]`) and PoissonShadow `-0.000345` (interval `[-0.002385,+0.001917]`). The 2024 price-validation slice remains unavailable, so all PL/OU candidates remain research `Pass`; no EV, Kelly, P&L, production tier, or authority changed.

## Later registry exports: explicit boundary, not frozen v0.1 (December 4, 2026)

The package scan found two later, explicit registry CSVs. They are useful governance evidence but are not the missing historical v0.1 segment registry and cannot satisfy the unchanged replay gate.

- `NHL_ML_CHAMPION_CHALLENGER_REGISTRY.csv` (SHA-256 `e211430481619cb04ba0337d9ea48731fafcab678314b93a8de757d841f8d03e`) has eight later V3 model rows. `MarketAnchor` is the sole `production_probability_authority=1` row; five models are `Shadow only`, one is `Monitor only`, one is `Benchmark only`, and the registry has no production promotion. Its manifest chronology is discovery 2022, schema selection 2023, forward validation 2024, and frozen test 2025.
- `NHL_TOTAL_VALUE_CHALLENGER_REGISTRY_V2.csv` (SHA-256 `cc0248266a69c65b8691b59eb568211621f6e580c418ecc13ceb9faf12019189`) has four OU value rows: two `Lean` and two `Pass`, all with `production_promotion=False` and `price_validation_2024=UNAVAILABLE`. GradientResidual remains a monitored shadow; OffsetLinear is a comparator whose 2025 results reverse its 2023 signal.

The deterministic checker `docs/research/reproduction/nhl-2026-12-04/later_registry_audit.py` verifies the authority flags, promotion fields, research tiers, and missing 2024 price validation without importing the external files. These later registries corroborate the no-promotion boundary; they do not provide the v0.1 physical-game/calendar-block keys, contemporaneous quote IDs, or raw page snapshots required for historical replay and Champion-independent discovery.

The extracted ML V3 package itself contains 14 hashed analytical members, including the population CSV (`ab3c87bf7a2882ce50b596954abcf93e442dbce97d8ed642f39e4507bbad83fb`), walk-forward ledger (`6989cfc1220a52af9f463739013ff02633313ede1fc9c67a0400cf8465c70015`), registry (`e211430481619cb04ba0337d9ea48731fafcab678314b93a8de757d841f8d03e`), and authority JSON (`a8543cc47d718210f912c9ec6d13a5026bb878e364cab44c15d866430463a7fe`). Its manifest is SHA-256 `6fafd8aff2efd9f3f8ee10fc01fee20946cb2bef95abf4a57e99fea375acd525`, but no extracted file matches the declared `raw_sha256=79ddbe13affd746bb33044494258bcd51a80018c38f933072cca6338daa260e8` or `script_sha256=2d396f5a777f740980db94e64db5205f0fad53c21a9932800a1b4bc5beabc6b4`, and no `.py` source member is present. The new `ml_manifest_audit.py` records this as `offline_source_recovered=false`: package integrity is hash-pinned for the delivered members, while raw source/snapshot and executable scorer recovery remains incomplete.

The population ledger audit adds a precise coverage boundary. `NHL_ML_MODEL_POPULATION_V3.csv` (SHA-256 `ab3c87bf7a2882ce50b596954abcf93e442dbce97d8ed642f39e4507bbad83fb`) contains 6,545 unique game IDs and 6,545 unique model-observation IDs across season-end 2021–2025, with no invalid prices, inferred-outcome flags, or wager IDs. The target seasons corresponding to 2022–23 through 2024–25 (season-end 2023–2025) contain 4,195 direct-selected rows: 4,174 `historical_latest_pregame_consistent` and 21 `opening_fallback`, with zero `capture_time_unknown` rows. This confirms the target ledger's explicit timing classifications, but it does not restore the three absent target games or the raw source pages. The reproducible checker is `docs/research/reproduction/nhl-2026-12-04/ml_population_audit.py`.

## Later ML discovery-control audit (December 4, 2026)

The later ML exports do provide chronological evaluation roles: 32 metric rows cover eight models across 2022 OOS discovery, 2023 schema selection, 2024 forward validation, and 2025 frozen final test. The clustered log-loss export (`NHL_ML_CLUSTERED_LOGLOSS_COMPARISONS.csv`, SHA-256 `35ee97a9d766ccad8314c75e8fe6360505d3ae1f5ebda5e6b38e827c979af9bd`) contains seven model rows for each of 2024 and 2025, with 38 and 37 week clusters respectively. It does not contain clustered intervals for 2022 or 2023, and neither the clustered nor nomination export contains an explicit Holm, FDR, adjusted-p-value, or equivalent multiplicity field.

The nomination export (`NHL_ML_PRE2025_SEGMENT_NOMINATIONS.csv`, SHA-256 `59124f50f96c3ce7e9ed083e96665a2517935319570cadb8e41b6e5e125322b3`) has 132 rows, three qualified pre-2025 shadow rows, and every row explicitly marked `Shadow only; retrospective multiplicity; no production promotion`. The reproducible checker `ml_discovery_controls_audit.py` therefore returns `full_declared_discovery_gate=false`: chronology and partial clustering are present, but the full all-season clustered/multiple-testing control required by Plan A is not evidenced. This is a research-methodology limitation, not a reason to promote or reclassify any model.

## Champion-independent diagnostics in the later ML package

The later ML package contains a separately versioned discovery pass, but its results remain research-only because the exact v0.1 registry and raw page snapshots are absent. The metrics export `NHL_ML_CHAMPION_CHALLENGER_METRICS.csv` (SHA-256 `31abefae9a57d6ca9960badaa028e7e1ab373abbc34bb8f8e1315ea46c6f4d1d`) has four chronological roles: 2022 OOS discovery, 2023 schema selection, 2024 forward validation, and 2025 frozen final test. The selected schema is `phase + market_role + odds_band`, with minimum leaf size 75 and shrinkage 125 games.

The market-relative comparison is not a single-season promotion signal: MarketAnchor is best on the 2023 schema-selection slice (Brier 0.232416), MarketPlatt is narrowly best on 2024 forward validation (0.232482 versus MarketAnchor 0.232532), and OffsetLinear is best on the 2025 frozen final test (0.232101). The package conclusion is therefore unchanged: no residual challenger has stable holdout evidence to replace the market benchmark.

The segment nomination export `NHL_ML_PRE2025_SEGMENT_NOMINATIONS.csv` (SHA-256 `59124f50f96c3ce7e9ed083e96665a2517935319570cadb8e41b6e5e125322b3`) contains 132 retrospective nominations. Only three qualify as pre-2025 shadow candidates (OffsetLinear: disagreement `Model away 2-5pp`, disagreement `Within 2pp`, and `SRS near equal`); all 132 rows are explicitly marked `Shadow only; retrospective multiplicity; no production promotion`. The package's segment diagnostics and edge-threshold exports are audit evidence, not a replacement for physical-game/calendar-block keyed v0.1 rows. No A/B+/B/Lean/Pass tier is promoted from these retrospective nominations.

## Remote-branch and archive audit (December 4, 2026)

The remote NHL branches were fetched and audited directly (`codex/nhl-plan-b-continuation`, `feature/nhl-completed-results`, `feature/nhl-cross-assistant-replay`, `feature/nhl-modeldata-integration`, `feature/nhl-pasted-betsheet`, `feature/nhl-reproducibility-certification`, `feature/nhl-v11-authority`, `research/nhl-grand-salami-plan-20261203`, and `sport/nhl`). Their trees contain no registry file or quote cohort matching the required v0.1 artifact. Exact-term searches likewise returned only references in project documentation.

One historical reference is now precisely bounded: commit `b0785d8d0de39ae7306f425906039b13deb67f62` and its descendants mention `NHL_PROSPECTIVE_CHALLENGER_REGISTRY.xlsx (Data Dictionary)` as a reviewed project-library document, but no commit tree contains that file or a path-history entry for it. The referenced name is therefore a provenance lead, not recovered executable authority.

The NHL archive `data/GAMBLING_ROLLING_AUTHORITATIVE_QUOTES_AND_SCORES.zip` from `origin/feature/nhl-reproducibility-certification` has SHA-256 `a6ab7b0a36a0bedf6c55a769396034208b1fc98fe83edf4e6ced00b81effa9e1`. Its manifest covers the 2026 operational database (59 NHL physical games, 6,936 main-market quote rows, and 10,173 model scores across sports) and contains no 2022–25 market slate or segment registry. It validates the existing SQLite boundary but does not change the historical replay gate.

The current frozen operational role boundary was rerun read-only with `docs/research/reproduction/nhl-2026-12-04/frozen_registry_audit.py` and `data/history.sqlite` SHA-256 `55e8774b2c286df6d9f80c12b6afd81b2960ae8d37a63366df666a4868773577`. It returns 558 NHL model-score rows, 494 quote-linked rows, action statuses `PASS=441`, `RESEARCH_POSITIVE_EV=21`, and `UNSCORED=96`, with zero `production_authorized` rows. This verifies the current operational champion/challenger boundary without changing it; it is not the unavailable historical v0.1 registry replay.

The immutable Day-0 authority file `legacy_models/nhl_day0/NHL_DAY0_PRODUCTION_AUTHORITY_2026_10_26.json` is SHA-256 `e1190a673ef54a42b1145c83add783ff30bc56bf6f6179c7068b27e795808424`; its scorer source `day0_production.py` is SHA-256 `ae1f9c5bf3b26deb5b421a235c14bbb28a259429edfa198db422f05265107579`. The authority names Day-0 as champion for ML/OU/PL, keeps ML V3/PL V1/V15 as challengers, requires champion-first scoring, leaves Adjusted Kelly N/A, and authorizes zero stake. The database contains exactly 92 rows for each Day-0 market champion and zero authorized rows; all challenger releases remain separately attributed. No probability authority or production role was changed.

## Pre-2023 result and market gap audit (December 4, 2026)

The rebuilt historical master was reconciled against the official-results export using `docs/research/reproduction/nhl-2026-11-28/audit_master.py`. The external inputs are hash-pinned: workbook `NHL_DB_CLEAN_REBUILT_2025.xlsx` SHA-256 `bfbff62d7cd8ba4c2ca8082c39d1f826f64fa1eb9942a612480cdae6a44aa4fb`, official-results CSV SHA-256 `04f7d83be925db5b733153bd8c6ce96f135fa8b03dbe7998662b5e89c08aac91`, and audit CSV SHA-256 `3acdc03c8ae70fcabf2b0f6547b69b8046bac98f57a33c98f7e13357f94847c6`.

All 2,937 pre-2023 physical games have complete date, away team, home team, away goals, and home goals fields with `result_audit=MATCH`; each row retains the NHL API source URL, retrieval timestamp, and response hash. The results portion of the pre-2023 gap audit is therefore closed without synthesis.

The market gap is not closed: 293 pre-2023 games lack a paired moneyline, and 292 lack a total line. All 2,937 pre-2023 rows remain `BLOCKED` for ML/PL/OU with `NO_VERIFIED_PAIRED_PREGAME_BOOKMAKER_QUOTE`. Existing observed workbook prices are retained as historical evidence with unspecified book/timing where applicable; no alternate sportsbook, late quote, or inferred price was substituted. This preserves the explicit missing-data policy while identifying the exact remaining fields needed for any future historical slate reconstruction.

## Grand Salami chronology and research-tier disposition (December 4, 2026)

The recovered Grand Salami work was reviewed against the Plan A chronology and tier rules. The V14 archive inputs are reproducible: the 1,077-row daily history contains 850 regular-season slates, and the five weighted residual-bucket statistics reproduce the archived CSV exactly. This is input-distribution recovery only. The executable V14 scorer remains unrecovered, and its archived 87.5 example assigns positive push probability to an impossible half-line push. The saved example is immutable; any settlement correction must be a new version.

The separately versioned integer-goal lattice was evaluated in season-forward order on 2022–2025 market-sum proxies. It improved in 2022, but no lattice variant consistently beat the sumline Poisson benchmark in 2023–2025. Because the proxy is retrospective and has no contemporaneous Grand Salami line/price, its research disposition is **Pass for promotion** (failed stable holdout selection), not a production tier.

The aggregate home/away SRS proxy joined all 850 V14 slates to 6,112 game rows with zero reconciliation mismatches. On 728 forward-evaluation slates, structural SRS reduced pooled three-way Brier from 0.534297 to 0.513163 across all four seasons; a 113-block bootstrap interval was [+0.009687,+0.033688]. This is promising outcome-only evidence, but the candidate has no matched aggregate bookmaker lines, prices, settlement convention, market-relative calibration, or multiple-testing-adjusted wagering test. Its research disposition is **Lean** for further data acquisition only; it is not an A/B+/B wagering tier.

The earlier market-sum residual/recency comparison covered 692 regular-season non-push slates and found season drift without a stable advantage. Its disposition remains **Pass for promotion**. Any aggregate ML/PL/OU segment that lacks a contemporaneous, book-identified quote pair remains **BLOCKED/Unrated**, and no Grand Salami EV, ROI, Full Kelly, Adjusted Kelly, or cash P&L is inferred. The frozen V13/V14 authority, individual-game champions/challengers, original authorizations, and daily betsheet are unchanged.

## Dec 3–4 daily export authority audit (December 4, 2026)

The newest external provisional exports were inspected read-only with `docs/research/reproduction/nhl-2026-12-04/daily_export_audit.py`. The Dec 4 provisional CSV has 72 rows (24 each for ML, PL, and OU), with 24 Day-0 champion rows, 24 frozen-research-challenger rows, and 24 research-challenger rows. All 72 rows use `SAVED_INPUT_UNVERIFIED` quotes, have `authorized_stake_usd=0.0`, and have blank Adjusted Kelly. Its SHA-256 is `f22b1b33a3ead1491359c5157548e200dfc92126e6e6b455f5474ec44444d8ba`. The duplicated Chat-Betsheet CSV has the same 72-row role/market counts, zero stakes and blank Adjusted Kelly; its SHA-256 is `85f25a0e59b726e9ccd20d04cef768440d337944b5551c4fb56238ed3b7fa1ab`.

The accompanying `NHL-Dec03-04/nhl.sqlite` is an archived operational package rather than a new historical cohort. Its latest snapshot row is dated November 23, 2026 (snapshot SHA `0526e479aa488a3d153407c13e9507e4f79e332765fd4874276e8c52bd05c0f9`), with 26 forecast rows: five champion, four frozen-research-challenger, and 17 research-challenger. The quote status is `BOVADA_WEB_NEXT_EVENTS_NOT_BOOK_NATIVE_TIMESTAMPED` for all 26 rows, stakes are zero, and Adjusted Kelly is blank. The database SHA-256 is `d797d5faa057dac8b8f0d982d4973a03cb62569cd67783af2a172895f0bfae9f`.

The audit found no nonzero authorized stake or populated Adjusted Kelly in these artifacts. This confirms presentation-layer containment only; it does not validate historical quote timing, restore the v0.1 registry, or authorize any wager. No production probability, role, tier, Kelly, P&L, or daily-betsheet behavior changed.

## Sizing-governance field audit (December 4, 2026)

The new `sizing_governance_audit.py` inventories, but does not calculate or approve, sizing fields in the later ML/PL/OU score exports. ML walk-forward input SHA-256 `6989cfc1220a52af9f463739013ff02633313ede1fc9c67a0400cf8465c70015` has no Kelly, stake, exposure, dependence, or portfolio fields; its only uncertainty-like field is the direct-consensus probability IQR. PL input SHA-256 `4c26563dbaa1c8a802913c16c18e523218ef3c0045766c024d216d627da36748` has `recommended_kelly` populated on all 1,398 rows but every value is zero, with no Full/Adjusted Kelly, uncertainty, exposure, dependence, or portfolio fields. OU input SHA-256 `d6415cf64170b743df418ffffe9d313b58ca129043481eab8ca7889c196e8fe3` has 59 nonzero `gradient_value_full_kelly` values and 1,398 zero `recommended_kelly` values, but no Adjusted Kelly, uncertainty, exposure, dependence, or portfolio fields.

These fields are insufficient for the approved Adjusted Kelly methodology: calibrated probability uncertainty, available prices, open exposures, within/across-game dependence, and chronological out-of-sample growth/drawdown evidence are still absent. All three markets therefore remain `RESEARCH_ONLY_SIZING_BLOCKED`; no stake, Kelly, P&L, production tier, authorization, or daily betsheet behavior changed.

## Recovered V15 prospective package audit (December 4, 2026)

The October 27 prospective freeze contains a recoverable, separately versioned V15 artifact and scorer source outside the repository. The frozen model artifact `V15_CONDITIONAL_COUNT_V6.joblib` has SHA-256 `88dde89dcd47d4264e455bbc313cc79571eaf4be3547faf9ef7ce6fd4f1166ff`; the recovered `score_next_slate.py` source has SHA-256 `9068f17e2248aa5d658a8b2fef9beb33bf4645bdccf3aee5665d27908bd8d2ff` and contains the expected authority ID `NHL-MODEL-AUTHORITY-V15-2026-10-22`. The audit hashes the artifact and source but deliberately does not load or execute the external joblib in the repository test path.

The official result manifest is `ALL_FINAL` for 10 games and 140 model-only contracts, with no account P&L and `model_promotion=NONE`. The settled contract ledger has 140 rows across 10 unique games, all official NHL result URLs, zero authorized stake, and models `DAY0_CHAMPION`, `V15_JOINT_SCORE_RESEARCH`, and `FROZEN_V15_OU_CHALLENGER`. The paired bootstrap file SHA-256 is `24ad7ac4124c5301245577d7a69d55327bcfd90fe3cec006353867c9b8ca2af4`; every reported exploratory Brier interval includes zero and every row is explicitly research-only.

The archived paired results remain descriptive: V15 joint gains are `+0.010761` ML, `-0.026340` PL, and `+0.048042` OU, while the frozen V15 totals challenger gain is `+0.050318`; each 10-game interval crosses zero. This recovers prospective V15 evidence and a reproducible artifact boundary, but it does not recover the missing historical v0.1 segment registry or 2022–25 provenance-complete quote cohort. V15 therefore remains a research challenger with no production promotion, tier change, Kelly, P&L, authorization, or daily-betsheet change.

## External PuckCast/MomentumNHL baseline audit (December 4, 2026)

The local Dec 3–4 research archive contains saved PuckCast inputs, so the external-baseline requirement is more precise than simply “unavailable.” `puckcast03.json` (SHA-256 `ad92a84caa1bdd95c848a7a8bb4e8db0b65976570a9a42598bcf758dc0a1a6ab`) contains 12 ML forecasts for Dec 3, published at `2026-12-03T19:17:00Z`; `puckcast04.json` (SHA-256 `2af3d83c8dc733672cd3063b86e073747279e90d1fcd1525bf606380ecaaad48`) contains four ML forecasts for Dec 4. Both identify `https://puckcast.ai/predictions`, but both mark the source as `RENDERED_TEXT_UNAUTHENTICATED`.

The Dec 3 comparison archive (`comparison.csv` SHA-256 `7f002949c0660a99f7cde150d41c51cf0610e1786939cd6c3b8d88df9a474670`) has 72 research rows and 24 PuckCast ML EV rows; PL/OU PuckCast values are absent. Its external receipt (SHA-256 `78ddda839ccef679840c93d2649007532adf4171afba45fe9aafb3d49b37d7ba`) states that timing is publisher-timestamp-only and independent capture/quote synchronization is unverified. The Dec 4 comparison (`comparison.csv` SHA-256 `fe300f700c4d162923c9aeb10b9112034ef55fa0a05655e2747d751b2ff1e4b4`) has 24 rows but zero PuckCast EV rows because the saved four-game forecast did not meet the exact contract/date join used by the scorer.

MomentumNHL is not a usable external probability baseline in either comparison: populated status fields are `MOMENTUM_NUMERIC_PROBABILITIES_NOT_VERIFIED` and zero Momentum EV rows are present. All comparison rows retain `SAVED_INPUT_UNVERIFIED` quote status, zero production authorization, and research-only disposition. The accompanying NHL score response (`official-score-dec03.json`, SHA-256 `b1fa48f3e6126a4be19a32ef1213de16062c05ab8fe7b6b51a90427ca4b8c8aa`) contains 12 games but zero final games (`LIVE=6`, `PRE=3`, `FUT=3`), so no outcome-performance score is eligible. The reproducible `external_baseline_audit.py` therefore records PuckCast as an unauthenticated ML research comparator only, MomentumNHL as unavailable, and blocks any PuckCast performance claim until a final, provenance-complete result snapshot exists.

## Current Grand Salami quote boundary audit (December 4, 2026)

The current `NHL-Dec03-04` GS presentation was independently checked with `gs_quote_authority_audit.py`. Its 12-game `gs_spec.json` (SHA-256 `4a15ba80c71da85fe0b1322b12f2c367612875cc92720daac76e30df2d7dea80`) has `USER_PASTED_UNAUTHENTICATED` quote status and an explicitly unknown quote timestamp. The six-row `grand_salami.csv` (SHA-256 `3a4a7b78fd3d10782f62e1e6e8a73ba43577cfabda8d935f5cb6e9378057fdf9`) contains reconstructed GS Day-0 ML/spread and an independent Poisson sum total comparator; all rows are research-only with zero authorized stake and no populated Adjusted Kelly. Its companion audit (SHA-256 `3e8fde05175bbc913b26d42da276197ee2e6674999af02f634879ce8ac59b4bc`) marks the original totals CDF `NOT_CERTIFIED`.

This confirms current GS rows are presentation evidence, not a verified historical V13/V14 quote cohort. The executable V14 scorer, book-native event/market-side IDs, synchronized quote timestamps, and historical GS prices remain open; no GS authority, tier, EV, Kelly, P&L, or daily betsheet behavior changed.
