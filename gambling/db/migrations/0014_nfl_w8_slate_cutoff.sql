-- NFL W8 full-slope challenger moves to slate-cutoff features (user approval 2026-12-08).
-- Decision: docs/research/decisions/2026-12-08-nfl-w8-slate-cutoff.md
--
-- Same frozen W8 full-slope files as NFL_W8_FULL_SLOPE_20261026. The only difference is the feature boundary
-- (see 0013): the target week's first gameday instead of the archived script's 2026-10-27 fallback.
-- Parity: 16/16 challenger selections exact vs ChatGPT NFL Authority V1 replays on slate features.
-- No refit. CHALLENGER only: no scoring authority, no wagering. NFL bet sizing is unchanged by this migration.
-- The old release keeps its history and moves to SHADOW (comparison column, no authority).

INSERT INTO model_releases VALUES ('NFL_W8_FULL_SLOPE_SLATE_20261208', 'NFL', '["Moneyline", "Spread", "Total"]', 'MODEL', 'NFL full-history primary2018 reconstructed nested policy (W8 full-slope challenger) scored on slate-cutoff features (same frozen files as NFL_W8_FULL_SLOPE_20261026)', '2026-12-08', NULL, 'IN_FROZEN_ARCHIVE', 'Frozen W8 files from the archive ZIP; week driver gambling/models/nfl/live.py with feature_cutoff=SLATE_BOUNDARY (the same driver run that scores NFL_REV2_CAL_SLATE_20261208; the challenger columns of that run), pinned by tests/test_nfl_slate_cutoff.py.', 'docs/research/decisions/2026-12-08-nfl-w8-slate-cutoff.md (user approval 2026-12-08)', '2026-12-08T18:00:00+00:00');

INSERT INTO model_release_artifacts (release_id, location, artifact_role, sha256, bytes)
  SELECT 'NFL_W8_FULL_SLOPE_SLATE_20261208', location, artifact_role, sha256, bytes
  FROM model_release_artifacts WHERE release_id = 'NFL_W8_FULL_SLOPE_20261026';

INSERT INTO model_release_status (release_id, role, scoring_authority, wagering_authorized, effective_from_utc, evidence_level, decision_source, recorded_utc, notes) VALUES ('NFL_W8_FULL_SLOPE_SLATE_20261208', 'CHALLENGER', 0, 0, '2026-12-08T18:00:00+00:00', 'USER_CONFIRMED', 'docs/research/decisions/2026-12-08-nfl-w8-slate-cutoff.md: user approved moving the W8 challenger to slate-cutoff features 2026-12-08', '2026-12-08T18:00:00+00:00', 'Replaces NFL_W8_FULL_SLOPE_20261026 as challenger. No scoring authority, no wagering, as before.');
INSERT INTO model_release_status (release_id, role, scoring_authority, wagering_authorized, effective_from_utc, evidence_level, decision_source, recorded_utc, notes) VALUES ('NFL_W8_FULL_SLOPE_20261026', 'SHADOW', 0, 0, '2026-12-08T18:00:00+00:00', 'USER_CONFIRMED', 'docs/research/decisions/2026-12-08-nfl-w8-slate-cutoff.md: stale-feature version kept as a labelled comparison column', '2026-12-08T18:00:00+00:00', 'Frozen ASOF-fallback features (games through 2026-10-27). History before 2026-12-08 unchanged.');
