# N26-03 • 2 AM deletion sensitivity protocol

Night 20261226, December 27 Central. Resume df5bad3b5248950686501b1933071aa61f007796. Research-path check passed; repository contracts passed on attempt 2 after an initial exchange-redaction test failure, documented in PR comment 8114499586. No code changed between attempts. Opening PLAN.md unchanged.

Hypothesis is that R3's lower margin and structural moneyline losses survive each one-game deletion from the fixed nine-game November 6 cohort. R4 is the baseline. Replay the prior pinned comparison first and require byte-equivalent aggregate values before sensitivity.

Compute nine eight-game subsets, each deleting exactly one original official game identity. Preserve all remaining pairs without error or outcome filtering. No new games, model fit, threshold selection, price, account or return analysis. Define signed difference as R3 minus R4. For margin MAE, margin RMSE, Brier and natural-log loss, report full-sample difference, deletion minimum/maximum, R3-lower/R4-lower/tied counts and sign reversals relative to the full sample. Exact floating equality defines ties. Include total MAE/RMSE equality checks. Signed bias is diagnostic and not ranked as lower-is-better.

Use immutable original forecast ZIP, official body, identity manifest and COMPARISON_0100.json. Pin every dependency and source. Do not publish raw rows or newly admitted counts for deletion subsets. These overlapping diagnostics are not confidence intervals or independent validation sets. Report limited influence robustness only, retaining all retrospective and original-provenance caveats.

Deliver function, safe aggregate, tests and checkpoint. Any metric or identity drift stops this audit before ranking. Next tasks remain within the original nightly plan.
