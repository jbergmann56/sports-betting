-- NHL V11 betsheet authority registered as a CHALLENGER release (user approval 2026-12-10).
-- Decision: docs/research/decisions/2026-12-10-nhl-v11-challenger.md
--
-- Identity only: the V11 runtime (NHL_BETSHEET_AUTHORITY_V11.zip, SHA-256 9a07e822...879a, manifest SHA-256
-- 877d0231...e7ecdb7) is pinned in gambling/betsheets/nhl/v11_runtime_pins.json and its bytes sit in md_source_files.
-- No artifact rows are recorded here because the archive's member sizes are not part of the public pins.
-- CHALLENGER only: no scoring authority, no wagering. The Day-0 releases keep their existing roles and history.
-- Grand Salami has no release and stays BLOCKED, so it is not listed as a market.

INSERT INTO model_releases VALUES ('NHL_V11_BETSHEET_AUTHORITY_20261128', 'NHL', '["Moneyline", "Spread", "Total"]', 'MODEL', 'NHL V11 betsheet authority runtime (pasted Bovada board, V11 state checkpoint, frozen Day-0 scorer plus challenger columns)', '2026-11-28', NULL, 'PARTIAL', 'Identity pinned by archive and manifest SHA-256 (v11_runtime_pins.json); 33 runtime assets in md_source_files; account ledgers and the nested wager archive are never imported. Artifact rows are not recorded.', 'docs/research/decisions/2026-12-10-nhl-v11-challenger.md (user approval 2026-12-10)', '2026-12-10T23:59:00+00:00');

INSERT INTO model_release_status (release_id, role, scoring_authority, wagering_authorized, effective_from_utc, evidence_level, decision_source, recorded_utc, notes) VALUES ('NHL_V11_BETSHEET_AUTHORITY_20261128', 'CHALLENGER', 0, 0, '2026-12-10T23:59:00+00:00', 'USER_CONFIRMED', 'docs/research/decisions/2026-12-10-nhl-v11-challenger.md: user approved registering V11 as a challenger 2026-12-10', '2026-12-10T23:59:00+00:00', 'Research only: zero authorized stake. No existing release, tier or status row is changed.');
