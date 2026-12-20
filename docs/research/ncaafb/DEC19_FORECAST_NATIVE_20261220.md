# Dec19 archived forecast/native quote audit — December20,2026

Midnight checkpoint, continuing the night beginning December19. Parent807a8d53909d616bafe8c6050d7d84940eb0cdaf. N19-3c complete. Opening plan remains [NIGHT_20261219.md](NIGHT_20261219.md); no scope expansion. PR26 is closed/unmerged historical context.

## Objective, hypothesis and baseline
Test whether the newly recovered original Dec19 research output maps to native observed quotes and satisfies recorded pregame forecast chronology. Hypothesis: quote/forecast lineage may be verifiable while the retained earlier feature cutoff remains uncertified. Baselines are the saved original frozen output, exact raw quote IDs/prices and source receipt clocks. This is a provenance/coverage audit, not a new probability scoring or outcomes experiment.

## Exact sources and population
- Forecast run [20261219T130003Z_c48912d6](https://drive.google.com/drive/folders/1189Sv118dy2Obg6BcpT60eaN_-gklWaa): all.csv (Drive1IbZXlUdy0UfEyAeZlaX2HL0oa-dRGTbS), frozen_output.json (1ezD2C2qaWkdsxuoOYXJfyGywcfvr_6-K), event_audit.json (1qtrqksTFanLTNNX8oYZte-MmSBE3jR9W), plus original receipt/cohort recovered previously.
- Native capture [20261219T130007Z_7bc66d](https://drive.google.com/drive/folders/16M_iKfUpdo_u8bg_ujuKLIsqs2-wBD_u): quotes.csv, manifest.json, 0002_NCAAFB_coupon_prematch_nolimit.meta.json and corresponding body. These are archived bytes, with no live sportsbook retrieval.
- all.csv SHA256 e0af286c31794ace55669742bb07c80b5b89caa06ed0bb68281f6d7d4342ec8d; frozen output59612006351646ebc393e662dcf685b5656e49dab5e8baa01d10443db887f30a; audit825171d969287e105234efef40e8de97bb5e021c93cecdda2ca5919bca377196.
- quotes SHA2563bc8932d4396bdd32a5eedeafea76695aaf5c3be7d671141622671e97bda38f4; raw body4e6eb745f71b2c941c84beac95c57aba835be491b58a4ec5fddb640f26e65fc3. Eight source file digests are in [result.json](evidence/20261220_forecast_native/result.json). Payload digests match original forecast receipt; raw body digest matches pinned native metadata.

Include all390 ledger rows across39 offered events/234 native quotes; preserve five pending-opponent listings and all missing probabilities. Include all48 cohort entries for denominator reconciliation. Exclude account/paper/cash attribution fields, settlement data, live replacement lines, synthesized forecasts and model fitting. Repeated model rows and opposite sides are not independent games. Event start coverage is Dec19 17:00UTC through Jan3 00:30UTC, as archived.

## Models, feature cutoff and chronology
Scope R13_2026_BOWL_RESEARCH_V1; feature source R13_REGULAR_SEASON_EXTRAPOLATION_2026. Five source model IDs each have78 rows:
EXISTING-W8PLUS-ML-UNCHANGED; FROZEN-CONTINUOUS-v1-20261023; NCAAFB-KEYAWARE-COHERENT-SLOPE-MLE-SHADOW-v3-20261119; NCAAFB-W8PLUS-SPREAD-PARTIAL-POOLING-V2-20261028; EXISTING-OU-RESEARCH-UNCHANGED. These preserve original identities and authorize no production change. R13 archive identity01d61849512f9422078c7c451f17718b9da5c34fdf58d428da5479ea097fe247 was verified in the prior checkpoint; source probability mathematics were not executed here.

| Recorded clock | UTC |
|---|---|
|Retained feature cutoff|Dec15 22:18:26|
|Feature source observed|Dec19 13:00:03.825338|
|Quote as-of|Dec19 12:59:52|
|Response server Date / CDN Age|Dec19 13:00:07 /15seconds|
|Selected response received|Dec19 13:00:08.667782|
|Forecast score|Dec19 13:00:14.116281|
|Earliest archived event start|Dec19 17:00|

Server Date minus CDN Age reproduces recorded quote-as-of. All390 rows satisfy quote<=received<=score<start; all share selected attempt20261219T130007Z_7bc66d:0002. Quote timestamps are feed observations, not evidence of executable prices. Saved headers/receipts and later file availability do not independently prove historical possession. Feature receipt explicitly says retrospective=true; it contains435 intermediate rows and input hashdf354741739a4d114e28494d97562b7bc97f164cf77d04d319d05c3b4ddfd681.

## Method and new findings
Join native event/market/outcome/price IDs from raw body to all234 normalized quotes. Verify exact selection, line, American price, event description, start and pregame physical-game flags. Normalize raw EVEN to+100 explicitly. Join each forecast quote to that index; validate eight identity/clock fields (3120 checks), line/price, source receipt and chronology. Validate finite win/push/loss vectors summing to1 without filling missing values. Reconcile safe frozen fields against enriched ledger, retaining documented differences.

| Coverage | Verified count |
|---|---:|
|Cohort entries|48|
|Confirmed cohort entries|35|
|Confirmed listed physical games|34|
|Confirmed unlisted|1 — BYU at Georgia,34935995|
|Native offered events / unique quotes|39 /234|
|Forecast rows / distinct forecast quotes|390 /234|
|Scored vectors|69|
|Evaluated without probability|268|
|Unscored|53|
|Shadow vectors / physical games|68 /34|
|Existing OU vectors|1|
|Confirmed event/ESPN start matches|34games (340 model rows)|
|New performance games / prospective admissions|0 /0|

The39 listed events comprise34 confirmed games and5 pending-opponent listings; all48 cohort rows remain. This resolves the prior34 scheduled versus35 confirmed count: BYU–Georgia is confirmed in cohort but not offered in this capture. Earlier Dec18 evidence had420 rows/71 vectors over35 confirmed games; these are different overlapping quote cohorts, so the change is a coverage observation, not predictive deterioration or an independent paired performance result.

Frozen-output reconciliation examined9360 safe fields. **140 fields differ through explicit pending-row enrichment:**50 prices,40 lines,50 status labels across50 pending-opponent model rows. Original frozen status is Missing or invalid price (40) or Missing paired spread quotes (10); enriched status is PENDING_PLAYOFF_OPPONENT. Added lines/prices agree with native quotes. All these rows remain UNSCORED with blank probability fields. All other compared fields agree, including original probability values, tiers and sizing. Thus absent frozen prices are retained as a known transformation, not hidden as exact file parity.

## Uncertainty and decision
Exact source parity supports native quote/forecast provenance and recorded pre-start ordering. Retrospective feature timing, postseason domain extrapolation, training chronology and independent temporal attestation remain unresolved. This audit adds no held-out/out-of-sample evaluation or prospective sample. New Brier, log loss, calibration, accuracy, ROI and actual cash P&L metrics are unavailable. No outcomes joined or probability estimates generated; no changes to frozen Champion/Challenger/Shadow, tiers, eligibility, sizing, operational betsheet authority or modeldata.

## Tests and reproducibility
Six focused test methods pass: full original chain, EVEN price, quote/price/timing corruption, invalid probability/duplicate forecast, native line corruption, and four native-file corruption subcases. Two full result outputs compare byte-identically. During development, strict initial parsing exposed EVEN and frozen-to-ledger pending enrichment; those behaviors are now explicitly validated, with no unresolved audit failure. Full application regression suite was not run for this isolated external-data utility.

From scratch containing newpacket/ and native19/, with these research code files on PYTHONPATH:
```sh
python3 -m unittest test_forecast_audit -v
python3 forecast_audit.py --folder newpacket --native native19 --output fresh_result.json
```
Output uses exclusive creation. Original archived bytes remain unchanged and outside Git. GitHub publication readback and workflow/status results are checked after commit and reported directly to the user.

## Plan status and next task
N19-1, N19-2a/b, N19-3a/b were completed at prior checkpoints; N19-3c is complete here. N19-4 current evidence/testing/sync checkpoint is complete when publication is verified;6AM once-counted reconciliation remains pending. B1 segmentation,B2 spreads,B3 ML,B4 totals,B5 validation,B8 probability/eligibility remain Partial. B6 portfolio/sizing and B7 promotion/release remain Pending.

N19-3d next: inspect checksum-pinned original R13 probability definitions and archived feature-to-forecast mappings for the69 Dec19 vectors. Reproduce supported saved probabilities without fitting, gate expansion, missing-value substitution or scorer entry-point side effects; preserve all321 remaining rows and original authorization. Record any exact missing dependencies. Independent training/cutoff attestation, older canonical provider-ID authority, Challenger2 release identity and R47 native ledger remain separate blockers. No user action is currently needed for this bounded archive research.
