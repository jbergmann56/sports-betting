-- NBA R3 artifact recovery and V3 full-market registration (2026-11-28). Append-only.
--
-- model_releases is append-only, so NBA_R3_20261029 keeps its registered artifact_status
-- ARTIFACTS_MISSING (migration 0005). Artifact status changes are recorded in the new append-only
-- model_release_artifact_status table; the effective status is the latest row, else the registered one.
--
-- * NBA_R3_20261029: release files recovered byte-for-byte from ChatGPT's NBA_V414_CONSOLIDATED_OFFLINE.zip
--   (sha256 52ed64a1...) into legacy_models/nba_r3; RELEASE_HASHES.json (sha256 0b7a7519...) verifies every
--   file. NO status row is added: R3 stays CHALLENGER, scoring_authority 0, wagering_authorized 0.
-- * NBA_V3_FULL_MARKET_20261122: frozen V3 full-market probability layer (legacy_models/nba_v3_full_market),
--   a shared component over the R4/R3 structural forecasts. Registered SHADOW, not wager-authorized.
-- * NBA_R4_V27_20261030: untouched (CHAMPION, wager-authorized).
-- Nothing here refits, re-tiers or promotes a model, and no recorded score is changed.

CREATE TABLE model_release_artifact_status (
 status_id INTEGER PRIMARY KEY AUTOINCREMENT,
 release_id TEXT NOT NULL REFERENCES model_releases(release_id),
 artifact_status TEXT NOT NULL CHECK (artifact_status IN
   ('COMPLETE', 'IN_FROZEN_ARCHIVE', 'PARTIAL', 'ARTIFACTS_MISSING')),
 effective_from_utc TEXT NOT NULL,
 evidence TEXT NOT NULL,
 recorded_utc TEXT NOT NULL
);
CREATE TRIGGER model_release_artifact_status_no_update BEFORE UPDATE ON model_release_artifact_status
BEGIN SELECT RAISE(ABORT, 'model_release_artifact_status is append-only'); END;
CREATE TRIGGER model_release_artifact_status_no_delete BEFORE DELETE ON model_release_artifact_status
BEGIN SELECT RAISE(ABORT, 'model_release_artifact_status is append-only'); END;

CREATE VIEW effective_artifact_status AS
 SELECT r.release_id,
        r.artifact_status AS registered_artifact_status,
        COALESCE((SELECT a.artifact_status FROM model_release_artifact_status a WHERE a.release_id = r.release_id
                  ORDER BY julianday(a.effective_from_utc) DESC, a.status_id DESC LIMIT 1),
                 r.artifact_status) AS artifact_status,
        (SELECT a.evidence FROM model_release_artifact_status a WHERE a.release_id = r.release_id
          ORDER BY julianday(a.effective_from_utc) DESC, a.status_id DESC LIMIT 1) AS artifact_status_evidence
 FROM model_releases r;

DROP VIEW current_release_status;
CREATE VIEW current_release_status AS
 SELECT r.sport, r.release_id, r.component_kind, r.markets_json, e.artifact_status,
        h.role, h.scoring_authority, h.wagering_authorized, h.effective_from_utc,
        h.evidence_level, h.decision_source, e.registered_artifact_status
 FROM model_releases r
 JOIN effective_artifact_status e ON e.release_id = r.release_id
 LEFT JOIN release_status_history h ON h.release_id = r.release_id AND h.effective_until_utc IS NULL;

-- R3 recovered artifacts (paths under the package root)
INSERT INTO model_release_artifacts VALUES ('NBA_R3_20261029', 'legacy_models/nba_r3/nba.py', 'CODE', 'd11df93868d1cc664d0d32f26f6a8442340cc52d0b86c46b6223cc6bfc71d238', 5417);
INSERT INTO model_release_artifacts VALUES ('NBA_R3_20261029', 'legacy_models/nba_r3/scoring_core.py', 'CODE', 'd416e0652cab1f25d3ff2b5cee2a4b52268f72b814d80d66a49eeb47343f376e', 9778);
INSERT INTO model_release_artifacts VALUES ('NBA_R3_20261029', 'legacy_models/nba_r3/portfolio_kelly.py', 'CODE', '09476d0eaa2d8a7435fe5db092bc69a5aff4f3a14e24e44520424cf742fe546a', 1483);
INSERT INTO model_release_artifacts VALUES ('NBA_R3_20261029', 'legacy_models/nba_r3/dependence.py', 'CODE', '3130924b30d23352f6f0b5f6849f0718985867738d3aff828df6ea0d046e8483', 1841);
INSERT INTO model_release_artifacts VALUES ('NBA_R3_20261029', 'legacy_models/nba_r3/ACTIVE_RELEASE.json', 'AUTHORITY', 'f08344defb9babcb5c412e98365f150cc364a6f02a75b999cbd880b521683636', 1365);
INSERT INTO model_release_artifacts VALUES ('NBA_R3_20261029', 'legacy_models/nba_r3/DEPENDENCE_MODEL.json', 'CONFIG', '54e75861eb9bb0de623063453c3a31ef9e59d84e06e40ed5619e6ccc63cab67b', 723);
INSERT INTO model_release_artifacts VALUES ('NBA_R3_20261029', 'legacy_models/nba_r3/data/v27_coefficients.json', 'COEFFICIENTS', 'df214c5ce427f4d39a86afd2fa301f3498e5eef77617a55e9b9e7b37f8d04771', 20581);
INSERT INTO model_release_artifacts VALUES ('NBA_R3_20261029', 'legacy_models/nba_r3/data/history.csv', 'DATA', '1ef416304f687bd731cb9f6529b3a79feb076e5ac70c42364231e80a4c3bf09a', 1625419);
INSERT INTO model_release_artifacts VALUES ('NBA_R3_20261029', 'legacy_models/nba_r3/data/corrected_historical_master.csv', 'DATA', '2b9ce96b7f63140468e2e03acecf58dff8080ce553676e4ba0f4e007858e692a', 5758566);
INSERT INTO model_release_artifacts VALUES ('NBA_R3_20261029', 'legacy_models/nba_r3/RELEASE_HASHES.json', 'AUTHORITY', '0b7a7519c686cd576fe61c1aa01672419eca87720b8f8c39b96de54ca91beb22', 838);

