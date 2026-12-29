"""NBA daily pipeline around the frozen R4 (V27) scorer.

Steps (each recorded in ``manifest.json`` with SHA-256 hashes):

1. **Quotes:** a Bovada capture ``quotes.csv`` (``gambling fetch``). The scorer's quote JSON is built with
   the archived builder's rules (complete six-side pregame boards whose Central-time start date is the
   slate date; a quote at or after the start is an error).
2. **History:** the frozen base history (through 2026-11-11, hash-checked) plus recorded ESPN finals
   from ``official_game_results`` up to the day before the slate, written to a NEW file in the run
   folder. Team names the base never used stop the run unless explicitly allowed. The scorer itself
   rejects history more than 7 days stale.
3. **Scoring:** the unchanged ``legacy_models/nba_r4/nba.py score`` (it verifies its own release hashes).
   By default also the recovered frozen R3 challenger (``legacy_models/nba_r3``, pinned manifest) on the
   SAME quotes JSON and history, through the same launcher, written to ``forecasts_r3.csv``; if the release
   does not verify or the scorer fails, R3 is BLOCKED with the reason (``--no-r3`` disables it).
   Scoring availability only: R3 is never wager-authorized.
3b. **Full market (default):** the frozen V3 layer gives the line-specific push probability, so integer-line
   rows become unconditional (P(win) = (1 - P(push)) x P(win | decisive)), and writes ``fullmarket.csv``
   (R4 and R3 x original-tier and broad V3 bases; shared with ``nba_fullmarket``). ``--no-full-market``
   gives the original R4-only sheet.
4. **Sheet:** every quoted side of the slate x R4 champion and the R3 challenger, authority from the
   release registry at quote time, written as CSV and Excel.

Nothing is written to ``gambling.sqlite``; the scoring database is opened read-only. Each run gets its own
new folder ``<data>/daily/NBA/<date>/<run_id>/``; nothing is overwritten.
"""
from __future__ import annotations

import csv
import json
import sqlite3
from datetime import date as Date, datetime, timedelta, timezone
from pathlib import Path
from typing import Callable, Optional

from gambling.core.quotes import complete_board, from_capture_csv
from gambling.models.nba import r4_legacy as r4
from gambling.models.nba import r3_legacy as r3
from gambling.models.nba import fullmarket as fm
from gambling.results.espn import nba_history_rows, write_nba_history
from gambling.pipeline.common import (CENTRAL, VALIDATION_STATUS, PipelineError, finish, git_commit, git_dirty, runtime_environment,
                                     new_run_dir, sha)
from gambling.pipeline.common import latest_capture as _latest_capture
from gambling.scoring.sheet import Authority, assemble, mark_new_vs_previous
from gambling.pipeline import nba_board as nb, nba_partial

PIPELINE_ID = "gambling.pipeline.nba/1"
BASE_HISTORY = r4.FIXTURE / "inputs" / "nba_history_through_2026-11-11.csv"
STALE_DAYS = 7  # the frozen scorer's own limit
_sha = sha


def latest_capture(captures: Path, sport: str = "NBA") -> Path:
    return _latest_capture(captures, sport)


def slate_quotes(quotes_csv: Path, slate: str) -> list:
    """All NBA quote sides whose game starts on the slate date (Central), completed to six sides."""
    qs = [q for q in from_capture_csv(quotes_csv, sport="NBA")
          if datetime.fromisoformat(q.start_utc.replace("Z", "+00:00")).astimezone(CENTRAL).date().isoformat() == slate]
    return complete_board(qs)


def _write_rows(path: Path, rows: list[dict], fieldnames: Optional[list] = None) -> None:
    with path.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fieldnames or list(rows[0]), lineterminator="\n", extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)


def _score_r3(r3_release_dir, r3_scorer, quotes_json: Path, history: Path, quotes: list, run_dir: Path):
    """R3 challenger ScoreRows + evidence. Default release: scored when it verifies, else BLOCKED with the
    reason. An explicitly given release directory that fails is an error (the user asked for it)."""
    explicit = Path(r3_release_dir).resolve() != r3.BUNDLED_RELEASE_DIR.resolve()
    try:
        fc = (r3_scorer(quotes_json, history) if r3_scorer
              else r3.run_frozen_scorer(quotes_json, history, r3_release_dir))
        if not fc:
            raise PipelineError("R3 scorer returned no forecasts")
        rows = r3.adapt(fc, quotes)
    except (ValueError, RuntimeError, OSError, PipelineError) as exc:
        if explicit:
            raise
        reason = f"R3_UNAVAILABLE: {type(exc).__name__}: {str(exc)[:300]}"
        return None, r3.blocked(quotes, reason), {"status": "BLOCKED", "reason": reason}
    out = run_dir / "forecasts_r3.csv"
    _write_rows(out, fc)
    return fc, rows, {"status": "SCORED_UNCERTIFIED", "release_id": r3.RELEASE_ID,
                      "release_dir": str(r3_release_dir), "release_manifest_sha256": r3.PINNED_MANIFEST,
                      "forecasts_sha256": _sha(out), "wagering_authorized": False}


