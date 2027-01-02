# MOD-01 / MOD-07 / MOD-08 — Nested population and coverage checkpoint

Manual continuation at December 29, 2026, 00:13 Central, night **20261228**, after the scheduled midnight checkpoint. Same approved N28-04 plan. This entry adds source-population verification; it does not create another scheduled slot, new forecasts or certified validation games.

## Objective and decision

Test whether the frozen V3 authority's declared nested development counts can be reconciled to the original calibration ledger and authoritative V27 game population. Hypothesis recorded before analysis in [NESTED_POPULATION_PROTOCOL.md](NESTED_POPULATION_PROTOCOL.md): excluding pushes and the initial priced 2019/20 season yields 1,523 spread and 1,502 total observations with prior-season training chronology.

**The arithmetic matches exactly.** All 8,439 game/market rows map uniquely to the original master with matching game key, date, season and holdout marker. Coverage is highly uneven. The original executed fold assignments, fold probabilities, fit receipts and selection history are still unverified. Keep MOD-01 open, MOD-07 and MOD-08 partial. No refit, promotion or Plan A change.

## Sources and scope

- Original private NBA_DB_MASTER_RECONSTRUCTED_V27_AUTHORITATIVE.csv, SHA-256 `f55989eca558908e6eb7d9075921a17a2fdc9853e0298a14c4b3c36353270485`, 8,909 unique games, seasons 2018/19–2024/25. Raw rows remain private.
- Original private NBA_MODEL_AUTHORITY_V3_FULL_MARKET_PACKAGE.zip, SHA-256 `0ebb3e6d635111d54e412254d4a180766beffe64f89d874c51cac64eb22bd81f`, 370,500 bytes. Six-member inventory already verified at the [midnight checkpoint](../night-20261228/CHECKPOINT_0000.md), not repeated here.
- Package member NBA_V3_FULL_MARKET_CALIBRATION_LEDGER.csv, SHA-256 `f9947c7e7932cc654a3ff9c82257117382f180a27fc24c605edcb0376148f0d3`, 1,517,685 bytes. Frozen Git blob `5e87931e1c9f07c9399c30dbb153fc3cdd235489` at `b20b5cbc80ec68cb9698a1297a8f8628790260ed`, [ledger](https://github.com/jbergmann56/sports-betting/blob/b20b5cbc80ec68cb9698a1297a8f8628790260ed/legacy_models/nba_v3_full_market/NBA_V3_FULL_MARKET_CALIBRATION_LEDGER.csv). Covers 2,854 unique games, October 22, 2019–December 14, 2024, and 8,439 market rows.
- Original V3 config SHA-256 `02d89a32ae590558549e876af0d2366fd0eea7fdb8c01386217fa62568356887`, scorer SHA-256 `5816e61209845c11229833eefba5491a2c5336164eb1b21b8f7832507bf517ff`. All remain frozen. R4 remains the comparison baseline and R3 the frozen challenger.
- Library full-text search of the Gambling folder returned 63 indexed hits with no continuation cursor. Relevant model hits were the already inspected V3 workbook/config/manifest and older V27 authority materials. Four title queries for build/nested validation returned no new candidates. Unrelated account records returned by search were excluded from reads and analysis. This is a search-access result, not proof that original records do not exist.
- Original conversation retrieval returned INVALID_ARGUMENT. Browser fallback to the attachment-origin conversation reached a signed-out Not Found page with no messages. No sign-in, message submission or source text recovery occurred. Original chat content remains inaccessible in this session.

No target-window finals, account records, cash P&L or new source backups were queried during this population iteration. Latest checked Dec 28 backup still has 57 LIVE manifests and zero Dec 29–Jan 25 candidate records; this run does not claim a later-backup check.

## Population and method

Use every ledger row, without EV, tier or edge selection. Require unique game/market pairs, known keys and markets, exact Date/Season/Holdout agreement, and W/L/P outcomes. Count coverage using the union of games across markets and show market intersections separately. Exclude pushes only from the candidate nested calibration populations. Exclude the first 1,312 master games (2018/19 warm-up) from the development-evaluation denominator.

A ledger appearance indicates an historical calibration record. It does not independently authenticate price timing, feature availability, an actual wager, or untouched out-of-sample status. Model feature cutoffs and quote as-of chronology remain unverified for this ledger. Fold train/test chronology below is candidate population chronology only.

| Master population | Game denominator | Games in any ledger market | Coverage | All three markets |
|---|---:|---:|---:|---:|
| Development evaluation, 2019/20–2023/24 | 6,276 | 2,498 | 39.80% | 2,385 |
| Reserved season, 2024/25 | 1,321 | 356 | 26.95% | 347 |

| Season | Master games | Ledger games, union | Coverage | Spread decisive / pushes | Under decisive / pushes | ML decisive |
|---|---:|---:|---:|---:|---:|---:|
| 2018/19 warm-up | 1,312 | 0 | 0% | 0 / 0 | 0 / 0 | 0 |
| 2019/20 | 1,143 | 954 | 83.46% | 931 / 23 | 903 / 17 | 952 |
| 2020/21 | 1,171 | 226 | 19.30% | 225 / 1 | 206 / 6 | 222 |
| 2021/22 | 1,323 | 1,294 | 97.81% | 1,275 / 18 | 1,273 / 21 | 1,235 |
| 2022/23 | 1,320 | 24 | 1.82% | 23 / 1 | 23 / 1 | 24 |
| 2023/24 | 1,319 | 0 | 0% | 0 / 0 | 0 / 0 | 0 |
| 2024/25 | 1,321 | 356 | 26.95% | 352 / 4 | 352 / 4 | 347 |

The reserved ledger is limited to October 22–December 14, 2024. A reserved season label does not establish season-wide market coverage.

## Candidate chronology and declared counts

For each market, designate the initial priced 2019/20 season as the candidate warm-up, then group later decisive development observations by season, using only earlier priced seasons as candidate training rows. This is a consistency hypothesis, not a recovered execution transcript.

| Candidate test season | Spread prior train N | Spread test N | Under prior train N | Under test N |
|---|---:|---:|---:|---:|
| 2020/21 | 931 | 225 | 903 | 206 |
| 2021/22 | 1,156 | 1,275 | 1,109 | 1,273 |
| 2022/23 | 2,431 | 23 | 2,382 | 23 |
| Total candidate tests | — | **1,523** | — | **1,502** |
| Original declared nested N | — | **1,523** | — | **1,502** |
| Difference | — | **0** | — | **0** |

All candidate training last dates precede first test dates. For spread the boundary pairs are March 11, 2020 → December 22, 2020; February 10, 2021 → October 19, 2021; June 13, 2022 → October 18, 2022. Under has December 23, 2020 as its first candidate test date, with the other boundary pairs identical. Full dates are saved in [NESTED_POPULATION_RESULTS.json](NESTED_POPULATION_RESULTS.json).

2021/22 contributes **83.72%** of the candidate spread tests and **84.75%** of candidate total tests. There are no priced 2023/24 tests in the ledger. Therefore aggregate nested summaries have limited evidence for stability across seasons.

## Earlier metric evidence, unchanged

The previous [V3 ledger review](V3_LEDGER_REVIEW.md) reproduced full-fit and reserved-ledger metrics. This iteration only verifies population arithmetic. It adds no error, calibration, return or uncertainty estimate.

| Source-reported nested metric | Spread | Under |
|---|---:|---:|
| Declared N | 1,523 | 1,502 |
| Brier | 0.2508843536 | 0.2497516837 |
| Log loss | 0.6949277927 | 0.6925248230 |
| Per-game nested probabilities recovered | 0 | 0 |
| Independently reproduced nested metrics | Unavailable | Unavailable |

The original summary reports these values, but the missing original predictions prevent independent metric reproduction and uncertainty estimates. Full-fit ledger predictions must not replace them. No new R3/R4 comparisons were run. Existing 2,632 historical paired games and 154 graded retrospective captures remain separate, with four pending Dec 28 finals and **zero certified untouched pairs**. Prospective and actual cash return metrics remain unavailable.

## Tests and reproducibility

[Research script](../../../../scripts/research/nba_v3_population_coverage.py) at `f08defa956611bc2f33366e8c8db90565a448e87` reads only the exact hash-pinned private package/master and produces aggregates. Call `run(master_path, package_path)` from that saved module; inputs are intentionally not published. It rejects changed source hashes and asserts original population boundaries and declared candidate counts.

Seven negative controls rejected duplicate game/market, unknown key, altered date, altered season, altered holdout marker, unknown market and invalid outcome. An exact repeat from the GitHub-saved source reproduced the complete parsed result. A first comparison of serialized JSON text failed only because Python emitted 0.0 and JavaScript emitted 0; the parsed-object equality repeat passed. No failed original model test has been relabeled.

## Plan status and exact next task

- N28-01 targeted discovery complete for opening scope.
- N28-02 original dated release pins verified; actual original fit and selection execution still unresolved.
- N28-03 synthetic eligibility controls complete; no real game admitted.
- N28-04 package inventory, prospective admission controls and this population consistency check complete as substeps. Original nested execution, pregame timing and untouched paired validation remain open.
- N28-05 reconcile nine scheduled slots at the 6 AM close. Latest scheduled slot remains midnight; this is a separate manual continuation.

Formal 39-task tracker is unchanged: 0 complete, 1 in progress, 7 partial, 31 pending. MOD-01 in progress. MOD-02/03/04/05/07/08 and FEAT-01 partial. MOD-06/09 and other tasks pending. Broad-market profitability, segments, stability and promotion gates require eligible evidence; synthetic and historical checks do not close those gates.

Next scheduled run first inspect the latest connected NBA model-data backup metadata for a genuinely newer source. If target-window candidates exist, pin source bytes, verify independent upstream authentication and pregame features/quotes, derive normalized records and lock private admission decisions before querying target outcomes. If coverage is unchanged, record that blocker once and advance an independent preregistered eligibility or coverage validation test. Original nested execution can only be certified from the original builder/execution record and per-fold predictions or an equivalent authenticated immutable record. Do not refit, reconstruct missing nested predictions, reread reviewed cohorts, promote a challenger or modify runtime/Plan A.
