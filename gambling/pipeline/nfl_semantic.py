"""Semantic parity of a recorded NFL bet sheet with a fresh rebuild (PR #73 release-lineage record, section 3).

``reproduce_nfl_run`` used to compare six fields of the bet sheet (quote, release, tier, p_win, EV, Full Kelly). That
let a changed P(win | decisive), probability basis, push state, authority, action/status, EV or Kelly basis, line or
price through. This module compares the whole canonical contract row by row:

* categorical fields must be identical strings (blank and ``None`` are the same: both mean "no value"; booleans are
  compared case-insensitively because the run writer and spreadsheet round trips spell them TRUE/True);
* numeric values (the contract's numeric fields, and any other field whose two values are both finite numbers, such
  as the scorer's ``model_signal`` margin) agree within 1e-9 (numpy builds differ in the last digits), never through
  NaN; a number never equals a non-number;
* the row inventory (quote_id x release) must match before any field is compared: a missing, extra or duplicated
  row is a failure on its own;
* the authority stamped on each row is rebuilt from the run's archived context (``inputs/context/registry_roles.json``)
  or, for a run without that file, from the recorded rows themselves (labelled), never from today's registry.

Certification of a run needs both the INTACT seal and semantic parity; a backfilled seal is reported as such.
``new_vs_previous`` depends on the previous run and is checked against the archived previous-run context, not here.
"""
from __future__ import annotations

import csv
import json
import math
from pathlib import Path
from typing import Iterable, Optional

from gambling.scoring.sheet import Authority

NUMERIC = ("line", "american_odds", "break_even", "p_win", "p_loss", "p_push", "p_win_given_decisive",
           "derived_p_win", "derived_p_loss", "derived_p_push", "derived_p_win_given_decisive", "ev", "full_kelly",
           "adjusted_kelly", "legacy_ev", "legacy_full_kelly")
BOOLEAN = ("release_scoring_authority", "release_wager_authorized")
# model_signal is the REV2-CAL margin (a number) for these releases and a categorical rule ("relative_pos") for the
# W8 challenger releases, which must match exactly (PR #79 verification: typed, not "anything numeric-looking")
NUMERIC_SIGNAL_RELEASES = ("NFL_REV2_CAL_SLATE_20261208", "NFL_REV2_CAL_20261024")
EXCLUDED = {"new_vs_previous": "depends on the previous run; checked by previous_run_check"}
TOL = 1e-9
KEY = ("quote_id", "model_release_id")


def _blank(v) -> bool:
    return v is None or (isinstance(v, str) and v.strip() in ("", "None"))


def _norm(v, field: str = "") -> str:
    if _blank(v):
        return ""
    if isinstance(v, bool):
        return "TRUE" if v else "FALSE"
    s = str(v)
    if field in BOOLEAN:                 # only boolean fields are case-insensitive (TRUE/True round trips)
        return {"true": "TRUE", "false": "FALSE", "1": "TRUE", "0": "FALSE"}.get(s.lower(), s)
    return s


def _finite_number(s: str) -> Optional[float]:
    try:
        x = float(s)
    except ValueError:
        return None
    return x if math.isfinite(x) else None


def _num_equal(a: str, b: str) -> bool:
    """Blank equals blank; otherwise both must be finite numbers within TOL. NaN/inf never pass, even if identical."""
    if a == "" or b == "":
        return a == b
    x, y = _finite_number(a), _finite_number(b)
    return x is not None and y is not None and abs(x - y) <= TOL


def _numeric_field(field: str, release: str) -> bool:
    return field in NUMERIC or (field == "model_signal" and release in NUMERIC_SIGNAL_RELEASES)