FEATURE_FILES = {"R4": "features_r4.csv", "R3": "features_r3.csv"}


def _write_csv(path: Path, rows: list[dict]) -> None:
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def write_feature_snapshots(run_dir: Path, history: Path, r4_forecasts, r3_forecasts, r3_release_dir) -> dict:
    """``features_r4.csv`` / ``features_r3.csv``: each game's model inputs (the frozen core's ``makefeature`` at the
    slate date) and structural predictions, checked against the scorer's own forecasts. Never blocks the sheet."""
    out = {}
    for model, fc, rel in (("R4", r4_forecasts, None), ("R3", r3_forecasts, r3_release_dir)):
        if not fc:
            out[model] = {"status": "NOT_SCORED"}
            continue
        try:
            matchups = sorted({(r["Date"], r["Away"], r["Home"]) for r in fc})
            snap = fm.feature_snapshot(model, history, matchups, release_dir=rel)
            by = {(r["Away"], r["Home"]): r for r in snap}
            worst = max((abs(float(r[k]) - by[(r["Away"], r["Home"])][k]) for r in fc
                         for k in ("Model_Home_Margin", "Predicted_Total", "Structural_Home_Win_P") if r.get(k)),
                        default=0.0)
            path = Path(run_dir) / FEATURE_FILES[model]
            _write_csv(path, snap)
            out[model] = {"status": "MATCHES_SCORER" if worst < 1e-9 else "DIFFERS_FROM_SCORER",
                          "file": path.name, "sha256": _sha(path), "games": len(snap),
                          "features": sum(k.startswith("f_") for k in snap[0]), "max_abs_diff_vs_scorer": worst}
        except Exception as exc:          # the record must never stop the sheet; the failure is recorded instead
            out[model] = {"status": "ERROR", "error": f"{type(exc).__name__}: {exc}"[:300]}
    return out


def reproduce_nba_run(run_dir: Path) -> dict:
    """Re-run the frozen scorers on a run folder's stored inputs and compare with what that run recorded:
    forecasts (R4, R3) row for row and model inputs (features). Writes nothing."""
    from gambling.pipeline import run_archive
    run_dir = Path(run_dir)
    m = json.loads((run_dir / "manifest.json").read_text(encoding="utf-8"))
    slate = m["slate_date"]
    quotes_json = run_dir / "inputs" / f"{slate}_nba_quotes.json"
    hist_file = m["inputs"]["history"].get("file")
    history = run_dir / hist_file if hist_file else sorted((run_dir / "inputs").glob("nba_history_through_*.csv"))[-1]
    report = {"run_dir": str(run_dir), "inputs": {"quotes_json": quotes_json.name, "history": history.name}}
    if _sha(quotes_json) != m["inputs"]["scorer_quotes_json"]["sha256"] or _sha(history) != m["inputs"]["history"]["sha256"]:
        report["inputs"]["status"] = "INPUT_HASH_MISMATCH"
        return report
    report["inputs"]["status"] = "HASHES_MATCH"

    def compare(stored: Path, fresh: list[dict]) -> str:
        # the frozen scorer stamps its own run time; every other value must be identical
        return run_archive.compare_rows(stored, fresh, ignore=("Frozen_UTC",))

    r4_fc = []
    if json.loads(quotes_json.read_text(encoding="utf-8")):
        r4_fc = r4.run_frozen_scorer(quotes_json, history)
        report["R4_forecasts"] = compare(run_dir / "forecasts.csv", r4_fc)
    if m.get("full_market", {}).get("partial_research_sides"):
        cap = run_dir / "inputs" / "capture_quotes.csv"
        if not cap.exists():
            cap = run_dir / "inputs" / "quotes.csv"
        with cap.open(encoding="utf-8", newline="") as f:
            capture = list(csv.DictReader(f))
        excluded = {g[1] for g in json.loads(quotes_json.read_text())} | set(_split_identity_games(
            history, [q["description"] for q in capture]))
        stamp = datetime.fromisoformat(m["started_utc"]).isoformat(timespec="seconds")
        replay = nba_partial.research(capture, slate, history, excluded, stamp,
                                      dict(history=_sha(history), capture=_sha(cap)))
        # CSV writes None as an empty cell. Normalize only that serialization difference.
        report["partial_forecasts"] = compare(run_dir / "partial_research.csv", [
            {k: "" if v is None else v for k, v in row.items()} for row in replay])
    r3_ev = m.get("r3_evidence") or {}
    r3_fc, r3_dir = None, None
    if r3_ev.get("status") not in (None, "DISABLED", "BLOCKED"):
        r3_dir = Path(r3_ev["release_dir"]) if r3_ev.get("release_dir") and Path(r3_ev["release_dir"]).is_dir() \
            else r3.BUNDLED_RELEASE_DIR          # the release itself is pin-verified either way
        r3_fc = r3.run_frozen_scorer(quotes_json, history, r3_dir)
        report["R3_forecasts"] = compare(run_dir / "forecasts_r3.csv", r3_fc)
    for model, fc in (("R4", r4_fc), ("R3", r3_fc)):
        if fc:
            matchups = sorted({(r["Date"], r["Away"], r["Home"]) for r in fc})
            rel = r3_dir if model == "R3" else None
            report[f"{model}_features"] = compare(run_dir / FEATURE_FILES[model],
                                                  fm.feature_snapshot(model, history, matchups, release_dir=rel))
    checks = [v for k, v in report.items() if k.endswith(("_forecasts", "_features"))]
    ok = ("IDENTICAL", "WITHIN_1E-9", "NOT_STORED")
    complete = report.get("partial_forecasts") != "NOT_STORED" and all(v in ok for v in checks)
    report["result"] = "REPRODUCED" if complete and any(v in ok[:2] for v in checks) else "NOT_REPRODUCED"
    report["archive"] = run_archive.verify(run_dir)["status"]
    report["environment_then"] = m.get("environment")
    report["environment_now"] = runtime_environment()
    return report


