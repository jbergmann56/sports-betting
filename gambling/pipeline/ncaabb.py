"""NCAABB daily pipeline around the live-capable V4 adapter (2026-12-23).

1. **Quotes:** the capture rows of NCAABB games starting on the slate date (Central)
   are copied to ``inputs/quotes.csv`` (hashed).
2. **Ratings:** the current-season SRS/OSRS/def-allowance generator
   (``gambling.features.ncaabb_current_srs``) as of the slate date, anchored to the
   prior season's own final ratings -- see that module's docstring for the one
   disclosed approximation (zero-prior bootstrap, not the original historical anchor).
3. **Scoring:** the unchanged frozen V4 scorer (``legacy_models/ncaabb_v4``,
   scikit-learn==1.8.0 pinned), run via ``gambling.models.ncaabb.v4_live``.
4. **Sheet:** every quoted side x the V4 champion, registry authority --
   ``gambling.betsheets.ncaabb.build_live_sheet``.

Output and recording as for NBA/NHL (``gambling/pipeline/common.py``, ``record.py``).

Capture and manual research use the shared V4 executor with distinct pinned input
profiles. The shared publisher writes the master and interactive views before the
capture seal. Original linked cash requires an explicit history configuration.
Optional research comparisons (frozen V5 shadow scores, T-Rank moneyline benchmark) are attached
only from an operator-pinned, hash-linked evidence bundle (``gambling.betsheets.ncaabb.capture_comparisons``);
they never change V4 rows, cash or authority. The season-week convention (1 + whole weeks since the first
scheduled game, confirmed 2026-12-23; independent feature certification pending), the prior bootstrap and the
lack of current slopes remain limitations of this capture adapter. See docs/sports/ncaabb.md.
"""
from __future__ import annotations

import csv
import json
from datetime import date as Date, datetime, timezone
from pathlib import Path
from typing import Optional

from gambling.betsheets.ncaabb import build_live_sheet
from gambling.features.ncaabb_current_srs import infer_season_labels, schedule_url
from gambling.models.ncaabb.v4_live import MODEL_PATH, engine_record
from gambling.pipeline.common import (VALIDATION_STATUS, PipelineError, finish, git_commit, new_run_dir, sha,
                                      write_slate_capture)
from gambling.scoring.sheet import Authority

PIPELINE_ID = "gambling.pipeline.ncaabb/2"


def pregame_check_time(slate_csv: Path, started: datetime) -> tuple[datetime, str]:
    """The time the pregame check (tip must be after it) is made against.

    The latest quote time in the slate capture: a quote read before tip is a pregame
    quote however late the sheet is built. Pipeline /1 used the run start instead, which
    blocked every row of a sheet built after the first tip (2026-12-23: quotes read at
    21:49 UTC, run at 01:26 UTC, all 30 rows BLOCKED). Falls back to the run start, the
    conservative choice, only when the capture carries no quote times.
    """
    with open(slate_csv, newline="", encoding="utf-8") as f:
        times = [r.get("snapshot_as_of_utc") for r in csv.DictReader(f)]
    times = [datetime.fromisoformat(t.replace("Z", "+00:00")) for t in times if t]
    if times:
        return max(times), "LATEST_QUOTE_AS_OF"
    return started, "RUN_STARTED_NO_QUOTE_TIME"


DEFAULT_HISTORY = Path("accounts") / "ncaabb.json"   # the standard NCAABB history config under the data folder
CASH_COLUMNS = ("four_bets", "four_pnl", "year_bets", "year_pnl", "cash_as_of", "cash_start", "history_note")


def default_history(data_dir: Optional[Path]) -> Optional[Path]:
    """``<data>/accounts/ncaabb.json`` when it exists and names an existing accounts database, else None."""
    if data_dir is None:
        return None
    cfg = Path(data_dir) / DEFAULT_HISTORY
    try:
        accounts = json.loads(cfg.read_text(encoding="utf-8-sig")).get("accounts") if cfg.is_file() else None
    except (OSError, ValueError):
        return None
    return cfg if accounts and Path(accounts).is_file() else None


def _keep_columns(rows: list[dict], reason: str) -> None:
    """Cash columns are always present; without verified history they are blank with the reason."""
    for r in rows:
        if not any(r.get(k) is not None for k in CASH_COLUMNS[:4]):
            for k in CASH_COLUMNS:
                r.setdefault(k, None)
            if not r.get("history_note"):
                r["history_note"] = "Verified cash unavailable: " + reason


