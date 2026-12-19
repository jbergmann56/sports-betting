"""LAC identity candidate v1. Offline structural comparison only, never used for production."""
import argparse
import csv
import json
import sqlite3
from collections import Counter
from contextlib import closing
from datetime import datetime, timezone
from pathlib import Path

from gambling.models.nba import fullmarket as fm
from .common import git_commit, sha
from .nba import CLIPPERS
from .run_archive import seal, verify

NAME = "Los Angeles Clippers"


def canonical(team):
    return NAME if team in CLIPPERS else team


def reconcile(rows):
    """Retain source keys for the release-specific score correction joins."""
    seen, dates, derived, changes = set(), set(), [], []
    for raw in rows:
        r = raw.copy()
        key = r["game_key"]
        if not key or key in seen:
            raise ValueError("missing or duplicate source key")
        seen.add(key)
        for side in ("away", "home"):
            if r[side] in CLIPPERS:
                if r["date"] in dates:
                    raise ValueError(f"conflicting Clippers games on {r['date']}")
                dates.add(r["date"])
                if r[side] != NAME:
                    changes.append(dict(game_key=key, side=side, original=r[side], canonical=NAME))
                    r[side] = NAME
        derived.append(r)
    return derived, changes


def crosscheck(rows, db):
    games = {r["date"]: r for r in rows if NAME in (r["home"], r["away"])}
    checked = identified = 0
    with closing(sqlite3.connect(db.resolve().as_uri() + "?mode=ro", uri=True)) as con:
        for day, a, h, x, y, aid, hid in con.execute(
                "SELECT game_date,away_team,home_team,away_score,home_score,away_id,home_id "
                "FROM official_game_results WHERE sport='NBA' AND (away_team LIKE '%Clippers%' "
                "OR home_team LIKE '%Clippers%') AND game_date BETWEEN ? AND ?", (min(games), max(games))):
            g = games.get(day)
            team_id = aid if a in CLIPPERS else hid
            if (not g or (canonical(a), canonical(h), x, y) !=
                    (g["away"], g["home"], float(g["away_score"]), float(g["home_score"]))
                    or team_id is not None and str(team_id) != "12"):
                raise ValueError(f"official result conflict on {day}")
            checked += 1
            identified += team_id is not None
    return dict(matching_finals=checked, espn_id_12=identified, id_unavailable=checked - identified)


def read(path):
    with path.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def study(slate, db, out):
    if verify(slate)["status"] != "INTACT":
        raise ValueError("Require a sealed slate")
    manifest = json.loads((slate / "manifest.json").read_text())
    hist = manifest["inputs"]["history"]
    source = slate / hist["file"]
    if sha(source) != hist["sha256"]:
        raise ValueError("history hash mismatch")
    raw = read(source)
    rows, changes = reconcile(raw)
    counts = Counter(t for r in raw for t in (r["home"], r["away"]) if t in CLIPPERS)
    if len(counts) != 2:
        raise ValueError("expected split identity")
    checks = crosscheck(rows, db)
    if not checks["espn_id_12"]:
        raise ValueError("no ESPN identity overlap")
    date = manifest["slate_date"]
    teams = sorted({(date, r["away"], r["home"]) for r in read(slate / "betsheet_v1.csv")})
    if not any(a in CLIPPERS or h in CLIPPERS for _, a, h in teams):
        raise ValueError("no Clippers matchup")
    out.mkdir(parents=True, exist_ok=False)
    path = out / "derived_history.csv"
    with path.open("x", newline="", encoding="utf8") as f:
        writer = csv.DictWriter(f, fieldnames=list(raw[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    report = dict(candidate="NBA_LAC_IDENTITY_V1", status="RESEARCH_ONLY", authorization=False,
                  base=git_commit(), adapter_sha256=sha(Path(__file__)), utc=datetime.now(timezone.utc).isoformat(), slate=date, history_rows=len(raw),
                  source_sha256=sha(source), derived_sha256=sha(path), slate_manifest=sha(slate/"manifest.json"),
                  counts=counts, checks=checks, changes=changes, release_pins=fm.PINNED_MANIFEST, comparisons={})
    for model in ("R4", "R3"):
        before = fm.structural_forecasts(model, source, teams)
        after = fm.structural_forecasts(model, path, [(d, canonical(a), canonical(h)) for d, a, h in teams])
        report["comparisons"][model] = [dict(split=old, candidate=new)
                                         for old, new in zip(before, after, strict=True)]
    (out / "comparison.json").write_text(json.dumps(report, indent=2), encoding="utf8")
    seal(out)
    return report


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("slate", type=Path)
    parser.add_argument("--db", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    result = study(args.slate, args.db, args.out)
    print(result["status"], result["counts"], result["checks"], args.out)