def run_nba_daily(slate: str, quotes_csv: Path, out_root: Path, scoring_db: Optional[Path],
                  base_history: Path = BASE_HISTORY, allow_new_names: bool = False,
                  scorer: Optional[Callable[[Path, Path], list[dict]]] = None,
                  authority: Optional[Authority] = None, now: Optional[datetime] = None,
                  r3_release_dir: Optional[Path] = r3.BUNDLED_RELEASE_DIR,
                  r3_scorer: Optional[Callable[[Path, Path], list[dict]]] = None,
                  full_market: bool = True, board: Optional[dict] = None,
                  accounts_db: Optional[Path] = None, compare_previous: bool = True,
                  dunks_probabilities: Optional[Path] = None,
                  dunks_page: Optional[Path] = None, dunks_captured_utc: Optional[str] = None, dunks_url: Optional[str] = None,
                  dunks_fetch: bool = False, dunks_fetcher: Optional[Callable] = None,
                  forecastcard_page: Optional[Path] = None, forecastcard_captured_utc: Optional[str] = None,
                  forecastcard_url: Optional[str] = None, forecastcard_fetch: bool = False,
                  forecastcard_fetcher: Optional[Callable] = None,
                  espn_bpi_dir: Optional[Path] = None, espn_bpi_root: Optional[Path] = None,
                  espn_bpi_board_started: Optional[str] = None,
                  bref_fallback: bool = False, bref_getter: Optional[Callable] = None,
                  run_dir: Optional[Path] = None, previous_dir: Optional[Path] = None) -> dict:
    """Run the pipeline for one slate date; return the manifest.

    ``run_dir`` writes into that (new, empty) folder instead of ``daily/NBA/<slate>/<run id>`` (used by the
    one-sheet-per-run wrapper ``nba_run.run_nba_board``); ``previous_dir`` names the run to compare with.

    Defaults: R4 champion + R3 challenger (when its pinned release verifies) + the V3 full-market layer
    (push-aware probabilities on the sheet, ``fullmarket.csv``). ``r3_release_dir=None`` and
    ``full_market=False`` give the original R4-only sheet (archived Nov 12 replay). ``scorer`` / ``r3_scorer``
    are for tests (default: the frozen scorers).

    ``board`` (from ``nba_board.load_board``) supplies a pasted board instead of ``quotes_csv`` (N3). With the full
    market layer on, the run also writes the canonical ``betsheet_run_v1`` rows (N4) and, when ``accounts_db`` is
    given, the cash P&L and open-exposure columns from the separate accounts database (N5).

    N6: ``dunks_probabilities`` attaches documented external pregame probabilities (JSON
    records as in ``nba_fullmarket.apply_baseline_probabilities``; stored and hashed, never authorizing).
    ``dunks_page`` (a D&T games page saved before the board, with ``dunks_captured_utc``) or ``dunks_fetch`` (a
    best-effort fetch at run time) fill D&T moneyline EV from the published win probability
    (``nba_dunks.apply_page``); the page bytes are stored and hashed; failures become row reasons, never a block.
    ``forecastcard_page``/``forecastcard_fetch`` do the same for The Forecast Card (theforecastcard.com), Berg's
    chosen live pregame external baseline (2026-12-25 decision); its own column (``Forecast Card EV``/``Status``)
    never overwrites or relabels D&T, which stays wired for postgame/retrospective comparison only.
    ``espn_bpi_dir`` (a folder written by ``nba_espn_bpi.capture``) or ``espn_bpi_root`` (the captures folder: the
    newest BPI capture covering the slate that finished before this run starts) fill ESPN BPI moneyline EV
    (``nba_espn_bpi.apply_capture``); comparison only, every file hash-checked; problems become row reasons.
    ``bref_fallback`` extends the history from Basketball-Reference monthly schedules when the recorded ESPN finals
    leave it more than the scorer's 7-day limit behind; raw pages are stored and hashed in the run folder.
    """
    started = now or datetime.now(timezone.utc)
    Date.fromisoformat(slate)
    quotes_csv, base_history = Path(quotes_csv), Path(base_history)
    if base_history.resolve() == BASE_HISTORY.resolve() and _sha(base_history) != r4.HISTORY_SHA:
        raise PipelineError("frozen base history hash mismatch")
    if run_dir is None:
        run_id, run_dir = new_run_dir(out_root, "NBA", slate, started)
    else:
        run_dir = Path(run_dir)
        run_id = started.strftime("%Y%m%dT%H%M%SZ")
        run_dir.mkdir(parents=True, exist_ok=False)
        (run_dir / "inputs").mkdir()
    inputs = run_dir / "inputs"

    # 1) quotes (a pasted board is converted after the history step, which supplies the known team names)
    pasted = board is not None and board["source_kind"] == nb.USER_PASTED
    blocked_identity, identity_audit = [], []
    if not pasted:
        quotes_json = r4.quotes_json_from_capture(quotes_csv, slate)
        # bytes, not text mode: Windows would write CRLF and the file would no longer match the frozen hash
        (inputs / f"{slate}_nba_quotes.json").write_bytes(quotes_json.encode("utf-8"))
        quotes = slate_quotes(quotes_csv, slate)
        if not quotes:
            raise PipelineError(f"capture has no NBA games starting on {slate} (Central)")
        slate_games = len(json.loads(quotes_json))

    # 2) history
    through = (Date.fromisoformat(slate) - timedelta(days=1)).isoformat()
    new = {"rows": [], "unknown_teams": [], "duplicates": []}
    if scoring_db:
        con = sqlite3.connect(f"file:{Path(scoring_db)}?mode=ro", uri=True)
        try:
            new = nba_history_rows(con, base_history, through)
        finally:
            con.close()
    if new["unknown_teams"] and not allow_new_names:
        raise PipelineError(f"ESPN finals use team names the history never used: {sorted(new['unknown_teams'])}; "
                            "pass allow_new_names only after review")
    history = inputs / f"nba_history_through_{through}.csv"
    history_sha = write_nba_history(base_history, new["rows"], history)
    with open(history, newline="", encoding="utf-8") as f:
        last = max(r["date"] for r in csv.DictReader(f))
    stale = (Date.fromisoformat(slate) - Date.fromisoformat(last)).days
    history_source = "ESPN_RECORDED_FINALS"
    if stale > STALE_DAYS and bref_fallback:
        from gambling.results import basketball_reference as bref
        try:
            feed, captures = bref.refresh_nba_history(history, through, getter=bref_getter)
        except (bref.ResultsError, OSError, ValueError) as exc:
            raise PipelineError(f"history ends {last} ({stale} days before the slate) and the Basketball-Reference "
                                f"fallback failed: {exc}") from exc
        bref_hist = inputs / f"nba_history_through_{through}_bref.csv"
        history_sha = write_nba_history(history, feed["rows"], bref_hist)
        for cap in captures:
            (inputs / f"basketball_reference_{cap.requested_month}.html").write_bytes(cap.body)
        history = bref_hist
        with open(history, newline="", encoding="utf-8") as f:
            last = max(r["date"] for r in csv.DictReader(f))
        stale = (Date.fromisoformat(slate) - Date.fromisoformat(last)).days
        history_source = f"ESPN_RECORDED_FINALS+BASKETBALL_REFERENCE ({len(feed['rows'])} rows, {len(captures)} pages)"
    if stale > STALE_DAYS:
        raise PipelineError(f"history ends {last}, {stale} days before the slate (scorer limit {STALE_DAYS}); "
                            "run `results fetch --sport NBA` for the missing dates")
    if pasted:
        quotes_csv, quotes_json, quotes, slate_games, blocked_identity, identity_audit = _pasted_board_inputs(
            board, slate, history, inputs)
    else:
        blocked_identity = _split_identity_games(history, sorted({f"{q.away} @ {q.home}" for q in quotes}))
        if blocked_identity:
            games = [g for g in json.loads(quotes_json) if g[1] not in blocked_identity]
            if not games and all(f"{q.away} @ {q.home}" in blocked_identity for q in quotes):
                raise PipelineError(f"every game on the slate is blocked by the split team identity: {blocked_identity}")
            quotes_json = json.dumps(games, indent=2)
            (inputs / f"{slate}_nba_quotes.json").write_bytes(quotes_json.encode("utf-8"))
            slate_games = len(games)

    if not slate_games and not full_market:
        raise PipelineError("Incomplete boards require the full-market research layer")
    # 3) scoring
    forecasts = (scorer or r4.run_frozen_scorer)(inputs / f"{slate}_nba_quotes.json", history) if slate_games else []
    with open(run_dir / "forecasts.csv", "w", newline="", encoding="utf-8") as f:
        if forecasts:
            w = csv.DictWriter(f, fieldnames=list(forecasts[0]), lineterminator="\n")
            w.writeheader()
            w.writerows(forecasts)
    scores = r4.adapt(forecasts, quotes)
    r3_forecasts = None
    if not slate_games:
        scores = [s for s in scores if s.release_id == r4.CHAMPION] + r3.blocked(quotes, "INCOMPLETE_BOARD")
        r3_evidence = {"status": "BLOCKED", "reason": "INCOMPLETE_BOARD"}
    elif r3_release_dir is None:
        # original R4-only sheet: R4.adapt's own R3 placeholders (archived Nov 12 replay text) are kept
        r3_evidence = {"status": "DISABLED", "reason": "R3 scoring disabled for this run"}
    else:
        r3_forecasts, r3_rows, r3_evidence = _score_r3(r3_release_dir, r3_scorer, inputs / f"{slate}_nba_quotes.json",
                                                       history, quotes, run_dir)
        scores = [s for s in scores if s.release_id == r4.CHAMPION] + r3_rows

    # 3a) model inputs: the frozen cores' own per-game features at the slate date (reproduction record)
    features_evidence = write_feature_snapshots(run_dir, history, forecasts, r3_forecasts,
                                                r3_release_dir if r3_forecasts is not None else None)
    if not pasted and Path(quotes_csv).is_file():
        (inputs / "capture_quotes.csv").write_bytes(Path(quotes_csv).read_bytes())

    # 3b) V3 full-market layer: push-aware probabilities + full-market rows (same quotes, history, releases)
    if authority is None and scoring_db:
        authority = Authority.from_sqlite(str(scoring_db))
    full_market_evidence = {"status": "DISABLED"}
    if full_market:
        from gambling.pipeline import nba_fullmarket as fmp
        v3, cfg = fm.load_v3()
        by_id = {q.quote_id: q for q in quotes}
        scores = [fm.push_aware(s, by_id[s.quote_id].market, by_id[s.quote_id].line, v3, cfg) for s in scores]
        with open(quotes_csv, newline="", encoding="utf-8") as f:
            capture_rows = [r for r in csv.DictReader(f) if r["sport"] == "NBA"]
        snap = dict(games=json.loads(quotes_json), forecasts={"R4": forecasts, "R3": r3_forecasts},
                    capture=capture_rows, shas=dict(history=history_sha, capture=_sha(quotes_csv)))
        actual = None
        if accounts_db:
            as_of_min = min(q.quote_as_of_utc for q in quotes if q.quote_as_of_utc)
            actual = fmp.actual_attributable(Path(accounts_db), Path(scoring_db) if scoring_db else None,
                                             settled_through_utc=as_of_min)
            from gambling.pipeline.nba_v1 import load_wager_tickets
            actual["tickets"] = load_wager_tickets(Path(accounts_db))   # actual wager status, not attribution
        verification, note = (("PROVISIONAL", f"user-pasted board ({board['format']}); lines and time user-asserted")
                              if pasted else ("VERIFIED", "native Bovada capture"))
        fm_rows, _ = fmp.build_rows(snap, "A", verification, note, v3, cfg, fm.v27_segments(),
                                    None, actual, started.isoformat(timespec="seconds"), authority)
        excluded = {g[1] for g in snap["games"]} | set(blocked_identity)
        partial = nba_partial.research(capture_rows, slate, history, excluded,
                                       started.isoformat(timespec="seconds"), snap["shas"])
        if not slate_games and not partial:
            raise PipelineError("NO_PRICED_GAME: no complete pregame pair with verified start and team identity")
        if partial:
            _write_rows(run_dir / "partial_research.csv", partial)
        fm_rows.extend(partial)
        external = {}
        for name, path, apply in (("dunks_threes", dunks_probabilities, fmp.apply_dunks_probabilities),):
            if path is not None:
                raw = Path(path).read_bytes()
                (inputs / f"{name}_probabilities.json").write_bytes(raw)
                try:
                    matched = apply(fm_rows, json.loads(raw))
                except (ValueError, KeyError) as exc:
                    raise PipelineError(f"{name} probabilities: {exc}") from exc
                external[name] = {"sha256": _sha(inputs / f"{name}_probabilities.json"), "rows_matched": matched,
                                  "status": "SUPPLIED_UNCERTIFIED (comparison only; never authorizes)"}
        if dunks_page is not None or dunks_fetch:
            from gambling.pipeline import nba_dunks
            if dunks_page is not None:
                if not dunks_captured_utc:
                    raise PipelineError("--dunks-page needs --dunks-captured-at (UTC time the page was saved)")
                page = nba_dunks.load_page(Path(dunks_page).read_bytes(), dunks_captured_utc,
                                           dunks_url or nba_dunks.PAGE_URL.format(date=slate), http_status=200)
            else:
                page = (dunks_fetcher or nba_dunks.fetch_page)(slate)
            (inputs / "dunks_threes_page.html").write_bytes(page["bytes"])
            events = {q.event_id: (q.away, q.home, q.start_utc) for q in quotes}
            counts = nba_dunks.apply_page(fm_rows, page, events)
            external["dunks_threes_page"] = {
                "url": page["url"], "captured_utc": page["captured_utc"], "http_status": page["http_status"],
                "sha256": page["sha256"], "error": page["error"], "games_parsed": len(page["games"]),
                "rows": counts["rows"], "rows_with_dt_ev": counts["valid"], "by_reason": counts["by_reason"],
                "status": "SUPPLIED_UNCERTIFIED (comparison only; never authorizes)"}
        from gambling.pipeline import nba_forecastcard
        page = None
        if forecastcard_page is not None or forecastcard_fetch:
            if forecastcard_page is not None:
                if not forecastcard_captured_utc:
                    raise PipelineError("--forecastcard-page needs --forecastcard-captured-at (UTC time the page was saved)")
                page = nba_forecastcard.load_page(Path(forecastcard_page).read_bytes(), forecastcard_captured_utc,
                                                  forecastcard_url or nba_forecastcard.PAGE_URL.format(date=slate),
                                                  http_status=200)
            else:
                page = (forecastcard_fetcher or nba_forecastcard.fetch_page)(slate)
        else:
            page = nba_forecastcard.recent_snapshot(out_root, slate, started)
        if page is not None:
            (inputs / "forecastcard_page.html").write_bytes(page["bytes"])
            events = {q.event_id: (q.away, q.home, q.start_utc) for q in quotes}
            counts = nba_forecastcard.apply_page(fm_rows, page, events)
            external["forecastcard_page"] = {
                "url": page["url"], "captured_utc": page["captured_utc"], "http_status": page["http_status"],
                "sha256": page["sha256"], "error": page["error"], "games_parsed": len(page["games"]),
                "rows": counts["rows"], "rows_with_ev": counts["valid"], "by_reason": counts["by_reason"],
                "status": "SUPPLIED_UNCERTIFIED (comparison only; never authorizes)"}
        if espn_bpi_dir is not None or espn_bpi_root is not None:
            from gambling.pipeline import nba_espn_bpi
            bpi_dir = Path(espn_bpi_dir) if espn_bpi_dir is not None else \
                nba_espn_bpi.latest_capture(espn_bpi_root, slate, started)
            bpi = None              # none found: every row says "no ESPN BPI capture taken before this run"
            if bpi_dir is not None:
                try:
                    bpi = nba_espn_bpi.load_capture(bpi_dir)
                except (OSError, ValueError, KeyError) as exc:   # never blocks the sheet; every row says why
                    bpi = dict(folder=str(bpi_dir), capture_sha256=None, started_utc=None, finished_utc=None,
                               games=[], errors=[f"UNREADABLE: {type(exc).__name__}: {exc}"],
                               error=f"UNREADABLE: {exc}")
            board_start = espn_bpi_board_started or (
                None if pasted else nba_espn_bpi.board_started(Path(quotes_csv).parent))
            bpi_counts = nba_espn_bpi.apply_capture(fm_rows, bpi, {q.event_id: (q.away, q.home, q.start_utc)
                                                                   for q in quotes}, board_start)
            if bpi is not None:
                external["espn_bpi"] = {
                    "capture": str(bpi_dir), "capture_json_sha256": bpi["capture_sha256"],
                    "started_utc": bpi["started_utc"], "finished_utc": bpi["finished_utc"],
                    "games_parsed": len(bpi["games"]), "errors": bpi["errors"],
                    "rows": bpi_counts["rows"], "rows_with_bpi_ev": bpi_counts["valid"],
                    "by_reason": bpi_counts["by_reason"], "status": nba_espn_bpi.STATUS_LABEL,
                    "chronology_reference": (
                        {"board_request_started_utc": board_start,
                         "source": str(Path(quotes_csv).parent / "manifest.json")} if board_start else
                        {"quote_as_of_utc": "per row (no board request time for this board)"})}
                dest = inputs / "espn_bpi"       # the files the EV came from, inside the sealed run folder
                dest.mkdir()
                for f in sorted(Path(bpi_dir).iterdir()) if Path(bpi_dir).is_dir() else []:
                    if f.is_file():
                        (dest / f.name).write_bytes(f.read_bytes())
        fmp.mark_groups(fm_rows)
        fmp.attach_windows(fm_rows, actual)
        _write_rows(run_dir / "fullmarket.csv", fm_rows, fmp.delivery_columns(fm_rows))
        full_market_evidence = {"status": "SCORED", "release_id": fm.V3_RELEASE_ID, "label": fm.V3_LABEL,
                                "code_sha256": fm.V3_CODE_SHA, "config_sha256": fm.V3_CONFIG_SHA,
                                "push_source": fm.PUSH_SOURCE, "rows": len(fm_rows), "partial_research_sides": len(partial),
                                "fullmarket_csv_sha256": _sha(run_dir / "fullmarket.csv")}

    # 4) sheet
    rows = assemble(quotes, scores, authority, releases=list(r4.RELEASES))
    paired_keys = {(p["Event ID"], p["Market"], p["Side"], p["Release ID"]) for p in partial} if full_market else set()
    for r in rows:
        if (r["event_id"], r["market"], r["side"], r["model_release_id"]) in paired_keys:
            r["status_reason"] = "PARTIAL_BOARD_RESEARCH_ONLY"
        if f"{r['away']} @ {r['home']}" in blocked_identity:
            r["status_reason"] = SPLIT_IDENTITY_REASON
    previous = (_load_previous(previous_dir) if previous_dir else _previous_run(out_root, slate, run_id)) \
        if compare_previous else None
    rows = mark_new_vs_previous(rows, _remap_previous(previous, rows) if previous else None)
    as_of = sorted({q.quote_as_of_utc for q in quotes if q.quote_as_of_utc})
    manifest = {
        "pipeline": PIPELINE_ID, "validation_status": VALIDATION_STATUS, "sport": "NBA", "slate_date": slate,
        "run_id": run_id, "started_utc": started.isoformat(), "code_commit": git_commit(),
        "code_uncommitted_changes": git_dirty(), "environment": runtime_environment(),
        "releases": {"champion": r4.CHAMPION, "challenger": r4.CHALLENGER, "scorer_label": r4.SCORER_LABEL,
                     "scorer_verifies": "legacy_models/nba_r4/RELEASE_HASHES.json"},
        "r3_evidence": r3_evidence,
        "full_market": full_market_evidence,
        "ev_convention": ("ev = unconditional push-aware where a push probability is known (half-point lines; integer "
                          "lines via the frozen V3 push table); p_win_given_decisive and legacy_ev (frozen scorer, "
                          "conditional on a decisive result) kept beside it") if full_market else
                         "ev per scorer probability basis; integer lines CONDITIONAL_DECISIVE",
        "authority_source": str(scoring_db) if authority is not None and scoring_db else
        ("injected" if authority is not None else "NONE (no registry: sheet statuses cannot be production)"),
        "inputs": {
            "capture_quotes_csv": {"path": str(quotes_csv), "sha256": _sha(quotes_csv),
                                   "quote_as_of_utc_min": as_of[0] if as_of else None,
                                   "quote_as_of_utc_max": as_of[-1] if as_of else None},
            "scorer_quotes_json": {"sha256": _sha(inputs / f"{slate}_nba_quotes.json"), "games": slate_games},
            "history": {"file": f"inputs/{history.name}", "base": str(base_history),
                        "base_sha256": _sha(base_history), "sha256": history_sha,
                        "espn_rows_added": len(new["rows"]), "last_date": last, "days_before_slate": stale,
                        "duplicates_skipped": len(new["duplicates"]), "new_team_names": sorted(new["unknown_teams"])},
        },
        "model_inputs": features_evidence,
        "outputs": {"forecasts_sha256": _sha(run_dir / "forecasts.csv"),
                    "games_quoted": len({q.event_id for q in quotes}), "games_scored": slate_games},
    }
    manifest["inputs"]["board"] = _board_evidence(board, quotes_csv, blocked_identity, identity_audit)
    manifest["inputs"]["history"]["source"] = history_source
    if full_market:
        manifest["inputs"]["external_baselines"] = external or "NONE_SUPPLIED"
    manifest["previous_run"] = str(previous["run_dir"]) if previous else None
    if full_market:
        from gambling.pipeline.nba_v1 import latest_retro_report, previous_positive_view, write_v1
        retro = latest_retro_report(out_root) if accounts_db else None
        manifest["outputs"]["v1"] = write_v1(run_dir, rows, fm_rows, board=manifest["inputs"]["board"],
                                             run_id=run_id, actual=actual, retro=retro,
                                             previous_positive=previous_positive_view(
                                                 previous["run_dir"] if previous else None))
        manifest["retro_attribution_report"] = retro.get("report") if retro else None
        if actual is not None:
            manifest["accounts"] = {"run_id": actual["run_id"], "attribution_status": actual["attribution_status"],
                                    "nba_placements_through": actual["coverage_last_placed_utc"],
                                    "exposure": actual.get("exposure")}
    from gambling.pipeline import run_archive
    manifest["archive_context"] = run_archive.write_context(
        run_dir, rows=rows, actual=actual if full_market else None,
        retro=retro if full_market else None, previous_run_dir=Path(previous["run_dir"]) if previous else None)
    manifest["run_validation"] = {
        "frozen_release_hashes": "VERIFIED_BY_SCORER (nba.py checks RELEASE_HASHES.json before scoring)",
        "history_days_before_slate": stale,
        "quote_source": manifest["inputs"]["board"]["source_kind"],
        "quote_freshness": manifest["inputs"]["board"]["quote_freshness"],
        "v1_contract": ("CLEAN" if full_market else "NOT_WRITTEN (--no-full-market)"),
        "dual_run": "PENDING_N7 (three slates against the current reference sheet)",
    }
    if full_market and actual is not None:
        from gambling.pipeline.nba_v1 import window_fields
        # The core has native rows only. Never attach a research cohort to a native pass.
        rows = [{**r, **window_fields(r, actual)} for r in rows]
    out = finish(run_dir, rows, manifest, now)
    out["archive_sha256"] = run_archive.seal(run_dir, now)     # last: every file of the run, hashed
    if accounts_db:     # cash history freshness + reconciliation receipt, outside the sealed folder; never fatal
        from gambling.accounts.freshness import record_run
        out["cash_receipt"] = record_run("NBA", slate_date=slate, run_id=run_id, accounts_db=Path(accounts_db),
                                         data_dir=out_root, run_dir=run_dir,
                                         archive_sha256=out["archive_sha256"]).get("freshness_status")
    return out