def _add_cash(rows: list[dict], history_config: Optional[Path], data_dir: Optional[Path] = None) -> dict:
    """Verified cash join. An explicit ``--ncaabb-history`` failure blocks the run; the standard default
    (``data/accounts/ncaabb.json``, used by the scheduled task) is labelled unavailable on failure instead, so the
    columns stay with their reason and scoring continues."""
    explicit = history_config is not None
    config = Path(history_config) if explicit else default_history(data_dir)
    if config is None:
        reason = "no --ncaabb-history config given and no standard data/accounts/ncaabb.json"
        _keep_columns(rows, reason)
        return {"status": "UNAVAILABLE", "reason": reason}
    from gambling.betsheets.ncaabb.verified_cash import add_cash     # lazy: only with a config
    try:
        info = add_cash(rows, config)                                 # mutates rows in place
    except Exception as exc:  # noqa: BLE001 -- an explicitly requested cash join must not fail silently
        if explicit:
            raise PipelineError(f"--ncaabb-history cash join failed: {type(exc).__name__}: {exc}") from exc
        reason = f"standard history config failed: {type(exc).__name__}: {exc}"[:300]
        _keep_columns(rows, reason)
        return {"status": "UNAVAILABLE", "reason": reason, "config": "DEFAULT"}
    _keep_columns(rows, "no eligible original V4 row")
    out = {"status": "ADDED", **(info if isinstance(info, dict) else {"result": info})}
    return out if explicit else dict(out, config="DEFAULT")


def _load_comparisons(path: Optional[Path], pinned_sha256: Optional[str], quotes_csv: Path, slate: str):
    """Optional research comparison bundle (capture_comparisons.py); None unless explicitly requested.

    Needs both the file and the operator-pinned SHA256, and fails closed (PipelineError) otherwise.
    """
    if path is None and pinned_sha256 is None:
        return None
    if path is None or pinned_sha256 is None:
        raise PipelineError("--ncaabb-comparisons and --ncaabb-comparisons-sha256 must be given together")
    from gambling.betsheets.ncaabb.capture_comparisons import ComparisonError, load_bundle
    try:
        return load_bundle(Path(path), pinned_sha256, sha(quotes_csv), slate)
    except ComparisonError as exc:
        raise PipelineError(f"--ncaabb-comparisons rejected: {exc}") from exc


