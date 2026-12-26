# Model authority registry and migration controls

## NCAABB execution profiles • December 26, 2026

The [shared runner](../gambling/models/ncaabb/v4_engine.py) executes V4 with one unchanged model binary (SHA-256 0f5f198fdc448755fd4dd0be48e32434097d14635aa9b868f093d1c402e4fd90). The entry script has the same LF-normalized digest in both profiles. Capture verifies the strict helper files. Manual research retains its separate [release bundle](../gambling/betsheets/ncaabb_operational/phase4_pins.json) and timing rules. Never exchange the helpers. Preserve the registry at quote time, the original action and the source status. The common views cannot confer qualification. V5 stays shadow and T-Rank stays external. No new predictive rule, release role, migration or staking approval is introduced.

## NFL weekly reporting candidate · December 18, 2026

Pipeline v4 distinguishes the recorded release authorization from qualification of an individual moneyline. The binary REV2 and W8 releases provide no tie probability. For new outputs the NFL adapter reports decisive-outcome values and withholds production qualification when the tie probability is unknown. Frozen historical actions and recorded authorizations stay intact. No model, coefficient, release role, calibration, migration or deployment changed. NFL-B05 still requires verified tie evidence. See the [Phase 3 review](research/implementations/2026-12-18-nfl-phase3-reporting.md).

## Current repository evidence

The existing SQLite migration files `0004_model_registry.sql` and `0005_seed_model_registry.sql` register **18 historical releases**, map **29 legacy aliases**, and attribute the **10,173 archived score rows**. The `model_predictions` view deduplicates 858 shared NCAAFB component observations without altering the original `model_scores` rows. These are results documented in the current branch; a fresh automated audit is required when promoting to `main`.

**Do not assume all archived releases can score current games.** `PARTIAL` and `ARTIFACTS_MISSING` releases are historical evidence only until new validated adapters reproduce frozen outputs. NHL Day-0 research and archived challenger scores are not automatically production-authorized.

## Immutable identities

`event_id` → `quote_id` → `score_observation_id` → `release_id` → optional `recommendation_id` → `wager_id` → `transaction_id` → `settlement_id`.

Attribution records must retain both `original_prebet_release_id/tier/authorization` and any separately versioned `retrospective_release_id/tier`; never overwrite either when scoring versions change.

For each new model release document: sport, market, source artifact SHA256, data cutoff, feature values/time, fit/train/holdout boundary, probability calibration, tier policy, pricing source and time, EV and Kelly methodology, original authorization, frozen parity, and out-of-sample assessment.

## Source and audit commands

```bash
python -m gambling models list
python -m gambling models attribution
python -m gambling models verify
python -m gambling audit
python -m unittest discover -s tests -v
```

Track missing artifacts, exceptions, and any observed discrepancy under the corresponding sport document. A command in this document is a required verification step, not evidence that it has already passed.

## Adapter status (append-only log)

| Date | Release(s) | Adapter | Evidence | Authority change |
|---|---|---|---|---|
| 2026-11-25 | `NFL_REV2_CAL_20261024`, `NFL_W8_FULL_SLOPE_20261026` | `gambling/models/nfl/rev2_legacy.py` (frozen replay) | Golden `NFL_20261110_072712CST`; 72/72 archived score rows match | **None** — roles, tiers, probabilities and wagering flags unchanged |
| 2026-11-25 | `NHL_ML_DAY0_V1_20261025`, `NHL_PL_DAY0_V1_20261025`, `NHL_OU_DAY0_V1_20261025`, `NHL_ML_V3`, `NHL_PL_V1`, `NHL_V15_CONDITIONAL_COUNT` | `gambling/models/nhl/day0_legacy.py` (frozen replay) | Golden `NHL_DAY0_20261112`; 132/132 archived rows; EV/Full Kelly recomputed by shared pricing equal archived values | **None**: Day-0 remains scoreboard champion with `wagering_authorized=false`; challengers unchanged; PL V1/V15 stay UNSCORED |