INSERT INTO model_release_artifact_status (release_id, artifact_status, effective_from_utc, evidence, recorded_utc) VALUES
 ('NBA_R3_20261029', 'COMPLETE', '2026-11-28T00:00:00+00:00',
  'Recovered byte-for-byte from NBA_V414_CONSOLIDATED_OFFLINE.zip (sha256 52ed64a11d1befbe8d85f662bac5581edc2cccde8e02dfa2c6e027fe97f76e65) member platform/live_platform/frozen_r3; RELEASE_HASHES.json 0b7a7519... verifies all 9 files (= ChatGPT feature/nba-r3-recovery pin); nba.py d11df938 = v0.8.10 asset map. docs/reconciliation/2026-11-28-chatgpt-v414-nba.md. Artifact recovery only: role and authorization unchanged.',
  '2026-11-28T00:00:00+00:00');

-- V3 full-market probability layer
INSERT INTO model_releases VALUES ('NBA_V3_FULL_MARKET_20261122', 'NBA', '["Moneyline", "Spread", "Total"]', 'SHARED_COMPONENT', 'NBA Model Authority V3 full-market layer (NBA_MODEL_AUTHORITY_V3_FULL_MARKET): broad P(win/push/loss) for every ML/spread/total side from an R4/R3 structural forecast; frozen push tables; V27 tier rules unchanged', '2026-11-22', NULL, 'COMPLETE', 'Code and config hash-checked by gambling.models.nba.fullmarket.load_v3; config data_sha256 = R4 previous_historical_master.csv.', 'legacy_models/nba_v3_full_market/NBA_MODEL_AUTHORITY_V3_FULL_MARKET_MANIFEST.txt', '2026-11-28T00:00:00+00:00');
INSERT INTO model_release_artifacts VALUES ('NBA_V3_FULL_MARKET_20261122', 'legacy_models/nba_v3_full_market/nba_v3_full_market_scoring.py', 'CODE', '5816e61209845c11229833eefba5491a2c5336164eb1b21b8f7832507bf517ff', 7236);
INSERT INTO model_release_artifacts VALUES ('NBA_V3_FULL_MARKET_20261122', 'legacy_models/nba_v3_full_market/NBA_MODEL_AUTHORITY_V3_FULL_MARKET_CONFIG.json', 'CONFIG', '02d89a32ae590558549e876af0d2366fd0eea7fdb8c01386217fa62568356887', 9394);
INSERT INTO model_release_artifacts VALUES ('NBA_V3_FULL_MARKET_20261122', 'legacy_models/nba_v3_full_market/NBA_MODEL_AUTHORITY_V3_FULL_MARKET_MANIFEST.txt', 'AUTHORITY', 'c1ea7b592b55317af4769423749668ed4407440c6c4e6338be834c04374a22e8', 2618);
INSERT INTO model_release_artifacts VALUES ('NBA_V3_FULL_MARKET_20261122', 'legacy_models/nba_v3_full_market/NBA_V3_FULL_MARKET_CALIBRATION_LEDGER.csv', 'DATA', 'f9947c7e7932cc654a3ff9c82257117382f180a27fc24c605edcb0376148f0d3', 1517685);
INSERT INTO model_release_status (release_id, role, scoring_authority, wagering_authorized, effective_from_utc, evidence_level, decision_source, recorded_utc, notes) VALUES ('NBA_V3_FULL_MARKET_20261122', 'SHADOW', 0, 0, '2026-11-22T06:00:00+00:00', 'DOCUMENTED', 'legacy_models/nba_v3_full_market/PROVENANCE.md and docs/model-authority.md (2026-11-28): broad probabilities shadow for wager authorization; V27 tier rules remain the authorization layer', '2026-11-28T00:00:00+00:00', 'Used for complete scoring and line-specific push probabilities on the NBA sheet; never creates a production status.');
