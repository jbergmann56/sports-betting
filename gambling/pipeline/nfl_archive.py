"""NFL run archive (F8 part 2): what a sealed week run stores, how it is reproduced, and backfill of older runs.

The seal, the context files and ``verify`` are the shared :mod:`gambling.pipeline.run_archive`. NFL adds:

* ``features_<cutoff>.csv`` (team features) and ``model_inputs_<cutoff>.csv`` (per-contract inputs), written by the
  frozen scorer itself, once per feature cutoff;
* ``inputs/nfelo_games.csv`` + ``inputs/nfelo_source.json`` when the nfelo comparison baseline was used.

``reproduce_nfl_run`` re-runs the frozen week scorer on the stored inputs in a temporary folder and compares the scorer
sheets, the features and the probability, EV, Full Kelly and tier on the bet sheet; then the whole bet-sheet contract
(:mod:`gambling.pipeline.nfl_semantic`, authority rebuilt from the run's own archive) and the CSV/JSON/XLSX views.
``certification`` needs the INTACT seal and all of it. It writes nothing to the run.
NFL bet status is not linked per contract, so no ticket list is part of an NFL run's accounts context.
"""
from __future__ import annotations

import csv
import hashlib
import json
import tempfile
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional

from gambling.core.quotes import from_capture_csv
from gambling.models.base import UNSCORED, ScoreRow
from gambling.models.nfl import live
from gambling.models.nfl.rev2_legacy import adapt_dual_sheet
from gambling.pipeline import nfl_semantic, run_archive
from gambling.pipeline.common import runtime_environment, sha
from gambling.scoring.sheet import assemble

SCORER_FILES = {"features": "team_features.csv", "model_inputs": "both_side_inputs.csv"}
SHEET_VALUES = ("quote_id", "model_release_id", "original_tier", "p_win", "ev", "full_kelly")
NFELO_FILES = ("nfelo_games.csv", "nfelo_source.json")


def sheet_name(cutoff: str) -> str:
    return "dual_model_bet_sheet" + ("" if cutoff == live.CUTOFF_SLATE else "_" + cutoff.lower()) + ".csv"


def feature_name(kind: str, cutoff: str) -> str:
    return f"{kind}_{cutoff.lower()}.csv"


def store_features(run_dir: Path, scoring_dirs: dict) -> dict:
    """Copy the scorer's own feature files to the run folder (never over an existing file); {file: sha256}."""
    out = {}
    for cutoff, scoring in scoring_dirs.items():
        for kind, src in SCORER_FILES.items():
            dest = Path(run_dir) / feature_name(kind, cutoff)
            if not dest.exists():
                dest.write_bytes((Path(scoring) / src).read_bytes())
            out[dest.name] = sha(dest)
    return out


def store_nfelo(run_dir: Path, source: dict, csv_path: Optional[Path] = None) -> dict:
    """Copy the nfelo file the run read into ``inputs/``, only if its hash is the recorded one."""
    path = Path(csv_path or source.get("path") or "")
    if not path.is_file() or sha(path) != source.get("sha256"):
        return {"status": "NOT_STORED: the recorded nfelo file is not on disk with the recorded hash"}
    inputs = Path(run_dir) / "inputs"
    for name, data in ((NFELO_FILES[0], path.read_bytes()),
                       (NFELO_FILES[1], json.dumps(source, indent=2, sort_keys=True).encode("utf-8"))):
        if not (inputs / name).exists():
            (inputs / name).write_bytes(data)
    return {"status": "STORED", "file": f"inputs/{NFELO_FILES[0]}", "sha256": source["sha256"]}


