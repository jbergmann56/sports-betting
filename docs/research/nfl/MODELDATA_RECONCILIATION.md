# NFL-B01 modeldata reconciliation contract

Recorded December 4, 2026 (America/Chicago). This is a repository-schema review, not a query of the user's local SQLite file.

## Authoritative join path

The shared store is the existing rolling-history SQLite database. The public repository schema defines this path:

`events.game_key` → `market_quotes.game_key` / `model_scores.game_key` → `settlements.game_key` and `official_game_results`.

A quote is joined to a model score through `model_scores.quote_id` → `market_quotes.quote_id`. The score release is `model_scores.release_id`, with legacy `model_version` aliases resolved through the registered release tables. The two nominated releases are `NFL_REV2_CAL_20261024` and `NFL_W8_FULL_SLOPE_20261026`.

## Admission-field mapping

| Admission requirement | Repository field or source | Result |
|---|---|---|
| Physical game identity | `events.game_key`, `model_scores.game_key` | Available |
| Kickoff | `events.start_utc` | Available when populated |
| Quote identity | `market_quotes.quote_id`, `model_scores.quote_id` | Available |
| Quote line and odds | `market_quotes.line`, `market_quotes.odds_american`; score copies `quoted_line`, `quoted_odds` | Available, must cross-check |
| Quote snapshot time | `market_quotes.quote_captured_utc` / `events.quote_captured_utc` | Available |
| Source receipt time | `market_quotes.received_utc`, fetch-attempt `received_utc` | May be absent on frozen legacy rows; cannot substitute snapshot time without labeling the limitation |
| Model role and frozen release | `model_scores.model_role`, `model_scores.release_id`, registered status history | Available only when the release link is present and approved |
| Score time | `model_scores.scored_at_utc` and `scored_time_provenance` | Available only for rows that recorded it |
| Feature cutoff | No core `model_scores` column; must come from a pinned `md_*` feature dataset/run input | Missing unless separately imported |
| Source availability | `md_dataset_versions.available_from_utc` for a published pinned input | Missing unless separately imported |
| Quote payload hash | `market_quotes.source_sha256` identifies the source file, not an individual quote payload | Per-quote hash missing; do not reuse the file hash |
| Feature snapshot hash | No core score field; must be a content-addressed `md_source_files.sha256` linked by a run input | Missing unless separately imported |
| Model code hash | Registered `model_release_artifacts.sha256` | Release-level evidence available; exact row manifest still required |
| Unconditional probabilities | Core score has `model_probability` only | Blocked: binary/conditional values cannot be relabeled as `p_win,p_push,p_loss` |
| Settlement result | `quote_outcomes`, `settlements`, and `official_game_results` | Joinable, but source chronology and correction audit still required |
| Final-result observation time | `official_game_results.observed_utc` or settlement provenance | Must be retained separately from forecast admission |
| Actual cash result | Separate accounts database | Out of scope for this modeldata cohort |

## Fail-closed rule

A historical row can be exported to the prospective admission module only when the missing fields above are supplied by an immutable, pregame-pinned source record. In particular:

- Do not convert `model_probability` to unconditional probabilities when an integer line can push.
- Do not use `quote_captured_utc` as a bookmaker receipt time when `received_utc` is absent.
- Do not use a source-file hash as a per-quote payload hash.
- Do not infer feature availability from the time a model score was written.
- Do not select only `PRODUCTION_QUALIFIED`, positive-EV, or wagered rows; preserve evaluated, pass, negative-EV, and blocked rows in the audit.
- Do not treat a settlement join as evidence that the original pregame record was available before kickoff.

The current repository fixtures demonstrate why this matters: the NFL frozen bet-sheet carries both Champion and Challenger rows and quote timestamps, but its probability fields can be blank or marked `CONDITIONAL_DECISIVE`, and Adjusted Kelly is explicitly unavailable. It is a replay fixture, not an admitted prospective cohort.

## Required export manifest

Before admitting a real cohort, create a new immutable modeldata export containing:

1. one row per original model score with the exact release, role, quote, line, odds, score time, and source row identity;
2. a companion feature/input manifest with per-row feature cutoff, publication/availability time, source hash and model-run pin;
3. a per-quote source manifest distinguishing capture time, bookmaker receipt time, request/response evidence and source-file hash;
4. explicit unconditional `p_win,p_push,p_loss` or an explicit rejection reason;
5. an outcome manifest linked to official and independent final evidence, with observation times and corrections;
6. the audit cutoff and export SHA-256.

The export should be registered as a published `md_dataset_version` only after reconciliation. Until then, it remains a research candidate and cannot change Plan A.
