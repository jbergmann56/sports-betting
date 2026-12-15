"""NFL migration F5: dual run of ``daily NFL --week`` against ChatGPT's NFL Betsheet Authority V1 boards.

ChatGPT's recorded outputs (``expected.json`` in ``tests/fixtures/chatgpt_nfl_authority_v1``) hold, per release,
game and market, the side its model selected, that side's probability and the champion tier. This module scores the
same board through the repo's week runner and compares at the ``betsheet_run_v1`` level (key = release, away@home,
market, selected side):

* champion: selected side = the v1 row the frozen rule evaluated (EVALUATED for a Pass, SCORED or CONDITIONAL_SCORED for a tier), its ``original_tier``
  and ``p_win`` (blank for a Pass);
* challenger: the selected side is the challenger-release row the model scored (``p_win``, or ``p_win_given_decisive``
  for a conditional score).

Every comparison is exact (1e-12). The full key inventory is compared first (PR #73 cross-assistant record): a key
present on one side only, for either release, a duplicated app key, and a missing, NaN or out-of-range probability
are failures, never silently skipped. The report also names every difference that is not a model difference and
classifies it; nothing is changed in either system.
"""
from __future__ import annotations

import csv
import json
import math
import tempfile
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional

TOL = 1e-12

# Differences that are not model differences, with their class. A class of "bug" means this repo is wrong; the list
# below is empty of bugs because every item was checked (see docs/research/decisions/2026-12-08-nfl-w8-slate-cutoff.md).
NON_MODEL_DIFFERENCES = (
    ("ChatGPT runs the W8 challenger on the Week-10 stale features; the repo's challenger uses slate-cutoff features "
     "and keeps the stale W8 as a SHADOW comparison", "research-only (approved 2026-12-08)"),
    ("ChatGPT push proxy, segment archive and paper P&L, joint scenarios, historical_policy_tier are not ported",
     "research-only (not requested)"),
    ("v1 rows are per quoted side and release; ChatGPT lists the selected side only", "presentation"),
    ("nfelo columns are filled in step F6; blank until then", "research-only (planned)"),
)


def _f(v) -> Optional[float]:
    return None if v in (None, "", "None") else float(v)


def _valid_p(p) -> bool:
    return p is not None and not math.isnan(p) and 0.0 <= p <= 1.0


def ours_from_v1(v1: list[dict], champion: str, challenger: str) -> dict:
    """{role|away@home|market: {selection, tier, p}}; a second row for the same key is listed in ``_duplicates``."""
    out: dict = {}
    dup: list = []

    def put(key, val):
        if key in out:
            dup.append(key)
        out[key] = val
    for r in v1:
        if r["nfl_feature_cutoff"] != "SLATE_BOUNDARY":
            continue
        g = f"{r['away']}@{r['home']}|{r['market']}"
        if r["model_release_id"] == champion and r["model_status"] in ("EVALUATED", "SCORED", "CONDITIONAL_SCORED"):
            p = _f(r["p_win"]) if _f(r["p_win"]) is not None else _f(r["p_win_given_decisive"])
            put("CHAMPION|" + g, dict(selection=r["selection"], tier=r["original_tier"], p=p))
        elif r["model_release_id"] == challenger and r["model_status"] in ("SCORED", "CONDITIONAL_SCORED"):
            # a conditional (relative-slope) challenger carries P(win | decisive), which is ChatGPT's reported p
            p = _f(r["p_win"]) if _f(r["p_win"]) is not None else _f(r["p_win_given_decisive"])
            put("CHALLENGER|" + g, dict(selection=r["selection"], tier=None, p=p))
    if dup:
        out["_duplicates"] = sorted(set(dup))
    return out


def compare(expected: dict, got: dict) -> dict:
    rows = []
    got = dict(got)
    duplicates = got.pop("_duplicates", [])
    for k, w in sorted(expected.items()):
        g = got.get(k)
        if g is None:
            rows.append(dict(key=k, verdict="MISSING_IN_APP", chatgpt=w, app=None))
            continue
        bad = [f for f in ("selection", "tier") if g[f] != w[f]]
        if k.startswith("CHALLENGER|") and (w["p"] is None or g["p"] is None):
            bad.append("challenger p missing")          # a scored challenger always carries a probability
        elif (w["p"] is None) != (g["p"] is None):
            bad.append("p")
        elif w["p"] is not None:
            if not (_valid_p(w["p"]) and _valid_p(g["p"])):
                bad.append("p invalid")
            elif abs(w["p"] - g["p"]) > TOL:
                bad.append("p")
        if k in duplicates:
            bad.append("duplicate app rows")
        rows.append(dict(key=k, verdict="MATCH" if not bad else "DIFF: " + ", ".join(bad), chatgpt=w, app=g))
    extra = sorted(k for k in got if k not in expected and k.startswith("CHALLENGER|"))
    extra_champion = sorted(k for k in got if k not in expected and k.startswith("CHAMPION|"))
    return dict(rows=rows, n=len(rows), matches=sum(r["verdict"] == "MATCH" for r in rows),
                mismatches=[r for r in rows if r["verdict"] != "MATCH"], app_only_challenger=extra,
                app_only_champion=extra_champion, duplicates=duplicates,
                inventory_exact=not extra and not extra_champion and not duplicates
                and all(r["verdict"] != "MISSING_IN_APP" for r in rows))


def dual_run(board: Path, week: int, as_of_utc: Optional[str], expected: dict, history_csv: Path, out: Path,
             now: Optional[datetime] = None) -> dict:
    from gambling.pipeline.nfl import run_nfl_week
    out = Path(out)
    out.mkdir(parents=True, exist_ok=False)
    m = run_nfl_week(week, Path(board), out / "run", None, Path(history_csv), as_of_utc=as_of_utc,
                     now=now or datetime.now(timezone.utc))
    with open(Path(m["run_dir"]) / "betsheet_v1.csv", newline="", encoding="utf-8") as f:
        v1 = list(csv.DictReader(f))
    got = ours_from_v1(v1, m["releases"]["champion"], m["releases"]["challenger"])
    cmp = compare(expected, got)
    report = dict(board=str(board), week=week, as_of_utc=as_of_utc, run_dir=m["run_dir"],
                  n=cmp["n"], matches=cmp["matches"], mismatches=cmp["mismatches"],
                  app_only_challenger=cmp["app_only_challenger"], app_only_champion=cmp["app_only_champion"],
                  duplicates=cmp["duplicates"], inventory_exact=cmp["inventory_exact"],
                  non_model_differences=NON_MODEL_DIFFERENCES)
    (out / "dual_run_report.json").write_text(json.dumps(report, indent=2, default=str), encoding="utf-8")
    return report


__all__ = ["compare", "dual_run", "ours_from_v1"]