def compare_semantic(recorded: Iterable[dict], fresh: Iterable[dict], fields: Optional[Iterable[str]] = None) -> dict:
    """{status, rows, fields_compared, missing_rows, extra_rows, duplicate_rows, invalid_keys, mismatches{field: n},
    examples}. A blank quote id or release id is an invalid key and fails the comparison."""
    recorded, fresh = list(recorded), list(fresh)

    def index(rows):
        out, dup, bad = {}, [], 0
        for r in rows:
            k = tuple(_norm(r.get(f)) for f in KEY)
            if any(v == "" for v in k):
                bad += 1
                continue
            if k in out:
                dup.append(k)
            out[k] = r
        return out, dup, bad

    a, dup_a, bad_a = index(recorded)
    b, dup_b, bad_b = index(fresh)
    cols = list(fields) if fields is not None else [k for k in dict.fromkeys(
        [k for r in recorded for k in r] + [k for r in fresh for k in r]) if k not in EXCLUDED]
    missing, extra = sorted(set(a) - set(b)), sorted(set(b) - set(a))
    mism: dict = {}
    examples: list = []
    for k in sorted(set(a) & set(b)):
        for f in cols:
            x, y = _norm(a[k].get(f), f), _norm(b[k].get(f), f)
            ok = _num_equal(x, y) if _numeric_field(f, k[1]) else x == y
            if not ok:
                mism[f] = mism.get(f, 0) + 1
                if len(examples) < 5:
                    examples.append({"quote_id": k[0], "release": k[1], "field": f, "recorded": x, "fresh": y})
    status = "EXACT" if not (missing or extra or dup_a or dup_b or mism or bad_a or bad_b) else "DIFFERENT"
    return {"status": status, "rows": len(recorded), "fields_compared": len(cols), "missing_rows": len(missing),
            "extra_rows": len(extra), "duplicate_rows": len(dup_a) + len(dup_b), "invalid_keys": bad_a + bad_b,
            "mismatches": mism, "examples": examples}


def previous_run_check(run_dir: Path, recorded: list[dict]) -> dict:
    """Recompute ``new_vs_previous`` from the previous run's own recorded sheet (sibling folder named in the run's
    archived ``inputs/context/previous_run.json``) and compare it with what the run recorded."""
    from gambling.scoring.sheet import mark_new_vs_previous
    run_dir = Path(run_dir)
    ctx = run_dir / "inputs" / "context" / "previous_run.json"
    if not ctx.is_file():
        return {"status": "NO_PREVIOUS_RUN_CONTEXT"}
    d = json.loads(ctx.read_text(encoding="utf-8"))
    ref = d.get("run_dir") or d.get("run_id")       # original context, or the model-only view's run id
    prev_rows = None
    if ref:
        prev = run_dir.parent / str(ref).replace("\\", "/").rstrip("/").split("/")[-1]
        if not (prev / "betsheet.csv").is_file():
            return {"status": "PREVIOUS_RUN_NOT_AVAILABLE", "previous_run": prev.name}
        prev_rows = _csv(prev / "betsheet.csv")
    fresh = mark_new_vs_previous([{k: v for k, v in r.items()} for r in recorded], prev_rows)
    bad = sum(1 for a, b in zip(recorded, fresh) if _norm(a.get("new_vs_previous")) != _norm(b["new_vs_previous"]))
    return {"status": "EXACT" if not bad else "DIFFERENT", "mismatches": bad,
            "previous_run": None if prev_rows is None else prev.name}


def archived_authority(run_dir: Path, recorded_rows: list[dict]) -> tuple[Optional[Authority], str]:
    """The registry decision applied at quote time, from the run's own archive (never today's registry)."""
    ctx = Path(run_dir) / "inputs" / "context" / "registry_roles.json"
    source = "ARCHIVED_CONTEXT"
    if ctx.is_file():
        roles = json.loads(ctx.read_text(encoding="utf-8"))
    else:
        from gambling.pipeline.run_archive import registry_roles
        roles, source = registry_roles(recorded_rows), "RECORDED_ROWS (no archived context)"
    hist = []
    for rel, v in roles.items():
        applied = v.get("applied") or []
        if len(applied) != 1:
            return None, f"AMBIGUOUS: {rel} has {len(applied)} recorded authority states"
        e = applied[0]
        if _blank(e.get("role")):
            continue
        truthy = ("true", "1")
        hist.append(dict(release_id=rel, role=e["role"],
                         scoring_authority=str(e.get("scoring_authority")).lower() in truthy,
                         wagering_authorized=str(e.get("wager_authorized")).lower() in truthy, effective_from_utc=None,
                         effective_until_utc=None))
    return Authority(hist), source


def _csv(path: Path) -> list[dict]:
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


VIEWS = ("betsheet_v1.json", "betsheet_v1.xlsx", "betsheet_v1_positive_ev.csv")


def _same_cell(a, b) -> bool:
    """Representation equality between two views written from the same rows (text vs typed cells)."""
    x, y = ("" if _blank(a) else str(a)), ("" if _blank(b) else str(b))
    if x == y or x.lower() == y.lower() and x.lower() in ("true", "false"):
        return True
    fx, fy = _finite_number(x), _finite_number(y)
    return fx is not None and fy is not None and abs(fx - fy) <= 1e-12


