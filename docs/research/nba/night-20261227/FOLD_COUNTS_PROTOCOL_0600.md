# Fold season/count reconciliation and close — December 28, 2026, 6 AM Central

Night 20261227. Resume 15373980d3faf57c47b9957fc956e8f4279598d4, both CI checks passed. Original plan unchanged.

Hypothesis: five CONFIG fold_metrics season/n declarations agree with verified original source-season populations and sum to declared 6,276. Baseline: schemas known, scalar values unread; fitting execution unresolved.

Pin CONFIG df214c5ce427f4d39a86afd2fa301f3498e5eef77617a55e9b9e7b37f8d04771 and safe SEASON_FLAGS_0300.json aggregate 10fa06651b54d70d28413e4ee6a7d71c0363f8238a0f73a823324c868fd2014c. CONFIG read only season and n from exactly five fold_metrics records. No performance/other scalar values analyzed. Require exact string unique season labels matching YYYY/YYYY, positive integral n <=20,000; fail malformed values without coercive repair. Compare exact season strings/counts against verified source aggregate; no assumed fold membership or date cutoff reconstruction. Publish declaration/count/difference/date-coverage table only.

Decision: count/season agreement supports source-declaration consistency. It does not verify train/test boundary execution, fitting code, no selection leakage, parameter provenance or certified untouched OOS. No fitting, scoring or model metric reproduction.

Validate deterministic result, mismatched counts, missing/duplicate seasons, malformed counts and exclusion of performance values. Recheck prior eight checkpoint heads and CI histories, scope-only diff, original plan reconciliation and unique deltas. Publish aggregate/function/close and refresh side-pane plan. Preserve frozen R3/R4/V3, Plan A and private/account data.