def _rows(path: Path) -> list[dict]:
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def _input_mismatches(run_dir: Path, m: dict) -> list[str]:
    inputs = run_dir / "inputs"
    want = {"board.json": m["inputs"]["board_json"]["sha256"], "games_snapshot.csv": m["inputs"]["schedule"]["sha256"]}
    raw = sorted(inputs.glob("board_raw.*"))
    want[raw[0].name if raw else "board_raw"] = m["inputs"]["capture_quotes_csv"]["sha256"]
    nfelo = m["inputs"].get("nfelo")
    if isinstance(nfelo, dict) and (inputs / NFELO_FILES[0]).is_file():
        want[NFELO_FILES[0]] = nfelo["sha256"]
    return [n for n, h in want.items() if not (inputs / n).is_file() or sha(inputs / n) != h]


def _legacy(m: dict) -> bool:
    """Only pre-v4 archives use the original moneyline basis and Week 10 labels."""
    from gambling.pipeline.nfl import PIPELINE_ID
    version = m["pipeline"]
    if version in (PIPELINE_ID, "gambling.pipeline.nfl/4"):   # nfl/5 adds account and display columns only
        return False
    if version in ("gambling.pipeline.nfl/1", "gambling.pipeline.nfl/2", "gambling.pipeline.nfl/3"):
        return True
    raise ValueError(f"unsupported NFL pipeline version: {version}")


def rescore(run_dir: Path, m: dict, work: Path) -> dict:
    """Run the frozen week scorer on the stored inputs, once per recorded feature cutoff, inside ``work``."""
    inputs = Path(run_dir) / "inputs"
    wi = live.week_inputs(live.read_games(inputs / "games_snapshot.csv"), m["week"])
    return {cut: live.run_week_scorer(Path(work) / cut.lower(), inputs / "board.json", inputs / "games_snapshot.csv",
                                      m["week"], wi["cutoff"], wi["prev_games"], feature_cutoff=cut,
                                      legacy_replay=_legacy(m))
            for cut in m["releases"]["runs"]}


def _sha(path: Path) -> str:
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def _sibling_rows(run_dir: Path, names: tuple) -> Optional[list[dict]]:
    """The previous run's recorded file (sibling folder named in inputs/context/previous_run.json), if present."""
    ctx = run_dir / "inputs" / "context" / "previous_run.json"
    d = json.loads(ctx.read_text(encoding="utf-8")) if ctx.is_file() else {}
    ref = d.get("run_dir") or d.get("run_id")       # original context, or the model-only view's run id
    if not ref:
        return None
    prev = run_dir.parent / str(ref).replace("\\", "/").rstrip("/").split("/")[-1]
    for n in names:
        if (prev / n).is_file():
            return _rows(prev / n)
    raise FileNotFoundError(f"previous run {prev.name} has none of {names}")


def rebuild_v1_model_only(run_dir: Path, m: dict, fresh_core: list[dict]) -> list[dict]:
    """The 93 model-only fields of the NFL v1 record rebuilt from the fresh core rows through the pipeline's own v1
    writer (nfelo baseline from the stored nfelo file, signal status from the previous run's record, no account
    context). PR #79 verification: database-only proof must cover the v1 record, not only the core sheet."""
    from gambling.models.nfl import nfelo as nf
    from gambling.modeldata.nfl_exchange import MODEL_ONLY_V1_COLUMNS
    from gambling.pipeline.nfl import (CHALLENGER, CHALLENGER_SLATE, CHAMPION, CHAMPION_SLATE, _nfelo_baseline)
    from gambling.pipeline.nfl_v1 import _chrono, build_v1
    from gambling.scoring.sheet import mark_new_vs_previous
    run_dir = Path(run_dir)
    quotes = live.coded(from_capture_csv(run_dir / "inputs" / "board_capture.csv", sport="NFL"))
    nfelo = None
    if (run_dir / "inputs" / "nfelo_games.csv").is_file():
        src = run_dir / "inputs" / "nfelo_source.json"
        nfelo = nf.load(run_dir / "inputs" / "nfelo_games.csv", src if src.is_file() else None)
    raw = sorted((run_dir / "inputs").glob("board_raw.*"))
    board = dict(m["inputs"]["board"], raw_sha256=_sha(raw[0]) if raw else None)
    core = mark_new_vs_previous([dict(r) for r in fresh_core], _sibling_rows(run_dir, ("betsheet.csv",)))
    prev_v1 = _sibling_rows(run_dir, ("betsheet_v1.csv", "betsheet_v1_model_only.csv"))
    built = sorted(build_v1(core, board=board, run_id=m["run_id"], week=m["week"],
                            slate_boundary=m["inputs"]["schedule"].get("slate_boundary"),
                            pairs={CHAMPION_SLATE: CHAMPION, CHALLENGER_SLATE: CHALLENGER},
                            slate_releases={CHAMPION_SLATE, CHALLENGER_SLATE}, actual=None, retro=None,
                            baseline=_nfelo_baseline(nfelo, quotes, m["week"]), previous=prev_v1), key=_chrono)
    if _legacy(m):
        # v1-v3 left contract_id empty and did not classify research-only EV as a qualification.
        for row in built:
            row["contract_id"] = None
            if row["status"] == "RESEARCH_POSITIVE_EV":
                row["nfl_qualification"] = "Pass"
    return [{k: r.get(k) for k in MODEL_ONLY_V1_COLUMNS} for r in built]