def _view_diff(base: list[dict], other: list[dict], cols: list[str]) -> dict:
    def idx(rows):
        return {(str(r.get("quote_id")), str(r.get("model_release_id"))): r for r in rows}
    a, b = idx(base), idx(other)
    cells = sum(1 for k in set(a) & set(b) for c_ in cols if not _same_cell(a[k].get(c_), b[k].get(c_)))
    return {"rows": len(other), "missing": len(set(a) - set(b)), "extra": len(set(b) - set(a)),
            "duplicates": len(other) - len(b), "cell_differences": cells}


def view_conservation(run_dir: Path) -> dict:
    """betsheet_v1 CSV, JSON and XLSX hold the same rows and cells, and the positive-EV file is exactly the filter of
    the full record (rows and cells). A missing view fails (PR #79 verification); so does any extra/missing row."""
    from gambling.betsheets import contract as c
    run_dir = Path(run_dir)
    v1 = run_dir / "betsheet_v1.csv"
    if not v1.is_file():
        return {"status": "NOT_STORED"}
    rows = _csv(v1)
    cols = list(rows[0]) if rows else []
    out: dict = {"csv_rows": len(rows), "missing_views": [v for v in VIEWS if not (run_dir / v).is_file()]}
    js = run_dir / "betsheet_v1.json"
    if js.is_file():
        data = json.loads(js.read_text(encoding="utf-8"))
        out["json"] = _view_diff(rows, data.get("rows", data) if isinstance(data, dict) else data, cols)
    xl = run_dir / "betsheet_v1.xlsx"
    if xl.is_file():
        try:
            import openpyxl
            from contextlib import closing
            with closing(openpyxl.load_workbook(xl, read_only=True)) as workbook:
                ws = workbook["All Rows"]
                it = ws.iter_rows(values_only=True)
                head = [str(h) for h in next(it)]
                out["xlsx"] = _view_diff(rows, [dict(zip(head, r)) for r in it], cols)
                out["xlsx"]["header_matches"] = head == cols
        except Exception as exc:          # noqa: BLE001 - reported as a failure
            out["xlsx"] = {"error": f"UNREADABLE: {type(exc).__name__}"}
    pos = run_dir / "betsheet_v1_positive_ev.csv"
    if pos.is_file():
        out["positive_ev"] = _view_diff(c.positive_ev_view(rows), _csv(pos), cols)
        out["positive_ev"]["expected_rows"] = len(c.positive_ev_view(rows))

    def clean(d):
        return d is not None and "error" not in d and not (d["missing"] or d["extra"] or d["duplicates"]
                                                             or d["cell_differences"]) and d.get("header_matches", True)
    ok = not out["missing_views"] and all(clean(out.get(k)) for k in ("json", "xlsx", "positive_ev"))
    out["status"] = "CONSERVED" if ok else "NOT_CONSERVED"
    return out


def certification(report: dict, run_dir: Path) -> dict:
    """CERTIFIED only with an INTACT seal, matching inputs, a reproduced scorer and an exact semantic sheet."""
    reasons = []
    if report.get("archive") != "INTACT":
        reasons.append(f"archive {report.get('archive')}")
    if (report.get("inputs") or {}).get("status") != "HASHES_MATCH":
        reasons.append("input hashes")
    if report.get("result") != "REPRODUCED":
        reasons.append("scorer not reproduced")
    sem = report.get("semantic") or {}
    if sem.get("status") != "EXACT":
        reasons.append(f"semantic {sem.get('status')}")
    if (report.get("views") or {}).get("status") != "CONSERVED":
        reasons.append(f"view conservation {(report.get('views') or {}).get('status')}")
    if (report.get("v1_model_only") or {}).get("status") != "EXACT":
        reasons.append(f"v1 model-only {(report.get('v1_model_only') or {}).get('status')}")
    if (report.get("previous") or {}).get("status") not in ("EXACT", "NO_PREVIOUS_RUN_CONTEXT"):
        reasons.append(f"new_vs_previous {(report.get('previous') or {}).get('status')}")
    if str(report.get("authority_source", "")).startswith("AMBIGUOUS"):
        reasons.append("authority ambiguous")
    seal_kind = "BACKFILLED_SEAL" if (Path(run_dir) / "backfill.json").is_file() else "ORIGINAL_SEAL"
    return {"status": "CERTIFIED" if not reasons else "NOT_CERTIFIED", "reasons": reasons, "seal": seal_kind}


__all__ = ["EXCLUDED", "NUMERIC", "archived_authority", "certification", "compare_semantic", "view_conservation"]
