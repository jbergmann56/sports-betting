# N28-04 — Immutable admission join and paired evaluation protocol

Manual continuation December29,2026 after midnight Central, night20261228. Read the live Page, unchanged prospective protocol and latest source-coverage checkpoint before work. The branch advanced concurrently to798e5cb01ed8013a3653ed5a88bff987c770dec7 with a descriptive MOD-01 decision. It preserves in-progress status and no promotion; retain that record without rerunning its cohorts. No Agent Instructions were present on the Page.

Objective: test a research-only evaluator on synthetic records before real Dec29–Jan25 outcomes. Preserve R4 baseline, R3 challenger and V3 separate. No source/feature scoring, refit, promotion, operational adapter or database writes.

Selection interface:
- Use the saved assembler's immutable private decisions. Normalized forecasts and segment metadata belong in the original candidate before selection lock, so the source-record digest covers them.
- Require one timezone-aware receipt per decision with its original decision hash and independent clock-evidence digest. Preserve earlier per-game receipts when appending decisions. The evaluator checks internal consistency; upstream authenticity and outcome blindness require external evidence, not flags or hashes alone.
- Exact physical/date/away/home official-final identity, unique score outcome, source digest and analysis-access clock. Each admission lock precedes its own outcome-access clock, both no later than report time. Reject outcomes for rejected/unadmitted identities, changed source selection, duplicate lock identities and a changed window.
- Repeated consistent final scores count once. Pending, conflicting or invalid finals remain ungraded. Missing selected source stays missing; no later substitution.
- Finite margin/total forecasts, finite p_home in[0,1], no clipping. Zero probability for an observed outcome makes finite log loss unavailable, while other metrics remain counted. Missing fixed stage/fatigue labels are explicit unavailable diagnostic groups without changing primary selection.
- Do not query target finals in this iteration. Use synthetic records only.

Metrics and fixed decision timing:
Primary paired R3 minus R4 margin MAE. Secondary home-win Brier, natural-log loss,total MAE/RMSE, ten-point calibration bands and mean predicted/observed home wins. Fixed-band ECE is an explicit auxiliary descriptor. Both-model metrics and deltas use the same graded games.
At fixed close only, after Jan25 Central and all admitted finals reconciled, use Monday calendar-week and game-date cluster bootstrap intervals,3000 draws,seed2911. Sample clusters with replacement, concatenate their games, recompute endpoints with variable cluster sizes and pairing, and use linear2.5th/97.5th empirical percentiles. Fewer than2 clusters gives no interval. Disclose limited few-week resolution. Incremental/incomplete samples get no primary conclusion. The lower/overlap/upper-zero criterion is conditional research interpretation, never promotion or untouched certification.

Validation:
Synthetic analytically known metrics, calibration boundaries and zero/one probabilities; changed locks/sources; extra outcomes; duplicate,pending,conflicting,wrong-physical and invalid finals; clock ordering; incremental per-game receipts; missing forecasts; empty data; fixed-window gating; deterministic constant-delta intervals. Keep all real-validation credit zero. Publish safe test aggregates, code and limitations to PR60, repeat from saved source, pass CI, then update authoritative handoff, existing job and same Page while preserving39tasks and previous night.