def _sheet_values(run_dir: Path, m: dict, results: dict, authority=None) -> list[dict]:
    """The model values of every bet-sheet row, rebuilt from fresh scorer output through the pipeline's own adapter."""
    from gambling.pipeline.nfl import RUN_MAPPINGS, SHEET_RELEASES
    quotes = live.coded(from_capture_csv(run_dir / "inputs" / "board_capture.csv", sport="NFL"))
    out_of_play = set(m["inputs"]["board"].get("excluded_reasons") or m["inputs"]["board"].get("excluded_started") or ()) \
        | set(m["inputs"]["board_json"]["skipped_events"])
    scored = [q for q in quotes if q.event_id not in out_of_play]
    scores = []
    for cut, res in results.items():
        scores += adapt_dual_sheet(res["rows"], scored, m["started_utc"],
                                   res["metadata"].get("adjusted_reason") or "", mapping=RUN_MAPPINGS[cut],
                                   legacy_replay=_legacy(m))
    from gambling.pipeline.nfl import STARTED_REASON
    reasons = m["inputs"]["board"].get("excluded_reasons") or \
        {e: STARTED_REASON for e in m["inputs"]["board"].get("excluded_started") or ()}
    skipped = set(m["inputs"]["board_json"]["skipped_events"])
    # the recorded run's own reason per out-of-play game (semantic parity compares status_reason too)
    scores += [ScoreRow(rel, q.quote_id, UNSCORED, reason=reasons.get(q.event_id) or (
                   "INCOMPLETE_OR_NOT_PREGAME_BOARD: scorer needs six OFFERED_PREGAME sides" if q.event_id in skipped
                   else "not scored in the recorded run"))
               for q in quotes if q.event_id in out_of_play for rel in SHEET_RELEASES]
    return assemble(quotes, scores, authority, releases=list(SHEET_RELEASES))


def _keyed(rows: list[dict], fields=SHEET_VALUES) -> list[dict]:
    return sorted(({k: "" if r.get(k) is None else r[k] for k in fields} for r in rows),
                  key=lambda r: (str(r["quote_id"]), str(r["model_release_id"])))


