"""NHL game-results candidate dataset: profile, quarantine and register a ChatGPT-supplied results file.

The file is a *candidate*, not an authoritative master: its rows come from aggregator sites with no
per-pull retrieval timestamps. Registration therefore

* keeps the supplied bytes untouched as a source file (evidence),
* moves rows that fail a deterministic check into a separate quarantine file (never published),
* imports the remaining rows as one STAGED dataset version, and
* reports coverage gaps that only an official schedule can settle, without guessing missing games.

Nothing here publishes a version, changes a release, role or authorization, or fills a missing game.

    python -m gambling.modeldata.nhl_results profile results.csv [--prior older.csv ...]
    python -m gambling.modeldata.nhl_results --db COPY.sqlite register results.csv [--prior older.csv ...]
"""
from __future__ import annotations

import argparse
import csv
import io
import json
import re
from collections import Counter, defaultdict
from datetime import date, timedelta
from pathlib import Path
from typing import Optional, Sequence
from urllib.parse import urlparse

from gambling.modeldata.store import Store, open_store, sha256_bytes, utcnow

DATASET_ID = "NHL/GAME_RESULTS_CHATGPT_CANDIDATE"
ACTOR = "gambling.modeldata.nhl_results/1"
COLUMNS = ["date", "away", "home", "away_goals", "home_goals", "outcome", "source"]
OUTCOMES = {"REG", "OT", "SO"}
TEAM = re.compile(r"^[A-Z]{2,3}$")
LOW_DAY = 3  # a listed day with fewer games than this is reported, never "fixed"
TEAM_SPREAD = 3  # games below the median count that flag a team as possibly incomplete


def parse(data: bytes) -> list[dict]:
    reader = csv.DictReader(io.StringIO(data.decode("utf-8-sig")))
    missing = [c for c in COLUMNS if c not in (reader.fieldnames or [])]
    if missing:
        raise ValueError(f"results file lacks columns {missing}")
    return [dict(r) for r in reader]


def _key(r: dict) -> tuple:
    return (r["date"], r["away"], r["home"])


def _row_problem(r: dict) -> Optional[str]:
    try:
        date.fromisoformat(r["date"])
    except (ValueError, TypeError):
        return "INVALID_DATE"
    if not (TEAM.match(r["away"] or "") and TEAM.match(r["home"] or "")) or r["away"] == r["home"]:
        return "INVALID_TEAM"
    if not ((r["away_goals"] or "").isdigit() and (r["home_goals"] or "").isdigit()):
        return "INVALID_SCORE"
    a, h = int(r["away_goals"]), int(r["home_goals"])
    if a == h:
        return "TIED_FINAL_SCORE"
    if r["outcome"] not in OUTCOMES:
        return "INVALID_OUTCOME"
    if r["outcome"] in ("OT", "SO") and abs(a - h) != 1:
        return "OT_SO_MARGIN_NOT_ONE"
    return None


def split(rows: Sequence[dict]) -> tuple[list[dict], list[dict]]:
    """Return (clean rows, quarantined rows with a ``reason`` column). Row order is preserved."""
    reasons: dict[int, list[str]] = defaultdict(list)
    for i, r in enumerate(rows):
        problem = _row_problem(r)
        if problem:
            reasons[i].append(problem)
    by_key, by_score, by_team_day = defaultdict(list), defaultdict(list), defaultdict(list)
    for i, r in enumerate(rows):
        by_key[_key(r)].append(i)
        by_score[(r["away"], r["home"], r["away_goals"], r["home_goals"])].append(i)
        by_team_day[(r["date"], r["away"])].append(i)
        by_team_day[(r["date"], r["home"])].append(i)
    for idx in by_key.values():
        if len(idx) > 1:
            for i in idx:
                reasons[i].append("DUPLICATE_GAME_KEY")
    for idx in by_score.values():
        if len({rows[i]["date"] for i in idx}) > 1:
            for i in idx:
                reasons[i].append("SAME_MATCHUP_AND_SCORE_ON_DIFFERENT_DATES")
    for idx in by_team_day.values():
        if len(idx) > 1:
            for i in idx:
                reasons[i].append("TEAM_PLAYS_TWICE_SAME_DATE")
    clean = [r for i, r in enumerate(rows) if i not in reasons]
    quarantined = [{**r, "reason": ";".join(dict.fromkeys(reasons[i]))} for i, r in enumerate(rows) if i in reasons]
    return clean, quarantined