# ------------------------------------------------------------------ N3/N4 helpers
CLIPPERS = {"LA Clippers", "Los Angeles Clippers"}
SPLIT_IDENTITY_REASON = ("BLOCKED_SPLIT_TEAM_IDENTITY: the history holds both Clippers spellings, so the frozen scorer "
                         "would rate one spelling on a truncated record (open research decision; not scored)")


def _split_identity_games(history: Path, games: list[str]) -> list[str]:
    """Games involving the Clippers while the history uses both spellings (same rule for captures and pastes).

    N7 dual run (Nov 23 board): with the split history the frozen scorer rated "Los Angeles Clippers" on games through
    Nov 8 only and produced an app-only Spread B on the Clippers game; ChatGPT's merged history did not.
    """
    with open(history, newline="", encoding="utf-8") as f:
        known = {r[k] for r in csv.DictReader(f) for k in ("away", "home")}
    if not CLIPPERS <= known:
        return []
    return sorted(g for g in games if CLIPPERS & set(g.split(" @ ")))


def _pasted_board_inputs(board: dict, slate: str, history: Path, inputs: Path):
    """Convert a pasted board to the capture layout used by every later step; return the scorer inputs."""
    from gambling.pipeline import nba_runtime as rt
    raw = Path(board["raw_path"])
    (inputs / ("board_supplied" + raw.suffix.lower())).write_bytes(raw.read_bytes())
    with open(history, newline="", encoding="utf-8") as f:
        known = {r[k] for r in csv.DictReader(f) for k in ("away", "home")}
    cap = [dict(r) for r in board["rows"]]
    blocked = _split_identity_games(history, sorted({r["description"] for r in cap}))
    scorable = [r for r in cap if r["description"] not in blocked]   # blocked games stay on the sheet, unscored
    if not scorable:
        raise PipelineError(f"no scorable games on the pasted board (blocked: {blocked})")
    games = nb.games_from_capture_rows(scorable, slate)
    try:
        audit = rt.normalize_team_identity(games, scorable, known)
    except rt.RuntimeInputError as exc:
        raise PipelineError(f"board: {exc}") from None
    quotes_csv = inputs / "quotes.csv"
    nb.write_capture(cap, quotes_csv)
    quotes_json = json.dumps(games, indent=2)
    (inputs / f"{slate}_nba_quotes.json").write_bytes(quotes_json.encode("utf-8"))
    quotes = complete_board(from_capture_csv(quotes_csv, sport="NBA"))
    return quotes_csv, quotes_json, quotes, len(games), blocked, audit


