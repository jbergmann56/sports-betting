# October 29 posterior recovery | December 21 verification

A4 asked whether a runnable archived NHL posterior, joint optimizer and matching output exist outside the 17 audited repository trees. The answer for research release NHL_POSTERIOR_JOINT_KELLY_SHADOW_RESEARCH_V1_20261029 is yes. Its signed-off production status remains unestablished. The forecast freeze explicitly records adjusted_kelly_certified=false, pregame scoring only and unverified bookmaker timing.

## Reproduction boundary

The [audit manifest](../results/2026-12-21-nhl-shadow-replay.json) pins five private archive digests, exact member locations, two output hashes per comparison and maximum differences. It contains no private account rows or portfolio decisions. Verify archive and member SHA-256 values before replay in a private isolated working directory.

1. Use the October 29 shadow freeze to verify SOURCE/run.py and all four shadow output hashes. The internal registration was at 18:43:35.854645 UTC and the saved artifact was created at 18:43:42.405664 UTC before the 23:00 UTC slate. The posterior uses outcomes only through October 28.
2. Restore the member layout in the audit manifest. Use the October 28 research upgrade for the optimizer and October 27 input, October 28 forward freeze for prospective_validation and October 27 joint candidates, October 29 corrected continuation for outputs/nhl_oct29_2026, and the October 27 V15 research ZIP for code/v15_joint_score_challenger.py under nhl_rebuild. The alternative Phase 2 archive contains the identical optimizer digest.
3. The replay used Python 3.12.16, NumPy 2.3.5, SciPy 1.17.0, pandas 2.2.3 and scikit-learn 1.8.0. Set OPENBLAS_NUM_THREADS and OMP_NUM_THREADS to 1, then invoke the original unmodified source in isolated Python mode with a fresh temporary output path and 2,500 scenarios. The original script checks the two prior ledger hashes, pregame registrations and marginal parity to 3e-6. Preserve all original random seeds. Discard the private replay folder after comparing results.
4. Compare each of 14 shadow contracts by identity and order, then all five stored posterior fields. Compare the scorecard, posterior calibration, prior sensitivity and metrics independently. Exclude new execution timestamps from comparison.

## Results and decision

All 14 contracts matched across all 70 stored posterior values. The portfolio CSV, prior-sensitivity CSV, forward scorecard and calibration JSON matched byte for byte. Two floating-point fields in the summary JSON differed by 2.08e-17 and 1.11e-16. Unchanged research code reproduced the archived output at stored precision.

The fit used 14 settled games from October 27–28 across just two dates. The archived 2,500 worlds are simulated draws. They do not increase the historical sample size. The October 29 freeze labels every reference row uncertified. No independent validation, calibrated cross-game shock model, verified original quote timing or approval linking this solver to the production policy was recovered. Do not present the shadow values as production Adjusted Kelly. Seek independent approval/version evidence and additional genuinely forward calibration and portfolio validation. No production fields changed.