def coverage(rows: Sequence[dict]) -> dict:
    days = Counter(r["date"] for r in rows if _row_problem(r) != "INVALID_DATE")
    if not days:
        return {"first_date": None, "last_date": None, "zero_game_days": [], "low_game_days": {}, "team_counts": {}}
    first, last = date.fromisoformat(min(days)), date.fromisoformat(max(days))
    zero, low, d = [], {}, first
    while d <= last:
        n = days.get(d.isoformat(), 0)
        if n == 0:
            zero.append(d.isoformat())
        elif n < LOW_DAY:
            low[d.isoformat()] = n
        d += timedelta(days=1)
    teams = Counter()
    for r in rows:
        teams[r["away"]] += 1
        teams[r["home"]] += 1
    ordered = sorted(teams.values())
    median = ordered[len(ordered) // 2] if ordered else 0
    return {"first_date": first.isoformat(), "last_date": last.isoformat(), "zero_game_days": zero,
            "low_game_days": low, "team_count": len(teams), "median_games_per_team": median,
            "teams_below_median_by_%d_or_more" % TEAM_SPREAD:
                {t: n for t, n in sorted(teams.items()) if median - n >= TEAM_SPREAD},
            "team_counts": dict(sorted(teams.items()))}


def compare(prior: Sequence[dict], current: Sequence[dict]) -> dict:
    p, c = {_key(r): r for r in prior}, {_key(r): r for r in current}
    fields = ("away_goals", "home_goals", "outcome")
    changed = [k for k in p if k in c and any(p[k][f] != c[k][f] for f in fields)]
    return {"prior_rows": len(prior), "current_rows": len(current), "added": sum(k not in p for k in c),
            "removed": [list(k) for k in p if k not in c], "score_or_outcome_changed": [list(k) for k in changed],
            "source_changed": sum(1 for k in p if k in c and p[k]["source"] != c[k]["source"])}


def profile(data: bytes, priors: Sequence[bytes] = ()) -> dict:
    rows = parse(data)
    clean, quarantined = split(rows)
    hosts = Counter(urlparse(r["source"]).netloc or "(none)" for r in rows)
    return {"rows": len(rows), "clean_rows": len(clean), "quarantined_rows": len(quarantined),
            "quarantine": [{k: q[k] for k in ("date", "away", "home", "away_goals", "home_goals", "outcome", "reason")}
                           for q in quarantined],
            "outcomes": dict(Counter(r["outcome"] for r in rows)), "coverage": coverage(rows),
            "source_hosts": dict(hosts.most_common()),
            "retrieval_timestamps": "ABSENT: no per-pull retrieval time in the file; rows cannot be placed point-in-time",
            "primary_source_rows": sum(1 for r in rows if urlparse(r["source"]).netloc in ("api-web.nhle.com", "www.nhl.com")),
            "versus_prior": [compare(parse(b), rows) for b in priors]}


def _csv_bytes(columns: Sequence[str], rows: Sequence[dict]) -> bytes:
    buf = io.StringIO()
    w = csv.writer(buf, lineterminator="\n")
    w.writerow(columns)
    for r in rows:
        w.writerow([r.get(c, "") for c in columns])
    return buf.getvalue().encode("utf-8")


def register(store: Store, data: bytes, original_name: str = "results.csv", priors: Sequence[bytes] = (),
             provenance: str = "ChatGPT-supplied NHL results file, Dec 10 2026; aggregator sources; not authoritative"
             ) -> dict:
    """Register the file as a STAGED candidate dataset version on ``store``. Idempotent on identical bytes."""
    rep = profile(data, priors)
    raw_sha = sha256_bytes(data)
    rows = parse(data)
    clean, quarantined = split(rows)
    store.ensure_dataset(DATASET_ID, "results", "NHL",
                         "NHL final scores supplied by ChatGPT; candidate only, never authoritative until reviewed")
    stem = f"NHL_results_{raw_sha[:12]}"
    store.register_source(data, original_name, "PUBLIC_MARKET", provenance, ACTOR)
    clean_sha = store.register_source(_csv_bytes(COLUMNS, clean), f"{stem}.clean.csv", "PUBLIC_MARKET",
                                      f"{provenance}; rows that passed the deterministic checks; raw sha256={raw_sha}",
                                      ACTOR, parent_sha256=raw_sha)
    q_sha = None
    if quarantined:
        q_sha = store.register_source(_csv_bytes(COLUMNS + ["reason"], quarantined), f"{stem}.quarantine.csv",
                                      "PUBLIC_MARKET", f"{provenance}; quarantined rows, never published; "
                                      f"raw sha256={raw_sha}", ACTOR, parent_sha256=raw_sha)
    report_sha = store.register_source(json.dumps(rep, indent=2, sort_keys=True).encode("utf-8"),
                                       f"{stem}.profile.json", "PUBLIC_MARKET",
                                       f"profile of raw sha256={raw_sha}", ACTOR, parent_sha256=raw_sha)
    existing = store.fetchone("SELECT version_id FROM md_dataset_versions WHERE dataset_id = ? AND version_label = ?",
                              (DATASET_ID, f"results-{raw_sha[:12]}"))
    notes = (f"CANDIDATE. raw sha256={raw_sha}; {len(rows)} rows, {len(clean)} imported, {len(quarantined)} quarantined "
             f"(quarantine sha256={q_sha}); coverage and retrieval times unverified; profile sha256={report_sha}")
    version_id = store.import_version(DATASET_ID, f"results-{raw_sha[:12]}", clean_sha, "csv", ACTOR,
                                      available_from_utc=utcnow(), time_column="date",
                                      key_columns=["date", "away", "home"], notes=notes)
    return {"dataset_id": DATASET_ID, "version_id": version_id, "already_registered": bool(existing),
            "status": store.status(version_id), "raw_sha256": raw_sha, "clean_sha256": clean_sha,
            "quarantine_sha256": q_sha, "profile_sha256": report_sha, "rows": len(rows),
            "imported": len(clean), "quarantined": len(quarantined), "profile": rep}


def main(argv: Optional[list[str]] = None) -> int:
    ap = argparse.ArgumentParser(prog="python -m gambling.modeldata.nhl_results", description=__doc__.split("\n")[0])
    ap.add_argument("--db", help="SQLite file for `register` (use a copy until the single-writer steps are done)")
    sub = ap.add_subparsers(dest="cmd", required=True)
    for name in ("profile", "register"):
        p = sub.add_parser(name)
        p.add_argument("results")
        p.add_argument("--prior", action="append", default=[], help="an earlier results file to compare against")
    a = ap.parse_args(argv)
    data = Path(a.results).read_bytes()
    priors = [Path(p).read_bytes() for p in a.prior]
    if a.cmd == "profile":
        print(json.dumps(profile(data, priors), indent=2))
        return 0
    if not a.db:
        ap.error("register needs --db")
    store = open_store(Path(a.db), migrate=False)
    try:
        print(json.dumps(register(store, data, Path(a.results).name, priors), indent=2))
        return 0
    finally:
        store.con.close()


if __name__ == "__main__":
    raise SystemExit(main())
