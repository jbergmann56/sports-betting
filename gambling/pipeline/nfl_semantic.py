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
EXCLUDED = {"new_vs_previous": "depends on the previous run; see inputs/context/previous_run.json"}
TOL = 1e-9
KEY = ("quote_id", "model_release_id")


def _blank(v) -> bool:
    return v is None or (isinstance(v, str) and v.strip() in ("", "None"))


def _norm(v) -> str:
    if _blank(v):
        return ""
    if isinstance(v, bool):
        return "True" if v else "False"
    s = str(v)
    return {"true": "True", "false": "False"}.get(s.lower(), s)


def _finite(s: str) -> bool:
    try:
        return math.isfinite(float(s))
    except ValueError:
        return False


def _num_equal(a: str, b: str) -> bool:
    if a == b:
        return True
    try:
        x, y = float(a), float(b)
    except ValueError:
        return False
    if math.isnan(x) or math.isnan(y) or math.isinf(x) or math.isinf(y):
        return False                     # NaN/inf never "agree" by tolerance
    return abs(x - y) <= TOL


def compare_semantic(recorded: Iterable[dict], fresh: Iterable[dict], fields: Optional[Iterable[str]] = None) -> dict:
    """{status, rows, fields_compared, missing_rows, extra_rows, duplicate_rows, mismatches{field: n}, examples}."""
    recorded, fresh = list(recorded), list(fresh)

    def index(rows):
        out, dup = {}, []
        for r in rows:
            k = tuple(_norm(r.get(f)) for f in KEY)
            if k in out:
                dup.append(k)
            out[k] = r
        return out, dup

    a, dup_a = index(recorded)
    b, dup_b = index(fresh)
    cols = list(fields) if fields is not None else [k for k in dict.fromkeys(
        [k for r in recorded for k in r] + [k for r in fresh for k in r]) if k not in EXCLUDED]
    missing, extra = sorted(set(a) - set(b)), sorted(set(b) - set(a))
    mism: dict = {}
    examples: list = []
    for k in sorted(set(a) & set(b)):
        for f in cols:
            x, y = _norm(a[k].get(f)), _norm(b[k].get(f))
            ok = _num_equal(x, y) if (f in NUMERIC or (_finite(x) and _finite(y))) else x == y
            if not ok:
                mism[f] = mism.get(f, 0) + 1
                if len(examples) < 5:
                    examples.append({"quote_id": k[0], "release": k[1], "field": f, "recorded": x, "fresh": y})
    status = "EXACT" if not (missing or extra or dup_a or dup_b or mism) else "DIFFERENT"
    return {"status": status, "rows": len(recorded), "fields_compared": len(cols), "missing_rows": len(missing),
            "extra_rows": len(extra), "duplicate_rows": len(dup_a) + len(dup_b), "mismatches": mism,
            "examples": examples}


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


def view_conservation(run_dir: Path) -> dict:
    """betsheet_v1 CSV, JSON and XLSX hold the same rows; the positive-EV file is the filter of the full record."""
    from gambling.betsheets import contract as c
    run_dir = Path(run_dir)
    v1 = run_dir / "betsheet_v1.csv"
    if not v1.is_file():
        return {"status": "NOT_STORED"}
    rows = _csv(v1)
    keys = sorted((r.get("quote_id"), r.get("model_release_id")) for r in rows)
    out: dict = {"csv_rows": len(rows)}
    js = run_dir / "betsheet_v1.json"
    if js.is_file():
        data = json.loads(js.read_text(encoding="utf-8"))
        jrows = data.get("rows", data) if isinstance(data, dict) else data
        out["json_rows"] = len(jrows)
        out["json_keys_match"] = sorted((str(r.get("quote_id")), str(r.get("model_release_id"))) for r in jrows) == \
            sorted((str(a), str(b)) for a, b in keys)
    xl = run_dir / "betsheet_v1.xlsx"
    if xl.is_file():
        try:
            import openpyxl
            ws = openpyxl.load_workbook(xl, read_only=True)["All Rows"]
            out["xlsx_rows"] = sum(1 for _ in ws.iter_rows(min_row=2, values_only=True))
        except Exception as exc:          # noqa: BLE001 - reported, not fatal
            out["xlsx_rows"] = f"UNREADABLE: {type(exc).__name__}"
    pos = run_dir / "betsheet_v1_positive_ev.csv"
    if pos.is_file():
        want = sorted((r.get("quote_id"), r.get("model_release_id")) for r in c.positive_ev_view(rows))
        have = sorted((r.get("quote_id"), r.get("model_release_id")) for r in _csv(pos))
        out["positive_ev_is_filter_of_record"] = want == have
    ok = out.get("json_rows", len(rows)) == len(rows) and out.get("json_keys_match", True) and \
        out.get("xlsx_rows", len(rows)) == len(rows) and out.get("positive_ev_is_filter_of_record", True)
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
    if (report.get("views") or {}).get("status") not in ("CONSERVED", None):
        reasons.append("view conservation")
    if str(report.get("authority_source", "")).startswith("AMBIGUOUS"):
        reasons.append("authority ambiguous")
    seal_kind = "BACKFILLED_SEAL" if (Path(run_dir) / "backfill.json").is_file() else "ORIGINAL_SEAL"
    return {"status": "CERTIFIED" if not reasons else "NOT_CERTIFIED", "reasons": reasons, "seal": seal_kind}


__all__ = ["EXCLUDED", "NUMERIC", "archived_authority", "certification", "compare_semantic", "view_conservation"]
