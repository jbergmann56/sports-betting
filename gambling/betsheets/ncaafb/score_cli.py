"""`python -m gambling ncaafb score`: a pasted Bovada board through the pinned R13 runtime.

Thin command over ``ncaafb_daily.build_from_paste``: the exact pasted text is kept, parsed
by the strict paste parser, scored by the checksum-pinned R13 archive and rendered
(all.csv, chat/all-record HTML and JSON, optional standardized Excel). Every input is
explicit; nothing is guessed. R13 output stays ``COMPLETE_RESEARCH_ONLY`` / production
``NO`` — this command changes no model, tier or authorization.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Optional


def main(argv: Optional[list[str]] = None) -> int:
    p = argparse.ArgumentParser(prog="python -m gambling ncaafb score", description=__doc__.split("\n\n")[0])
    p.add_argument("--archive", required=True, type=Path, help="NCAAFB_R13_MODEL_ONLY_GITHUB_IMPORT.zip (SHA-256 pinned)")
    p.add_argument("--date", required=True, help="slate date (YYYY-MM-DD) the paste belongs to")
    p.add_argument("--paste", required=True, type=Path, help="text file with the exact Bovada board as pasted")
    p.add_argument("--week", required=True, type=int, help="provider week of the slate (feature week)")
    p.add_argument("--schedule", required=True, type=Path, help="R13-schema schedule, e.g. from `ncaafb chronology`")
    p.add_argument("--cutoff", required=True, help="feature cutoff (UTC); prior games before it, slate games after")
    p.add_argument("--source-observed", required=True, help="when the schedule/finals were observed (UTC)")
    p.add_argument("--output", required=True, type=Path, help="new run folder (must not exist)")
    p.add_argument("--retrospective", action="store_true", help="schedule assembled after the cutoff; labelled so")
    p.add_argument("--spplus-forecasts", type=Path)
    p.add_argument("--published-spplus", type=Path, help="published SP+ capture for the research comparison")
    p.add_argument("--xlsx", action="store_true", help="also write standardized_betsheet.xlsx")
    a = p.parse_args(argv)
    from ..ncaafb_daily import build_from_paste
    options = dict(week=a.week, schedule=a.schedule, cutoff=a.cutoff, observed=a.source_observed,
                   retrospective=a.retrospective)
    if a.spplus_forecasts:
        options["spplus_forecasts"] = a.spplus_forecasts
    result = build_from_paste(a.archive, a.paste.read_text(encoding="utf-8"), day=a.date, output=a.output,
                              standardized_xlsx=a.xlsx, published_spplus=a.published_spplus, **options)
    print(json.dumps({"intake": result["intake"], "scoring": {k: result["scoring"].get(k) for k in
                      ("status", "production", "model_rows", "positive_contracts", "feature_matches")},
                      "output": str(a.output)}, indent=2, default=str))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
