# S04 — isolated historical moneyline arithmetic

S03 GitHub Actions run 47451552629 completed successfully, including offline regression (reject skips) and required Week 10 replay.

Recovered original Week 12 scorer SHA-256 `073cb93e2dc39b35a3fc9ad452cf5e26222943a409ce0e9510ab8ca4c5eb1e64`. Local replay of new `r13_ml_recovery.py` against seven populated ML records in the S02 archive, joined by EventID to original paired quotes and historical published SRS values. Both roles compared: 14 role comparisons; maximum absolute errors probability 5.551115123125783e-17, EV 2.220446049250313e-16, Full Kelly 8.326672684688674e-17. Six synthetic regression tests passed locally (module import adjusted for local scratch directory). No source record uploaded. Historical input timestamp authentication not established.

The candidate is deliberately historical arithmetic only. It returns no numerical output for nonhistorical or unknown stage, outside original price/total filters or missing SRS. Source provenance must be established independently; stage is supplied by caller, not authenticated by the module. The SRS>=10 descriptive branch preserves original zero allocation labeled Full Kelly. R13 RELEASE_AUTHORITY.json still withholds moneyline probabilities. No integration into daily runtime, no new live forecasts, no model promotion, no change in current scoring coverage. GitHub execution of new tests pending confirmation.

Next: map original spread and PFPA calculation domains independently from eligibility; identify what can be recovered versus requiring separate research/authority. Betsheet release remains paused.