def _board_evidence(board: Optional[dict], quotes_csv: Path, blocked: list, audit: list) -> dict:
    if board is None or board["source_kind"] == nb.PUBLIC_FEED_CAPTURE:
        return {"source_kind": nb.PUBLIC_FEED_CAPTURE, "format": "capture_csv", "raw_sha256": _sha(quotes_csv),
                "quote_freshness": nb.FRESH_CAPTURE, "start_sources": "BOVADA_CAPTURE", "unknown_start_games": [],
                "blocked_identity_games": blocked}
    return {"source_kind": board["source_kind"], "format": board["format"], "raw_name": Path(board["raw_path"]).name,
            "raw_sha256": board["raw_sha256"], "as_of_utc_user_asserted": board["as_of_utc"],
            "quote_freshness": board["freshness"], "start_sources": board["start_sources"],
            "unknown_start_games": board["unknown_start_games"], "blocked_identity_games": blocked,
            "team_identity_corrections": audit}


def _previous_run(out_root: Path, slate: str, run_id: str) -> Optional[dict]:
    """Latest earlier run for the same slate with a sheet (same-day refresh comparison)."""
    base = Path(out_root) / "daily" / "NBA" / slate
    earlier = sorted(p for p in base.iterdir() if p.is_dir() and p.name < run_id and (p / "betsheet.csv").is_file()) \
        if base.is_dir() else []
    if not earlier:
        return None
    with open(earlier[-1] / "betsheet.csv", newline="", encoding="utf-8") as f:
        return {"run_dir": earlier[-1], "rows": list(csv.DictReader(f))}


def _load_previous(run_dir: Path) -> Optional[dict]:
    run_dir = Path(run_dir)
    if not (run_dir / "betsheet.csv").is_file():
        return None
    with open(run_dir / "betsheet.csv", newline="", encoding="utf-8") as f:
        return {"run_dir": run_dir, "rows": list(csv.DictReader(f))}


def _remap_previous(previous: dict, rows: list[dict]) -> list[dict]:
    """Match the previous sheet by game identity, so a pasted and a captured board of one slate compare."""
    ev = {(r["away"], r["home"]): str(r["event_id"]) for r in rows}
    return [{**p, "event_id": ev.get((p["away"], p["home"]), p["event_id"])} for p in previous["rows"]]