### NHL Grand Salami V14 historical replay (2026-11-28)

The original October 12 V14 source package and daily-residual method are recovered for audit. Exact archived checkpoint parity is not settlement certification: the historical method has nonzero residual equality on half-goal lines. It remains historical reference only, not a new release or promoted scorer. See [recovery evidence](sports/nhl-grand-salami-recovery.md). Any integer-goal distribution challenger is a separate research track; existing V11 authority is unchanged.

Two integer-goal GS totals research challengers (symmetric split and parity-matched residuals) eliminate impossible half-goal pushes; neither is promoted. Season-forward 728-slate proxy-line comparison shows near-identical aggregate performance to market-sum Poisson baseline, not V15. No actual price ROI or staking/Kelly authorization. See [research evidence](sports/nhl-grand-salami-recovery.md).

Original V13 paired-moneyline source archive recovered with exact November 4 source checksum; 2621 game IDs and reconstructed bin PMFs match original inputs within floating rounding. Original spread-contract checkpoint still unavailable. Matched V15 *clone* historical research (536 slates; 49 all-observed constituent inputs) does not establish improvement over market-sum Poisson or certify original V15. No new production release, authority switch or staking. See [GS recovery](sports/nhl-grand-salami-recovery.md).
| 2026-11-25 | `NCAAFB_SPREAD_PP_V2_20261028`, `NCAAFB_SPREAD_CONTINUOUS_V1_20261023`, `NCAAFB_ML_W8PLUS_RULE`, `NCAAFB_OU_RESEARCH` | `gambling/models/ncaafb/w8plus_legacy.py` (frozen replay) | Golden `NCAAFB_20261102`; 186/186 archived rows; rerun identical within 1e-9 | **None**: PP-V2 and ML rule stay wager-authorized as registered; continuous V1 stays challenger (not authorized); OU stays research with zero allocation |
| 2026-11-25 | `NBA_R4_V27_20261030` (champion), `NBA_R3_20261029` (challenger) | `gambling/models/nba/r4_legacy.py` (frozen replay) | Golden `NBA_R4_20261112`; 12/12 archived rows; rerun identical within 1e-9 | **None**: R4 stays wager-authorized champion; portfolio Adjusted Kelly stays shadow/not certified; R3 shown BLOCKED (artifacts missing) |
| 2026-11-25 | `NCAABB_V4_PROD_THROUGH2025` | `gambling/models/ncaabb/v4_legacy.py` (frozen replay + master append) | Golden `NCAABB_V4_20261101`; 35/35 archived rows; full rerun identical | **None**: V4 stays wager-authorized champion; action classes follow the recorded `stake_eligible` (7 tier-Lean rows eligible), flagged for review; V5 shadow and V4 validation release not on the sheet (no scorer for this board) |
| 2026-12-15 | `NCAABB_V4_PROD_THROUGH2025` | Registry migration `0016_ncaabb_v4_champion_confirmed.sql` | `tests/test_ncaabb_v4_confirmation.py` | Champion role **confirmed by the user** (evidence `INFERRED` to `USER_CONFIRMED`, new row effective 2026-12-16 00:39 UTC; the original row and its inferred 2026-10-06 date are kept). No role, tier, eligibility, sizing or Kelly change |
| 2026-12-25 | `NCAAFB_POSTSEASON_W8_ACTIVE_V1_20261220`, `NCAAFB_SPREAD_PP_V2_20261028`, `NCAAFB_ML_W8PLUS_RULE` | Registry migration `0017_ncaafb_postseason_champion_override.sql`; decision `docs/research/decisions/2026-12-25-ncaafb-postseason-champion-override.md` | `tests/test_ncaafb_postseason_override.py` | **User override** for the 2026 postseason, effective 2026-12-26 05:19 UTC: the postseason W8 model becomes the moneyline CHAMPION (wagering authorized, no tiers, Adjusted Kelly unavailable) and the regular-season spread model and ML rule become CHALLENGERS. Recorded against the 2026-12-20 evaluation, which kept the model in research. Earlier rows and sealed receipts unchanged |
| 2026-12-23 | `NCAABB_V4_PROD_THROUGH2025` | `gambling/models/ncaabb/v4_live.py`, `gambling/pipeline/ncaabb.py` (live daily pipeline /2) | `tests/test_ncaabb_live_pipeline.py`; Dec 23 board re-scored 5/5 | **None**: the same frozen binary and `adapt` mapping on current-season inputs; `UNVALIDATED_GENERALIZED_WRAPPER` (no golden fixture for a live date); statuses are production only with registry authority. No role, tier, eligibility, sizing or Kelly change |
| 2026-11-28 | `NFL_REV2_CAL_20261024`, `NFL_W8_FULL_SLOPE_20261026` | `gambling/models/nfl/live.py` + `gambling/pipeline/nfl.py` (week driver: frozen `score.py`, only Week-10 literals parameterized; `UNVALIDATED_GENERALIZED_WRAPPER`) | Week-10 driver text byte-identical to the frozen file; Nov 10 board reproduced by the converter; 36/36 archived rows reproduced by daily runs (1e-12) | **None** — releases, tiers, calibration and wagering flags unchanged; new weeks are not yet validated (M3/M4) |
| 2026-11-28 | `NBA_R3_20261029` (challenger), `NBA_MODEL_AUTHORITY_V3_FULL_MARKET` (probability layer) | `gambling/models/nba/fullmarket.py` + `gambling/pipeline/nba_fullmarket.py` (frozen R3 scorer recovered from ChatGPT V4.14; V3 layer hash-checked) | Nov 28 handoff regression: R4 3/3 and R3 1/1 original-tier contracts, Full Kelly exact, push-aware EV equals ChatGPT within rounding; 128/128 V3 tiers equal native scorer tiers | **None** — R4 stays champion; R3 challenger, never authorized; V3 broad probabilities shadow for authorization; Adjusted Kelly shadow only |
| 2026-11-28 | `NBA_R3_20261029` (challenger) | `gambling/models/nba/r3_legacy.py` + opt-in `daily NBA --r3-release-dir` (ChatGPT `feature/nba-r3-recovery` consolidated onto the V4.14 reconciliation) | Pinned manifest `0b7a7519…` = in-repo `legacy_models/nba_r3`; adapter path reproduces the Nov 28 R3 fixture within 1e-9; real R3 on the archived Nov 12 board leaves every R4 champion row unchanged | **None** — opt-in only; R3 stays CHALLENGER, not wager-authorized; registry `ARTIFACTS_MISSING` status not migrated |
| 2026-11-28 | `NBA_R3_20261029` (artifact status), `NBA_V3_FULL_MARKET_20261122` (new registration) | Migration `0010_nba_r3_recovery.sql` (append-only); daily NBA pipeline scores R3 by default when its pinned release verifies; V3 push table makes integer-line EV unconditional | Golden fixture `tests/fixtures/nba_consolidated_20261128` (verified Nov 28 capture): real frozen R4/R3 reproduce within 1e-9; injected run byte-identical; workbook path byte-identical to daily `fullmarket.csv`; push-aware EV = ChatGPT handoff (Milwaukee +12 4.06%) | **None** — no `model_release_status` row added or changed for R4 or R3 (test-checked); R3 scoring availability only, never PRODUCTION_QUALIFIED; V3 registered SHADOW (scoring 0, wagering 0); R4 V27 segment P&L not assigned to R3 |
| 2026-12-22 | `NCAAFB_ML_W8PLUS_RULE` (shared) | `gambling/betsheets/ncaafb/ml_rule.py`, `internal_srs.py` (gate `INTERNAL_SRS_GATE_20261222`) | User decision 2026-12-22, [decision record](research/decisions/2026-12-22-ncaafb-internal-srs-moneyline-gate.md); engine SRS reproduces the frozen slope features to <1e-9; 16 of 17 archived rows keep their tier | **Gate input changed by the user:** favorite SRS is the engine's point-in-time rating, cutoff 10 unchanged and not recalibrated. Research only (`production: NO`); not in the 7 AM combined sheet. Spread, OU and R13 unchanged |

