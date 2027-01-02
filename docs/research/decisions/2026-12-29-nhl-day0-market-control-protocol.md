# Can seasonal calibration of the market explain the Day-0 comparison?

December 29, 2026 · D0-ML-CONTROL-01 · Exploratory research after the [seasonal comparison](2026-12-29-nhl-day0-seasonal-results.md). Both seasonal variants, directions of previous results and historical test outcomes have been inspected. This protocol fixes a matched benchmark before its evaluation. No prospective claims.

## Matched historical controls

Consult [the Gambling cleanup, progress and original model records](2026-12-29-nhl-original-training-sources.md). Verify the archived folds, normalized pair inputs, [seasonal rules](2026-12-29-nhl-day0-seasonal-protocol.md) and all six seasonal outputs by hash. Require the same physical games, prior-season ML inputs, results, no-vig probabilities and roles. Verify both selected prices and source against the V13 inputs. Use 1,311 season-ending 2023 games solely for calibration history, then 1,310 development games ending 2024 and 1,312 previously inspected test games ending 2025. Never use prospective games. Stop on unresolved mismatch.

Apply the same two intercept-only procedures to each game's original no-vig market reference, without using Day-0 forecasts or Day-0 residuals when fitting the controls. M-A freezes the immediately preceding season's calibration. M-B adds equally weighted current-season observations dated strictly before the previous Monday and updates each Monday. Preserve the one-week gap, exact input IDs, latest dates and fitted intercepts. Confirm the control's predictions are unchanged when Day-0 inputs alone are perturbed, and verify future-result isolation. These controls are research calculations and cannot replace issued probabilities.

## Four comparisons

Use conditional home-win log loss on the same 2,622 games. Compare D0-ML-SEASON-01A against M-A and D0-ML-SEASON-01B against M-B. Also compare M-A and M-B separately against the unadjusted market. Negative favors the first method. One two-sided Holm family at 5% for the four contrasts. Use paired losses, Monday week clusters, centered sums with G/(G−1) variance adjustment, Student intervals with G−1 degrees of freedom and a 12-week minimum. Report pooled and season losses, bias, Brier, slope and intercept, week omission ranges and season direction. Descriptively decompose the B versus unadjusted market gap into B versus M-B plus M-B versus unadjusted market. Check the same identity for A. No additional tests or tuning. Consecutive fits share training history and inference remains exploratory.

Keep the Day-0 champion and live app unchanged. No tier, sizing, cash or authorization changes. Leave v0.1 and dependent discovery blocked. Continue Day-0 OU V1 and V15 Conditional Count V6 pregame monitoring through January 17.
