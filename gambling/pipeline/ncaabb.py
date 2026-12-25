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

Known gaps, carried from the plan doc (``claude/2026-12-22-ncaabb-automated-betsheet-plan.md``):
``season_week`` is a disclosed Claude-made convention, not a canonical source; cash/accounts
columns are not yet wired (item D); no standard 24-column tab yet (item C) -- this produces
the same shared-contract sheet every other sport's pipeline produces, not yet the
``master_betsheet_pos_ev`` short sheet.
"""
from __future__ import annotations

import csv
import json
from datetime import date as Date, datetime, timezone
from pathlib import Path
from typing import Optional

from gambling.betsheets.ncaabb import build_live_sheet
from gambling.betsheets.ncaabb import master_sheet
from gambling.features.ncaabb_current_srs import infer_season_labels, schedule_url
from gambling.models.ncaabb.v4_live import MODEL_PATH, feature_inputs_for_capture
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
) -> dict:
    started = now or datetime.now(timezone.utc)
    slate_date = Date.fromisoformat(slate)
    quotes_csv = Path(quotes_csv)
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
    rows = build_live_sheet(
        slate_csv, current_schedule_path, prior_schedule_path, slate_date, check_utc,
        current_season_label, prior_season_label, authority, python_executable, model_path,
    )
    # Persist the per-game feature inputs (SRS/OSRS/def-allowance, season_week, tip_time_source,
    # etc.) that build_live_sheet computes and discards after scoring -- item C's master sheet
    # (below) joins them back in on event_id. Best-effort: a join failure here must never block
    # the betsheet itself (features.csv is purely an enrichment, not part of the scored contract).
    features_csv = run_dir / "inputs" / "features.csv"
    try:
        feature_inputs_for_capture(
            slate_csv, current_schedule_path, prior_schedule_path, slate_date, check_utc,
            current_season_label, prior_season_label,
        ).to_csv(features_csv, index=False)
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
        },
        "pregame_check": {"utc": check_utc.isoformat(), "basis": check_basis},
        "season_labels": {"current": current_season_label, "prior": prior_season_label},
        "known_gaps": [
            "season_week is a disclosed, Claude-made convention (1 + weeks since the current "
            "season's first scheduled game) -- not a canonical source in this repo.",
            "srs_slope_28d not computed.",
            "Prior-season anchor is a zero-prior bootstrap, not the original historical "
            "NCAABB_DB_CLEAN_REBUILT_2021_2025.csv reconstruction (not present in this checkout).",
            "Cash/accounts columns (item D) are not yet wired into this pipeline's output.",
            "master_betsheet_pos_ev (item C) is a scoped-down first cut (2026-12-24): existing "
            "betsheet rows reshaped into the standard 24-column layout, with T-Rank (col 11) and "
            "cash (cols 12-15, 20, 22-24) as dash-with-reason placeholders. Run folders are now "
            "sealed (run_archive.json, 2026-12-25, same shared gambling.pipeline.run_archive "
            "module NBA/NFL/NCAAFB use) -- reproduce/verify CLI and interactive HTML are still "
            "not built for NCAABB.",
        ],
        "outputs": {"games_quoted": len({r["event_id"] for r in rows if "event_id" in r})},
    }
    result = finish(run_dir, rows, manifest, now)
    master_note = master_sheet.write(run_dir, rows, features_csv=features_csv, run_id=run_id)
    if features_error:
        master_note["features_join_error"] = features_error
    result["outputs"]["master_betsheet_pos_ev"] = master_note
    (run_dir / "manifest.json").write_bytes(json.dumps(result, indent=2, default=str).encode("utf-8"))
    from gambling.pipeline import run_archive
    result["archive_sha256"] = run_archive.seal(run_dir, started)     # last: every file of the run, hashed
    return result