### NHL V11 candidate source pin (2026-11-28)

See [V11 source identity and integration status](model-data/nhl-v11-authority.md). The archive is pinned evidence, not a newly promoted release. Registering source bytes does not add or alter model release/status records.

The V11 runtime source pins identify 33 exact assets for private modeldata registration. The derived runtime reconstructs only needed source archive members; it is not a new model release, and import does not change the registry or authorization.

### NFL R2 recovery candidate pin (2026-12-08)

The NFL R2 recovery archive and its Week 11/12 outputs are registered as checksum-pinned research evidence in the shared store (see [model-data/README.md](model-data/README.md)). No release is promoted, no tier or authorization changes, and `NFL_REV2_CAL_20261024` remains the frozen champion; R2 rows stay outside authorized `model_scores`.

- 2026-12-09: `fullmarket.feature_snapshot` (NBA R4/R3) exports the frozen cores' own per-game inputs for the run record. It is read-only and changes no release, role, coefficient or authorization.

2026-12-09 attribution: the NBA look-back (`retro_nba`) also groups settled tickets by broad V3 EV bucket for research rows. This is reporting only; no release, tier rule or registry role changed.

2026-12-09 look-back calibration columns (observed vs predicted) added to `retro_nba` segments. Reporting only; no release, tier rule or registry role changed.

