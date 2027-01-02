# 4 AM robustness protocol for night of December18

Resume N18-04 from56959bb73343650b0b9006714bcf053b9b66b775. No plan change. Prior28game outcome accuracy evidence is already examined, so this is an explicitly post-analysis descriptive sensitivity check. No untouched holdout claim. Freeze original earliest-recorded28game cohort,official final joins and all predictions from ACCURACY_PROTOCOL_0300. No exclusions or parameter tuning.

Hypothesis small paired R3/R4 loss differences are unstable across5slate dates and may provide limited absolute skill against neutral controls. Add fixed0.5home-win probability baseline (Brier0.25,logloss ln2 on every decisive game) and fixed0home-margin baseline for marginMAE/RMSE. These are mathematical controls,not bookmaker comparisons or deployable model proposals. No total-control baseline chosen.

For each of5dates report count and R3minusR4mean margin absolute-error,Brier and logloss differences. Delete each whole date in turn, recompute pooled remaining-game differences and report range plus number favoringR3,R4or tied. Unequal daily counts require game-weighted pooling. No significance test or confidence interval from5sparse dates. No calibration fit,staking or market-return analysis.

Use existing source SHA/hash/coverage checks,compare fullcohort results exactly against3AM aggregate. Add synthetic tests for neutral control and date-weighted deletion. Preserve frozenR3/R4/V3,raw/private/account boundary and PlanA. OOS admission remainspending exacttraining/selection dates and basebridge evidence. Expected deliverables safeaggregate/script/checkpoint onPR60draft. No promotion.