def reproduce_nfl_run(run_dir: Path) -> dict:
    """Re-score a stored NFL run from its own inputs and compare with what it recorded. Writes nothing to the run."""
    run_dir = Path(run_dir)
    m = json.loads((run_dir / "manifest.json").read_text(encoding="utf-8"))
    report: dict = {"run_dir": str(run_dir), "sport": "NFL", "week": m["week"]}
    report["archive"] = run_archive.verify(run_dir)["status"]
    bad = _input_mismatches(run_dir, m)
    report["inputs"] = {"status": "INPUT_HASH_MISMATCH" if bad else "HASHES_MATCH", "mismatched": bad}
    if bad:
        report["result"] = "NOT_REPRODUCED"
        report["certification"] = nfl_semantic.certification(report, run_dir)
        return report
    checks = {}
    with tempfile.TemporaryDirectory() as tmp:
        results = rescore(run_dir, m, Path(tmp))
        for cut, res in results.items():
            recorded = m["releases"]["runs"][cut]
            checks[f"{cut}_driver"] = "IDENTICAL" if res["driver_sha256"] == recorded["driver_sha256"] else \
                "DIFFERENT (driver text)"
            checks[f"{cut}_scorer_sheet"] = run_archive.compare_rows(run_dir / sheet_name(cut), res["rows"])
            for kind, src in SCORER_FILES.items():
                checks[f"{cut}_{kind}"] = run_archive.compare_rows(
                    run_dir / feature_name(kind, cut), _rows(Path(tmp) / cut.lower() / "scoring" / src))
        fields = SHEET_VALUES
        if not _legacy(m):
            fields += ("model_status", "action_class", "model_action", "p_loss", "p_push", "p_win_given_decisive", "probability_basis", "ev_basis",
                       "push_probability_status", "full_kelly_basis", "adjusted_kelly",
                       "derived_probability_basis", "derived_p_win_given_decisive")
        fresh = _sheet_values(run_dir, m, results)
        checks["bet_sheet_values"] = run_archive.compare_rows(
            _keyed(_rows(run_dir / "betsheet.csv"), fields), _keyed(fresh, fields))
        if not _legacy(m):
            from gambling.pipeline.nfl_v1 import contract_id
            keys = ("quote_id", "model_release_id", "contract_id")
            expected = [dict(r, contract_id=contract_id(r)) for r in fresh]
            v1 = run_dir / "betsheet_v1.csv"
            if not v1.is_file():
                v1 = run_dir / "betsheet_v1_model_only.csv"
            checks["contract_ids"] = (run_archive.compare_rows(_keyed(_rows(v1), keys), _keyed(expected, keys))
                                      if v1.is_file() else "NOT_STORED")
        recorded = _rows(run_dir / "betsheet.csv")
        authority, report["authority_source"] = nfl_semantic.archived_authority(run_dir, recorded)
        fresh_core = _sheet_values(run_dir, m, results, authority) if authority is not None else None
        report["semantic"] = nfl_semantic.compare_semantic(recorded, fresh_core) if fresh_core is not None else \
            {"status": "BLOCKED", "reason": report["authority_source"]}
        v1_name = next((n for n in ("betsheet_v1.csv", "betsheet_v1_model_only.csv") if (run_dir / n).is_file()), None)
        if fresh_core is None or v1_name is None:
            report["v1_model_only"] = {"status": "NOT_CHECKED", "reason": "no authority" if v1_name else "no v1 record"}
        else:
            from gambling.modeldata.nfl_exchange import MODEL_ONLY_V1_COLUMNS
            try:
                report["v1_model_only"] = nfl_semantic.compare_semantic(
                    [{k: r.get(k) for k in MODEL_ONLY_V1_COLUMNS} for r in _rows(run_dir / v1_name)],
                    rebuild_v1_model_only(run_dir, m, fresh_core), fields=MODEL_ONLY_V1_COLUMNS)
            except (FileNotFoundError, ValueError, KeyError) as exc:
                report["v1_model_only"] = {"status": "BLOCKED", "reason": f"{type(exc).__name__}: {exc}"}
    report["views"] = nfl_semantic.view_conservation(run_dir)
    if (run_dir / "betsheet.csv").is_file():
        report["previous"] = nfl_semantic.previous_run_check(run_dir, _rows(run_dir / "betsheet.csv"))
    report["checks"] = checks
    # runs made before this archive have no stored features; the scorer sheets and the bet sheet must always match
    ok = all(v in ("IDENTICAL", "WITHIN_1E-9") or (v == "NOT_STORED" and k.endswith(tuple(SCORER_FILES)))
             for k, v in checks.items())
    report["result"] = "REPRODUCED" if ok else "NOT_REPRODUCED"
    report["environment_then"] = m.get("environment")
    report["environment_now"] = runtime_environment()
    report["certification"] = nfl_semantic.certification(report, run_dir)
    return report


