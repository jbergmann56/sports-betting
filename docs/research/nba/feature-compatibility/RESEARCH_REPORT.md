# NBA research continuation — November 28, 2026

The historical feature compatibility blocker is resolved for the two frozen research candidates on their 8,909-game training reference. This establishes feature replay compatibility, not predictive validation or live certification. Production R4, R3, native tiers and sizing remain unchanged.

## Finding

The prior checkpoint's parity table combined two effects: a different history and different engine semantics. Replaying the canonical R4 engine against exactly the corrected outcomes in the candidate training reference eliminates the previously reported Elo, prior-margin, rolling-margin and league-average numerical mismatches. It does not eliminate the intentionally different R4 feature definitions.

On that same chronology, canonical R4 still differs on 7,597 EWMA values, 95 cumulative-margin values, 2,110 back-to-back differences, 2,797 three-in-four differences and 3,082 four-in-six differences. Rest differs on 89 home-team and 91 away-team values, with 10 net rest-difference mismatches. First-observation scoring-form missing values also require the training convention. These are compatibility differences, not a finding that the frozen R4 production specification is defective.

## Research adapter

The separate adapter uses away-minus-home fatigue differences, initializes opening cumulative margin and EWMA from prior-season margin, resets last-game rest state at a season transition, preserves training first-observation missing scoring-form values, and advances results only after every game on a date has been featured. The adapter retains the original fallback for away ten-game points scored.

All 28 historical feature columns match the saved corrected prior-day reference on all 8,909 games within absolute tolerance 1e-10, including missing-value locations. The league average is already prior-day safe in that reference. The archived reference_engine.py by itself is an older sequential/original-score generator; its run_audit.py applies the corrected-score overlay, date batching and first-observation missing-value treatment. Using that generator alone would test the wrong dataset.

The frozen reduced-spread and ten-game-form totals candidate point predictions reproduce their original input-based calculations within numerical tolerance. This is full-history fitted-model sensitivity, not a new out-of-sample result. No retraining or new probability calibration occurred.

## Validation and limits

- Fresh run of the portable replay passes: 132 archived records and 110 unconditional estimates reproduce the saved comparison.
- Fresh feature audit verifies 8,909 distinct game keys, all 28 features and missing-value masks. Date-batched engine checks reject repeated teams or invalid chronology within its update interface.
- No fresh market capture, new forecast cohort, settlement, actual wagering P&L or model promotion was created.
- Historical reference outcomes are reconstructed/corrected research data. Exact feature parity does not authenticate contemporaneous bookmaker prices or provider receipts.
- Dunks & Threes EV is unavailable for this historical compatibility audit: no contemporaneous same-contract provider probabilities were recovered.
- Adjusted Kelly for these new calibrations remains uncertified. Existing original-tier shadow sizing must retain its own probability basis.

## Next research step

Use this adapter for a separate immutable research feature path on the current canonical chronology. Verify current feature identities, season boundaries and complete as-of history, then replay both candidates against the archived board without changing native score records. Evaluate calibration and segment performance on chronological paired cohorts at identical authentic prices. Earlier examined periods remain development evidence. Freeze parameters and collect future timestamped cohorts before claiming prospective validation or changing model authority.

The adapter resolves the historical feature-definition question. Live-input provenance, probability calibration, exposure-aware sizing and prospective validation remain separate open questions.

## Reproduction

Run `python3 research_feature_audit.py` from the extracted package root with numpy and pandas installed. It writes CSV evidence and audit.json under outputs/nba_research_20261128. The package includes the exact training reference, canonical engine and frozen candidate parameters used by this audit. Source hashes are recorded in audit.json. Production files are read only.
