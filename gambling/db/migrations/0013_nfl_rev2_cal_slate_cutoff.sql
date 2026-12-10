-- NFL REV2-CAL on slate-cutoff features becomes champion (user approval 2026-12-08).
-- Decision: docs/research/decisions/2026-12-08-nfl-rev2-cal-slate-cutoff.md
--
-- Same frozen REV2-CAL files (coefficients, calibration, tier rules) as NFL_REV2_CAL_20261024. The only
-- difference is the feature boundary: the archived score.py gives reconstruction.team_features completed games
-- only, so the latest weekly snapshot falls back to reconstruction.ASOF = 2026-10-27 (Week 7 data). This release
-- appends the target week's schedule without scores, so the snapshot boundary is the week's first gameday
-- (ChatGPT NFL Authority V1 nfl_feature_cutoff.prepare). Parity: 141/141 champion markets and 16/16 challenger
-- selections exact vs ChatGPT Authority V1 replays (Week 11, Nov 17, Nov 18, Week 12).
-- No refit. The old release keeps its history and moves to SHADOW (comparison column, no authority).

INSERT INTO model_releases VALUES ('NFL_REV2_CAL_SLATE_20261208', 'NFL', '["Moneyline", "Spread", "Total"]', 'MODEL', 'NFL v1.1 REV2 calibrated champion scored on slate-cutoff features (same frozen files as NFL_REV2_CAL_20261024)', '2026-12-08', NULL, 'IN_FROZEN_ARCHIVE', 'Frozen REV2-CAL files from the archive ZIP; week driver gambling/models/nfl/live.py with feature_cutoff=SLATE_BOUNDARY, which replaces the frozen call team_features(completed,2026,W,{}) by team_features(completed + week-W schedule rows with NaN scores,2026,W,{}) (pinned by tests/test_nfl_slate_cutoff.py).', 'docs/research/decisions/2026-12-08-nfl-rev2-cal-slate-cutoff.md (user approval 2026-12-08)', '2026-12-08T18:00:00+00:00');

INSERT INTO model_release_artifacts (release_id, location, artifact_role, sha256, bytes)
  SELECT 'NFL_REV2_CAL_SLATE_20261208', location, artifact_role, sha256, bytes
  FROM model_release_artifacts WHERE release_id = 'NFL_REV2_CAL_20261024';

INSERT INTO model_release_status (release_id, role, scoring_authority, wagering_authorized, effective_from_utc, evidence_level, decision_source, recorded_utc, notes) VALUES ('NFL_REV2_CAL_SLATE_20261208', 'CHAMPION', 1, 1, '2026-12-08T18:00:00+00:00', 'USER_CONFIRMED', 'docs/research/decisions/2026-12-08-nfl-rev2-cal-slate-cutoff.md: user chose "Corrected as champion" 2026-12-08', '2026-12-08T18:00:00+00:00', 'Replaces NFL_REV2_CAL_20261024 as champion with the same scoring and wagering flags.');
INSERT INTO model_release_status (release_id, role, scoring_authority, wagering_authorized, effective_from_utc, evidence_level, decision_source, recorded_utc, notes) VALUES ('NFL_REV2_CAL_20261024', 'SHADOW', 0, 0, '2026-12-08T18:00:00+00:00', 'USER_CONFIRMED', 'docs/research/decisions/2026-12-08-nfl-rev2-cal-slate-cutoff.md: stale-feature version kept as a labelled comparison column', '2026-12-08T18:00:00+00:00', 'Frozen ASOF-fallback features (games through 2026-10-27). History before 2026-12-08 unchanged.');
