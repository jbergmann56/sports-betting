# Training and holdout postseason composition

December19,2026,02:00 Central checkpoint. Night beginning December18, N18-2e. Parent `d7df9f9352e93691f00e9221365707c3d0156818`. Read evaluator integration, latest PLAN_B, probability contract, reporting instructions and the [same nightly plan](NIGHT_20261218.md) before analysis. No completed finals, feature reconstruction or pooled probability comparison repeated.

## Question and data

Does changed site composition account for the nominal away-win rate decline and limit the original constant baseline comparison? Compare274 original training games with119 holdout games. The baseline is the original training away-win rate130/274=.4744525547445255. No new candidate estimate is created for training games.

Original manifest and Drive IDs are in [the source recovery record](evidence/20261218_postseason_recovery/manifest.json). Training CSV SHA256 d31aaf3a0cfa0be64e1d07a96807348543c4ba0c5e6227407fbaf38ae4bfd1cd; holdout e8575ace5a7895e7ce473e756d065d04dcfdabb6e343180c9730ebd453d06c3a; parameters c24438cbf5e3bc4e5eee7f15e53016cc8a5abf42dd551a53fb2dd0f54766981e. Release NCAAFB_BOWLS_SRS_PFPA_20261218_R1 remains frozen. Training2015–2019/2021–2022, holdout2023–2025. Targets are the original first postseason appearance per school after regular FBS-v-FBS weeks1–15. Canceled/repeat playoff,2020 and invalid exploratory2014 records remain excluded.

Verify all ten original postseason response and receipt hashes, exact saved schedule hashes and393 distinct game IDs. Match source homeAway IDs and neutral flags to each schedule. All393 match, with no unknown site flag. Preserve venue correspondence and nominal orientation as source metadata, without recoding actual home advantage. Historical source observations are December18,2026. Input cutoffs are retrospective constructions preceding their targets, without independent historical quote or forecast capture. No prospective admission.

## Method

Calculate observed away wins by TRAIN/HOLDOUT and source site flag. Apply training site-specific observed rates to the holdout site proportions as an arithmetic standardization reference. This creates no model probabilities or operational prediction records.

Let training weights/rates be wT/rT and holdout weights/rates wH/rH. Total observed rate change is sum(wH*rH)-sum(wT*rT). Mix contribution is sum(wH*rT)-sum(wT*rT). Remaining within-site contribution is sum(wH*rH)-sum(wH*rT). This decomposition depends on its training-rate reference and is descriptive, without a causal interpretation.

Use20000 bootstrap samples within split/year/site cells, retaining cell sizes, NumPy seed20261221. Report percentile95% intervals. This conditions on the observed seasons/site counts and omits repeated-team dependence, selection uncertainty and uncertainty across future seasons. Sparse non-neutral training data make standardization imprecise.

Additional composition diagnostics use archived SRS differences (away minus home with original site adjustment) and rank AUC from existing held-out probabilities only. AUC=.5 is the uninformative rank reference. No training predictions, new threshold, intercept or coefficient fitted.

## Results

| Population/site | Games | Neutral share of population | Away wins | Away-win rate |
|---|---:|---:|---:|---:|
| Training neutral |264 |96.35% |126 |47.73% |
| Training non-neutral |10 |— |4 |40.00% |
| Holdout neutral |108 |90.76% |43 |39.81% |
| Holdout non-neutral |11 |— |3 |27.27% |

Training total130/274=47.45%, holdout46/119=38.66%. The standardization reference is47.01%. Changed site mix therefore contributes−.432pp to the−8.790pp observed decline, approximately4.9% at the point estimates. The within-site term is−8.358pp. This percentage is an exploratory ratio, not a robust causal fraction.

| Component | Point change, pp | Conditional95% interval, pp |
|---|---:|---:|
| Site mix |−.432 |[−1.793,+1.047] |
| Within site |−8.358 |[−18.480,+2.093] |
| Total observed rate |−8.790 |[−18.941,+1.660] |

These broad intervals prevent a claim that the decline is established or that any one component is reliably different from zero. Site mix alone gives little point-estimate explanation for the observed gap.

| Population/site | Positive away SRS difference | Mean away SRS difference |
|---|---:|---:|
| Training neutral |114/264 |−.616 |
| Holdout neutral |44/108 |−1.666 |
| Training non-neutral |4/10 |−2.181 |
| Holdout non-neutral |1/11 |−9.369 |

Non-neutral holdout opponents are stronger nominal home teams by the archived ratings. Consequently, this subgroup changes in both site composition and matchup strength. Do not interpret the prior non-neutral Brier advantage as an isolated venue effect.

| Existing holdout rank diagnostic | Games | Away wins | AUC |
|---|---:|---:|---:|
| All |119 |46 |.5753 |
| Neutral |108 |43 |.5435 |
| Non-neutral |11 |3 |.9167 |

The rank diagnostic was added within this composition audit to distinguish calibration from ordering. These are descriptive point estimates. No AUC confidence interval is calculated here, and the11-game/3-win value is too sparse for promotion. Weak neutral ranking suggests that changing average probability alone may not solve the model's limitations. It does not prove a new model is required.

## Tests, decisions and remaining work

Six focused tests passed, covering pure-mix and no-mix reference decompositions, support/count rejection, changed original, exact original split, and perfect/reversed/tied/one-class AUC references. Complete output replay was byte-identical. [Result](evidence/20261219_postseason_mix/result.json), [script](evidence/20261219_postseason_mix/training_composition.py), [tests](evidence/20261219_postseason_mix/test_training_composition.py). The script imports the immutable [site classifier](evidence/20261219_postseason_sites/site_composition.py) from the prior checkpoint. For reproduction put that file alongside the new utility, recover the manifest-listed original files under recovered/, then run python3 training_composition.py recovered and python3 -m unittest -v test_training_composition. NumPy required.

This completes N18-2e. The same frozen estimates and eligibility remain separate under the probability contract. No candidate fits, missing probability fills, operational policy changes, modeldata imports, wagers or cash attribution. Price-based EV/ROI, calibrated Kelly and actual cash P&L remain unavailable. Prior119-game losses and regular-season130 verified finals/111 paired games are unchanged prior evidence, not additional observations.

N18-1 through N18-2e are complete in their documented bounded scope. N18-3 remains open. Connected Drive searches for new NCAAFB/pregame filenames modified after07:00UTC and saved-title NCAAFB_20261219 returned no new packet. This is a bounded search. Independent timing, four provider crosswalks, distinct Challenger2 and original R47 ledger/receipt remain unresolved.

Full Plan B remains B1 segmentation Partial, B2 spread Partial, B3 moneyline Partial, B4 totals Partial, B5 validation Partial, B6 portfolio/sizing Pending, B7 promotion Pending, B8 probability coverage/eligibility Partial. No production decision is supported by the site-composition point estimates.

Next N18-2f. Quantify uncertainty and season sensitivity of the fixed win model's neutral-site rank discrimination, using original holdout probabilities and no tuning. Compare with the fixed archived SRS ordering as an outcome-only benchmark. Continue N18-3 screening. Retain the same December18 night plan.
