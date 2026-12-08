# NCAAFB postseason recovery

Historical source: NCAAFB_2025_WEEK8PLUS_RECONSTRUCTED_SRS_SLOPE_VALIDATION.xlsx, October 22, 2026, methodology rows 5 and 10–11.

- Model week 90: conference championships; 91: CFP; 92: other bowls. All model weeks >=90 are postseason. Keep provider week separately (2026 championship slate provider week 14).
- Recompute postseason ratings using completed games on earlier dates only.
- Historical championship HFA convention: C-USA, Sun Belt, American, Mountain West campus-hosted 2.5; MAC, Big 12, SEC, Big Ten, ACC neutral 0. Pac-12 not specified in recovered source; verify venue before applying HFA.
- User approved regular-season Champion as postseason Challenger. This does not alter regular-season authority or imply postseason calibration.
- The exact `NCAAFB_R13_MODEL_ONLY_GITHUB_IMPORT.zip` is now recovered locally and hash-verified (`01d61849512f9422078c7c451f17718b9da5c34fdf58d428da5479ea097fe247`). It restores the frozen regular-season Champion/Challenger research scorer and sanitized Week 11 replay only; its authority file explicitly marks it `OFFLINE_RESEARCH_ONLY` and `production_authorized: false`.
- The original postseason executable, postseason calibration coefficients, postseason tier registry and exact historical cash attribution remain unrecovered. The R13 model-only import does not contain them. No substitute parameters or promotion. Existing regular-season research outputs must not be represented as postseason Champion predictions.

This document records recovered policy only, not implemented routing or validated scoring. No change to frozen R13.