2026-12-18 NCAAFB. [R1 research](research/decisions/2026-12-18-ncaafb-bowls.md)
evaluates separate outcome-only candidates. No release promotion, registry
mutation, published-forecast certification or postseason betting authorization
is granted. R13, all prior forecasts, stakes and recorded authorizations remain
unchanged. The 2026 playoff extension uses the same retrospective research
scope. Reviewed account links affect reporting only.

2026-12-19 NCAAFB morning comparison. The frozen R13 release and all original
eligibility decisions remain unchanged. `NCAAFB_JOINT_ANALOG_P6_20261219_V1`
and `NCAAFB_P7_JOINT_TILT_20261219_V1` are research only. Their full Kelly
is diagnostic and scored rows have zero adjusted allocation. No promotion,
refit, change to original authorization or replacement of the December 19
forward commitment is part of this integration.

2026-12-21 NCAAFB postseason pricing. The combined view may compare
`NCAAFB_POSTSEASON_W8_ACTIVE_V1_20261220` against eligible Bovada pregame
moneylines for research only. Receipt SHA-256
`9965e0480e0686632fc46a49f397ba96372d6c58c06bea2f7dc610139bf4ab17`.
Use sealed win probabilities without refitting or shrinkage. Full Kelly
is diagnostic, adjusted Kelly zero. No spread, total, cash attribution,
allocation or model promotion. The original releases and both forward
validation cohorts remain unchanged.

2026-12-25 NCAAFB postseason champion (user override). From 2026-12-26 05:19 UTC
`NCAAFB_POSTSEASON_W8_ACTIVE_V1_20261220` is the 2026 postseason moneyline
champion and the regular-season releases are challengers (migration 0017). This
supersedes the 2026-12-21 "research only, no promotion" scope for rows scored
after that time; earlier rows, the sealed receipt and both forward cohorts stay
unchanged. No tiers and no validated sizing: Adjusted Kelly is unavailable.

### NCAABB calendar and comparisons • December 26

Calendar agreement on a December 20 week 8 boundary does not certify the full feature transition. V4 retains its original registry gates. V5 parameter verification only permits display of reviewed shadow results. T-Rank is a moneyline benchmark. Neither changes the V4 row, settlement attribution or authorization.
