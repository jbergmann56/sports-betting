# NBA feature compatibility: research evidence only

Decision: retain as research. Record the completed historical replay under Plan B FEAT-01; broader original-V27/live certification remains partially established. No model, probability, tier, authorization or sizing changes.

## Exact source

- Package: NBA_FEATURE_COMPATIBILITY_RESEARCH_20261128.zip
- Library ID: libfile_7304e7ab413481919ee3dcf7bd906c85
- Bytes: 2,070,095
- SHA-256: 5b0d3c438ff0c4dcd88f517f339e986572d569bf3b9d7eecfafaa70f5d88a9a2
- [Original package](https://chatgpt.com/library?file_id=libfile_7304e7ab413481919ee3dcf7bd906c85&account_id=personal) uses the owner's existing access. A public clone does not grant access.
- [Member hashes and paths](../nba/feature-compatibility/source-package-manifest.json).

## Evidence and limits

The adapter matches all 28 feature columns on 8,909 distinct games, including missing masks, within 1e-10. Reduced-spread and ten-game totals frozen forecasts reproduce within floating-point tolerance. Using identical corrected outcomes removes the earlier chronology mismatch. Training-compatible fatigue signs, season-opening margin/EWMA/rest and first-observation missing values account for remaining differences from canonical R4 semantics. Frozen R4 remains unchanged.

See the [report](../nba/feature-compatibility/RESEARCH_REPORT.md), [audit](../nba/feature-compatibility/audit.json), [feature comparison](../nba/feature-compatibility/feature_parity.csv) and [candidate sensitivity](../nba/feature-compatibility/frozen_candidate_sensitivity.csv).

This establishes historical training-input compatibility. It does not establish original V27 executable parity, current live certification, predictive improvement, authentic historical prices, out-of-sample calibration, external baseline EV or certified portfolio sizing. Fitted-candidate sensitivity is not an independent holdout test.

## Reproduction and integration

Resolve the exact original package through existing modeldata source handling, verify package/member hashes, and extract outside Git. Run `python3 research_feature_audit.py` at its root with numpy and pandas. Source code and full inputs remain in that pinned package. This documentation change does not install an operational adapter or claim to have imported the package into modeldata.

Before Plan A integration, provide a scoped source/feature identity, current chronology/as-of checks, candidate calibration validation and golden fixtures through a separate reviewed implementation. No automatic promotion.

November 29 verification: all 12 package members matched manifest sizes/hashes. A fresh audit run reproduced the saved 8,909-game feature parity and candidate sensitivity. No historical observations or accounts changed.