def _find_nfelo(data_dir: Path, want: str) -> Optional[Path]:
    return next((p for p in sorted((Path(data_dir) / "nfl" / "nfelo").glob("*/nfelo_games.csv")) if sha(p) == want), None)


def backfill_nfl_run(run_dir: Path, data_dir: Path, now: Optional[datetime] = None) -> dict:
    """Add the archive files an earlier NFL run lacks, then seal it. Never overwrites a file the run wrote.

    The run must reproduce first: features are the scorer's own output on the stored inputs, so they are only added
    when that output matches the recorded sheets."""
    run_dir, data_dir = Path(run_dir), Path(data_dir)
    if (run_dir / run_archive.ARCHIVE_INDEX).is_file():
        return {"run_dir": str(run_dir), "status": "ALREADY_SEALED"}
    m = json.loads((run_dir / "manifest.json").read_text(encoding="utf-8"))
    if not m.get("pipeline", "").startswith("gambling.pipeline.nfl/") or "runs" not in m.get("releases", {}):
        return {"run_dir": str(run_dir), "status": "SKIPPED_NOT_A_WEEK_SCORER_RUN"}
    check = reproduce_nfl_run(run_dir)
    if check["result"] != "REPRODUCED":
        return {"run_dir": str(run_dir), "status": "ERROR", "error": "the run does not reproduce; not sealed",
                "inputs": check["inputs"], "checks": check.get("checks")}
    note: dict = {"backfilled_utc": (now or datetime.now(timezone.utc)).isoformat(), "added": {}, "not_recoverable": [],
                  "reproduced_before_sealing": check["checks"], "environment": check["environment_now"]}
    with tempfile.TemporaryDirectory() as tmp:
        results = rescore(run_dir, m, Path(tmp))
        note["added"]["features"] = store_features(run_dir, {c: Path(tmp) / c.lower() / "scoring" for c in results})
    nfelo = m["inputs"].get("nfelo")
    if isinstance(nfelo, dict):
        note["added"]["nfelo"] = store_nfelo(run_dir, nfelo, _find_nfelo(data_dir, nfelo.get("sha256")))
        if note["added"]["nfelo"]["status"] != "STORED":
            note["not_recoverable"].append("nfelo file: no copy with the recorded hash on disk")
    if not (run_dir / run_archive.CONTEXT).exists():
        acc = m.get("accounts")
        if not acc:
            note["not_recoverable"].append("accounts context: the run did not join the accounts database")
        prev = None
        if m.get("previous_run"):
            cand = run_dir.parent / Path(str(m["previous_run"]).replace("\\", "/")).name
            prev = cand if cand.is_dir() else None
        note["added"]["context"] = run_archive.write_context(
            run_dir, rows=_rows(run_dir / "betsheet.csv"),
            actual={**acc, "source": "BACKFILL: manifest accounts block"} if acc else None, retro=None,
            previous_run_dir=prev)
    (run_dir / "backfill.json").write_bytes(json.dumps(note, indent=2, sort_keys=True).encode("utf-8"))
    return {"run_dir": str(run_dir), "status": "BACKFILLED", "archive_sha256": run_archive.seal(run_dir, now),
            "not_recoverable": note["not_recoverable"]}


__all__ = ["backfill_nfl_run", "feature_name", "reproduce_nfl_run", "rescore", "sheet_name", "store_features",
           "store_nfelo"]