def run_ncaabb_daily(
    slate: str,
    quotes_csv: Path,
    out_root: Path,
    scoring_db: Optional[Path],
    current_schedule_path: Optional[Path] = None,
    prior_schedule_path: Optional[Path] = None,
    current_season_label: Optional[int] = None,
    prior_season_label: Optional[int] = None,
    authority: Optional[Authority] = None,
    python_executable: Optional[str] = None,
    model_path: Path = MODEL_PATH,
    now: Optional[datetime] = None,
    history_config: Optional[Path] = None,
    comparisons_path: Optional[Path] = None,
    comparisons_sha256: Optional[str] = None,
) -> dict:
    started = now or datetime.now(timezone.utc)
    slate_date = Date.fromisoformat(slate)
    quotes_csv = Path(quotes_csv)
    comparison_bundle = _load_comparisons(comparisons_path, comparisons_sha256, quotes_csv, slate)
    # Season label and schedule default: inferred from the slate date and fetched
    # straight from the sportsdataverse GitHub release (reachable even where Bovada/
    # ESPN are not) when no local copy is given -- pandas.read_csv reads a URL directly.
    if current_season_label is None or prior_season_label is None:
        inferred_current, inferred_prior = infer_season_labels(slate_date)
        current_season_label = current_season_label or inferred_current
        prior_season_label = prior_season_label or inferred_prior
    if current_schedule_path is None:
        current_schedule_path = schedule_url(current_season_label)
    if prior_schedule_path is None:
        prior_schedule_path = schedule_url(prior_season_label)
    run_id, run_dir = new_run_dir(out_root, "NCAABB", slate, started)
    slate_csv = run_dir / "inputs" / "quotes.csv"
    n = write_slate_capture(quotes_csv, "NCAABB", slate, slate_csv)
    if n == 0:
        raise PipelineError(f"capture has no NCAABB games starting on {slate} (Central)")
    if authority is None and scoring_db:
        authority = Authority.from_sqlite(str(scoring_db))
    check_utc, check_basis = pregame_check_time(slate_csv, started)
    # The scorer's own feature frame (SRS/OSRS/def-allowance, season_week, tip_time_source, etc.) is
    # handed back through ``inputs_sink`` -- the features are never read or recomputed a second time.
    # The positional ``None`` is build_live_sheet's ``previous``.
    scored_inputs = []
    rows = build_live_sheet(
        slate_csv, current_schedule_path, prior_schedule_path, slate_date, check_utc,
        current_season_label, prior_season_label, authority, python_executable, model_path,
        None, lambda frame: scored_inputs.append(frame.copy()),
    )
    cash = _add_cash(rows, history_config, out_root)
    history_config = history_config or (default_history(out_root) if cash.get("config") == "DEFAULT" else None)
    comparisons = None
    if comparison_bundle is not None:
        from gambling.betsheets.ncaabb.capture_comparisons import ComparisonError, apply_comparisons
        try:
            comparisons = apply_comparisons(rows, comparison_bundle)   # all-or-nothing; research fields only
        except ComparisonError as exc:
            raise PipelineError(f"--ncaabb-comparisons rejected: {exc}") from exc
    # Persist those exact inputs -- item C's master sheet (below) joins them back in on event_id.
    # Best-effort: a save failure here must never block the betsheet itself (features.csv is purely
    # an enrichment, not part of the scored contract).
    features_csv = run_dir / "inputs" / "features.csv"
    try:
        if not scored_inputs:
            raise RuntimeError("scoring did not report its feature inputs")
        scored_inputs[-1].to_csv(features_csv, index=False)
    except Exception as exc:  # noqa: BLE001 -- enrichment only, must not block the run
        features_csv = None
        features_error = str(exc)
    else:
        features_error = None
    as_of = sorted({r["quote_as_of_utc"] for r in rows if r.get("quote_as_of_utc")})
    manifest = {
        "pipeline": PIPELINE_ID, "validation_status": VALIDATION_STATUS, "sport": "NCAABB", "slate_date": slate,
        "run_id": run_id, "started_utc": started.isoformat(), "code_commit": git_commit(),
        "releases": {"champion": "NCAABB_V4_PROD_THROUGH2025 (migration 0016, USER_CONFIRMED)"},
        "authority_source": str(scoring_db) if authority is not None and scoring_db else
        ("injected" if authority is not None else "NONE (no registry: sheet statuses cannot be production)"),
        "inputs": {
            "capture_quotes_csv": {"path": str(quotes_csv), "sha256": sha(quotes_csv),
                                   "quote_as_of_utc_min": as_of[0] if as_of else None,
                                   "quote_as_of_utc_max": as_of[-1] if as_of else None},
            "scorer_quotes_csv": {"sha256": sha(slate_csv), "rows": n},
            "current_schedule_csv": str(current_schedule_path),
            "prior_schedule_csv": str(prior_schedule_path),
            "model_sha256": sha(model_path),
            "engine": engine_record(model_path),
            "features_csv_sha256": sha(features_csv) if features_csv else None,
            "ncaabb_history_config_sha256": sha(history_config) if history_config else None,
        },
        "cash": cash,
        **({"comparisons": comparisons} if comparisons is not None else {}),
        "pregame_check": {"utc": check_utc.isoformat(), "basis": check_basis},
        "season_labels": {"current": current_season_label, "prior": prior_season_label},
        "known_gaps": [
            "season_week = 1 + whole weeks since the current season's first scheduled game "
            "(whole 7-day weeks; convention confirmed by Berg on 2026-12-23). Independent feature "
            "certification is pending; it is not a canonical source in this repo.",
            "srs_slope_28d not computed.",
            "Prior-season anchor is a zero-prior bootstrap, not the original historical "
            "NCAABB_DB_CLEAN_REBUILT_2021_2025.csv reconstruction (not present in this checkout).",
            "Cash/accounts columns are filled from --ncaabb-history CONFIG, or else from the standard "
            "data/accounts/ncaabb.json (gambling.betsheets.ncaabb.verified_cash.add_cash). Without "
            "verified history the columns stay, blank, with the reason in history_note, and the "
            "manifest's cash block says UNAVAILABLE.",
            "master_betsheet_pos_ev (item C) is a scoped-down first cut (2026-12-24): existing "
            "betsheet rows reshaped into the standard 24-column layout; T-Rank and any cash column "
            "without a verified history config are dash-with-reason placeholders.",
            "master_betsheet_pos_ev and inline.html/ledger.json are written by the one shared "
            "gambling.betsheets.ncaabb.publish.publish, the same call the manual phase-4 "
            "route (gambling.betsheets.ncaabb_operational.daily_score) uses. Run folders are "
            "sealed (run_archive.json). features.csv is the exact feature frame the scorer was "
            "run on (not recomputed); it is hashed, but the schedule bytes are not archived.",
        ],
        "outputs": {"games_quoted": len({r["event_id"] for r in rows if "event_id" in r})},
    }
    result = finish(run_dir, rows, manifest, now)
    from gambling.betsheets.ncaabb.publish import publish
    published = publish(run_dir, rows, features_csv=features_csv, run_id=run_id,
                        subtitle=f"NCAABB {slate} - V4 champion, live capture")
    master_note = published["master_betsheet_pos_ev"]
    if features_error:
        master_note["features_join_error"] = features_error
    result["outputs"]["master_betsheet_pos_ev"] = master_note
    result["outputs"]["inline"] = published["inline"]
    (run_dir / "manifest.json").write_bytes(json.dumps(result, indent=2, default=str).encode("utf-8"))
    from gambling.pipeline import run_archive
    result["archive_sha256"] = run_archive.seal(run_dir, started)     # last: every file of the run, hashed
    from gambling.accounts.freshness import record_run   # receipt outside the sealed folder; never fatal
    result["cash_receipt"] = record_run("NCAABB", slate_date=slate, run_id=run_id, accounts_db=_ncaabb_accounts(
        history_config, out_root), data_dir=out_root, run_dir=run_dir,
        archive_sha256=result["archive_sha256"]).get("freshness_status")
    return result


def _ncaabb_accounts(history_config: Optional[Path], data_dir: Path) -> Optional[Path]:
    """The accounts database the NCAABB history config names, else the default ``data/accounts/accounts.sqlite``."""
    try:
        named = json.loads(Path(history_config).read_text(encoding="utf-8-sig")).get("accounts") if history_config else None
    except (OSError, ValueError):
        named = None
    path = Path(named) if named else Path(data_dir) / "accounts" / "accounts.sqlite"
    return path if path.is_file() else None
