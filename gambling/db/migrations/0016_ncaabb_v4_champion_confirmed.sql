-- NCAABB V4 champion authority confirmed by the user (2026-12-15).
-- Decision: docs/research/decisions/2026-12-15-ncaabb-v4-champion-confirmed.md
--
-- Appends one status row. The original row (evidence INFERRED, effective 2026-10-06, inferred from the model
-- binary's timestamp) is not changed; scores quoted before this row keep resolving to it. Role, scoring authority
-- and wagering authorization are the same as before: nothing is promoted, demoted or re-tiered.

INSERT INTO model_release_status (release_id, role, scoring_authority, wagering_authorized, effective_from_utc, evidence_level, decision_source, recorded_utc, notes) VALUES ('NCAABB_V4_PROD_THROUGH2025', 'CHAMPION', 1, 1, '2026-12-16T00:39:00+00:00', 'USER_CONFIRMED', 'docs/research/decisions/2026-12-15-ncaabb-v4-champion-confirmed.md: user confirmed V4 as the NCAABB production champion 2026-12-15', '2026-12-16T00:39:00+00:00', 'Confirms the champion role only. The earlier effective date (2026-10-06) stays INFERRED on the original row; no tier, eligibility, sizing or Kelly rule is changed.');
