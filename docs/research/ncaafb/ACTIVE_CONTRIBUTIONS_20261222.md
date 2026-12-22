# Stored SRS and trend contributions — December22,04:00 Central

Same night beginning December21. Parent6dd14e32227d84938c52322f2a17e0d7fe530a4a. Required evaluator, latest PLAN_B, probability contract and reporting instructions read first. Resume the existing final pending item N21-3a. PR26 remains closed/unmerged historical context. This checkpoint adds no model or operational authority.

## Objective and hypothesis

Determine how SRS and trend terms combine in the original31 active forward margin and win-logit equations. The hypothesis is that explicit algebra will distinguish each feature's stored equation contribution and reconcile the differences among variants. Baseline is each exact original stored variant. These are equation components with no causal interpretation.

Include all31 forward rows andall3 variants,retaining four scope exclusions and31 BELOW_Z labels. The119 historical and8 December performance analyses remain closed. No outcomes enter this audit. No model fit,new probability,counterfactual forecast orquote refresh occurs.

## Exact sources and clocks

Original active packet folder1TmTQJQ4a5koIRIGVw0L1Fma6u3uxWHjr. Receipt SHA9965e0480e0686632fc46a49f397ba96372d6c58c06bea2f7dc610139bf4ab17 binds forward.csv,excluded.csv andparameters.json. Forward SHA2a216c8bf30b1c92e436cbcb9a0c4ad5d95c92064223dc68ace20db9739973d1;parameter SHAffd560d67c42378ec1385fa12b986bf9d4cac4a43991d72458812ee35f6f2577. The prior274-row training reconstruction summary provides unchanged range flags,pinned to5b7fa12c3a067c1de7bcce9d8154b8d974994a63c3fe39b4e9116b7985a8be64. Exact references are in[source_manifest.json](evidence/20261222_active_contributions/source_manifest.json).

Release NCAAFB_POSTSEASON_W8_ACTIVE_V1_20261220 remains production NO. Variants r1,strength,active are separate stored parameterizations. Feature cutoffDecember15 22:18:26UTC;original active quoteDecember20 13:45:26UTC;received13:50:38.607544UTC;forecast freeze/seal17:56:59.454892/17:56:59.870634UTC. Forward starts spanDecember21–January3. This run provides no independent historical possession evidence orlater outcome observation.

## Method

For each margin/logit equation,compute SRS contribution beta_srs*SRS andtrend contribution beta_trend*signal. Signal is calendar slope forR1,zero forstrength,andplayed-week slope foractive. The sum must reproduce stored margin orlogit(stored win scalar). Original probabilities remain unchanged. Zero sign tolerance is1e-12. A reversal means the total andSRS-only term have opposite signs. Cancellation tozero is not a reversal. Dominance means the trend's absolute magnitude exceeds the SRS term by more than the tolerance.

Active-minus-R1 differences decompose exactly into the changed SRS coefficient term,active trend term,andnegative original R1 trend term. Summed signed terms reconcile per row. Mean absolute component values generally do not sum to the mean absolute total because of cancellation.

## New quantitative findings

All186 equation cells reconcile. Maximum margin residual0;maximum logit residual3.885780586188048e-16. This checks stored algebra,without computing new probabilities.

| Variant/equation | Mean absolute SRS term | Mean absolute trend term | Trend opposes SRS,n31 | Direction reversals,n31 |
|---|---:|---:|---:|---:|
|R1 margin,points|3.582145|0.410489|15|1|
|Strength margin,points|3.559141|0|0|0|
|Active margin,points|3.571650|0.109250|20|0|
|R1 win logit|0.374722|0.008160|16|0|
|Strength win logit|0.375062|0|0|0|
|Active win logit|0.384923|0.072627|20|4|

The active logit trend dominates the SRS term in4 games andopposes it in20. Maximum absolute active trend logit is0.230027. Active margin trend never dominates its SRS term andcauses0 direction reversals. The original R1 margin has2 trend-dominant cases butonly1 reversal. Dominance andopposition are distinct.

| Active logit reversal | SRS term | Trend term | Total logit | Stored margin,points |
|---|---:|---:|---:|---:|
|Appalachian State–Middle Tennessee|0.058118|−0.092031|−0.033913|0.400829|
|Wyoming–Tulane|0.018760|−0.059044|−0.040284|0.085258|
|Marshall–Central Michigan|−0.121533|0.146474|0.024941|−0.907350|
|Memphis–Louisiana Tech|0.022266|−0.036827|−0.014561|0.151205|

All4 total logits lie nearzero. These separate mean-margin andbinary-win equations can point in different directions nearbalanced games. This alone doesnot establish a logical probability contradiction orjoint-distribution validity. Their future calibration must be assessed with appropriate outcome evidence.

| Mean absolute active-minus-R1 component | Margin points | Win-logit units |
|---|---:|---:|
|SRS coefficient change|0.010495|0.010202|
|Active trend term|0.109250|0.072627|
|Removed R1 trend term|0.410489|0.008160|
|Actual total difference|0.464892|0.067046|

The two previously identified range exceptions remain unchanged: James Madison–Pittsburgh401874418(calendar slope) andEast Carolina–South Carolina401874424(SRS). Neither is among the4 active logit reversals. Univariate range membership doesnot establish joint support orcalibration.

## Validation, uncertainty and decision

Six focused tests pass,covering full original reconciliation,independent logit/sign/cancellation oracles,altered parameters,duplicate/overlapping IDs,payload corruption andmissing probability rejection. Deterministic JSON replay is byte-identical. All originals remain untouched. The evidence includes per-game contributions in[result.json](evidence/20261222_active_contributions/result.json).

External originals underforward_originals andthepinned prior summary atcontribution_training_summary.json are required:
```sh
python -m unittest test_active_contributions -v
python active_contributions.py --output replay_fresh.json
cmp result.json replay_fresh.json
```
No broad application/frozen-suite orCI-pass claim. GitHub readback andcheck availability are reported separately.

Decision supported: margin andwin equations assign substantially different stored trend contributions,including4 near-balanced active logit reversals. This warrants maintaining their separate calibration questions. No equation is preferred orchanged bythis diagnostic. The analysis is retrospective stored-equation attribution withsynthetic fault tests. Predictive significance,causal importance,held-out/prospective benefit,new Brier/log-loss,calibration intervals,returns andactual cashP&L remain unavailable. Zero new probability estimates,outcome games,prospective admissions orpredictive fits.

Champion,Challenger,Shadow,tiers,eligibility,sizing andoperational authority remain frozen. BELOW_Z labels remain separate fromthe93 archived win estimates. Manual lines only. No modeldata import.

## Full plan and next action

N21-2a–2g source,feature andtraining reconstruction audits remain complete within their stated limits. N21-3a stored-equation contribution audit is complete. N21-1 manual normalizer anddistinct originalP6runtime/fulltuple recovery remainopen. Later authenticated target observations andindependent historical timing remainopen. N21-4 checkpoint synchronization and6AM reconciliation continue.

BroadB1 segmentation,B2 spread,B3 ML,B4 totals,B5 validation andB8 probability/eligibility remainPartial. B6 portfolio/sizing andB7 promotion remainPending. Original active fit-time identity andprovider crosswalk remainunverified.

NEXT N21-3b inspect newly saved original observation/review packets andtheir exact source-observation pins. Start with thepreviously inventoried postseason_w8_review_20261220T211008571468Z review.json/games.csv,andretain pending states if observations predate theactive seal ordo not supply finals. Verify source clocks/IDs before any new outcome scoring. Then prepare6AM once-counted reconciliation. No new user decision is required.
