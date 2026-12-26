"""Replay manual quotes against an existing same-date frozen feature board."""

import argparse
import csv
import hashlib
import json
import re
import subprocess
import sys
from datetime import date as calendar_date
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

from bovada_paste import parse

# Standalone script: sibling modules import by bare name, shared code by absolute ``gambling.*``.
REPO = Path(__file__).resolve().parents[3]
if str(REPO) not in sys.path:
    sys.path.insert(0, str(REPO))
from gambling.models.ncaabb.v4_engine import run_v4  # noqa: E402

FIELDS = (
    "away_spread",
    "home_spread",
    "spread_away_odds",
    "spread_home_odds",
    "away_moneyline",
    "home_moneyline",
    "total_line",
    "over_odds",
    "under_odds",
)


def read(p):
    with open(p, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def write(p, rows, fields):
    with open(p, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        w.writerows(rows)


def archive_inputs(paste, ref, out):
    """Keep exact source bytes with the run; a hash alone cannot recover a lost input."""
    archived = {}
    for key, source, target in (
        ("paste", paste, "source_paste.txt"),
        ("feature_reference", ref, "source_reference.csv"),
    ):
        data = source.read_bytes()
        (out / target).write_bytes(data)
        archived[key] = {
            "file": target,
            "sha256": hashlib.sha256(data).hexdigest(),
            "bytes": len(data),
        }
    return archived


def norm(s):
    k = re.sub(r"[^a-z0-9]", "", re.sub(r"\s*\(#\d+\)", "", s.lower()))
    return {"connecticut": "uconn", "semissouristate": "southeastmissouristate"}.get(
        k, k
    )


def merge(paste, reference, date):
    index = {}
    for g in reference:
        if g["game_date"] != date:
            continue
        k = norm(g["away_team"]), norm(g["home_team"])
        if k in index:
            raise ValueError("Ambiguous feature match: " + str(k))
        index[k] = g
    out = []
    seen = set()
    for r in paste:
        k = norm(r["away_team"]), norm(r["home_team"])
        if k in seen:
            raise ValueError("Duplicate event")
        seen.add(k)
        if k not in index:
            raise ValueError("No same-date feature record: " + str(k))
        g = index[k].copy()
        if r["tip_local"]:
            t = datetime.fromisoformat(r["tip_local"])
            if (
                t.date().isoformat() != date
                or t.strftime("%I:%M %p").lstrip("0") != g["tip"]
            ):
                raise ValueError("Tip mismatch: " + str(k))
        for field in FIELDS:
            g[field] = r[field]
        g["capture_state"] = "unverified"
        for m in ("spread", "moneyline", "total"):
            g[m + "_time_status"] = "Unverified"
            g[m + "_source"] = "User pasted Bovada prices; original quote time unknown"
        out.append(g)
    if not out:
        raise ValueError("Empty pasted board")
    ids = [g["game_id"] for g in out]
    if any(not x for x in ids) or len(set(ids)) != len(ids):
        raise ValueError("Missing or duplicate game ID")
    return out


def run(paste, ref, date, root, out, *, sources=None, archive=False, as_of=None):
    if not archive and not sources:
        raise ValueError("Live intake requires source receipts")
    if as_of is not None and archive:
        raise ValueError("An as-of replay is not an archive replay")
    if (
        archive
        and calendar_date.fromisoformat(date)
        >= datetime.now(ZoneInfo("America/Chicago")).date()
    ):
        raise ValueError("Archive replay requires a past CT date")
    quotes = parse(paste.read_text(encoding="utf-8-sig"))
    board = merge(quotes, read(ref), date)
    audit = None
    if sources:
        from receipts import bind

        audit = bind(
            board,
            sources,
            calendar_date.fromisoformat(date),
            archive=archive,
            as_of=as_of,
        )
        for g, q in zip(board, quotes, strict=True):
            g["tip_local"] = q["tip_local"]
            g["tip_source"] = (
                "Pasted and confirmed" if g["tip_local"] else "ESPN schedule"
            )
    out.mkdir(parents=True, exist_ok=True)
    if any(out.iterdir()):
        raise ValueError("Output directory must be empty")
    if audit:
        raw = out / "sources"
        raw.mkdir()
        for item in audit["sources"]:
            data = (Path(sources) / item["file"]).read_bytes()
            if hashlib.sha256(data).hexdigest() != item["sha256"]:
                raise ValueError("Receipt changed during intake")
            (raw / item["file"]).write_bytes(data)
        (raw / "manifest.json").write_bytes(
            (Path(sources) / "manifest.json").read_bytes()
        )
        (out / "receipts.json").write_text(json.dumps(audit, indent=2))
    source_archive = archive_inputs(paste, ref, out)
    fields = list(board[0])
    write(out / "board.csv", board, fields)
    eligible = [r for r in board if not r["block_reason"]]
    write(out / "inputs.csv", eligible, fields)
    if eligible:
        # The one shared V4 execution function (also used by the capture route). This route's
        # files are pinned and verified by daily_score, so no hash profile is requested here.
        run_v4(
            out / "inputs.csv",
            out / "v4.csv",
            scorer=root / "run28/research_adapter/score_ncaabb_v4.py",
            model=root
            / "run28/legacy_models/ncaabb_v4/NCAABB_V4_PRODUCTION_CANDIDATE.joblib",
        )
        subprocess.run(
            [
                sys.executable,
                str(root / "overlay/run28/v5/score_ncaabb_v5_research_portable.py"),
                str(out / "inputs.csv"),
                "--v4-root",
                str(root / "stage"),
                "--prediction-output",
                str(out / "v5pred.csv"),
                "--opportunity-output",
                str(out / "v5opp.csv"),
                "--snapshot-id",
                "OPERATIONAL_REPLAY",
            ],
            check=True,
        )
        if (
            len(read(out / "v4.csv")) != len(eligible) * 3
            or len(read(out / "v5pred.csv")) != len(eligible) * 3
        ):
            raise ValueError("Prediction inventory mismatch")
    hashes = {
        p.name: hashlib.sha256(p.read_bytes()).hexdigest()
        for p in out.iterdir()
        if p.is_file()
    }
    if as_of is not None:
        mode = f"inferred research replay as of {as_of.isoformat()}"
    else:
        mode = "archive" if archive else "live intake"
    report = {
        "mode": mode,
        "hashes": hashes,
        "events": len(board),
        "eligible": len(eligible),
        "blocked": [
            {"game_id": r["game_id"], "reason": r["block_reason"]}
            for r in board
            if r["block_reason"]
        ],
        "expected_export_rows": len(board) * 12,
        "quote_timing": "unverified",
        "feature_source": str(ref),
        "source_archive": source_archive,
        "feature_capture_time": "unverified",
        "model_retraining": False,
        "authorization": "RESEARCH_ONLY",
    }
    (out / "report.json").write_text(json.dumps(report, indent=2))
    return report


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("paste", type=Path)
    p.add_argument("--reference", required=True, type=Path)
    p.add_argument("--date", required=True)
    p.add_argument("--root", required=True, type=Path)
    p.add_argument("--output", required=True, type=Path)
    p.add_argument("--sources", type=Path)
    p.add_argument("--archive", action="store_true")
    a = p.parse_args()
    if not a.archive and not a.sources:
        p.error("Provide --sources or explicitly select --archive")
    print(
        run(
            a.paste,
            a.reference,
            a.date,
            a.root,
            a.output,
            sources=a.sources,
            archive=a.archive,
        )
    )
