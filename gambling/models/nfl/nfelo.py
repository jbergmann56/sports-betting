"""nfelo as an external comparison baseline (migration step F6).

Published nfelo outputs (greerreNFL/nfelo, ``output_data/nfelo_games.csv``) are read as DATA. No upstream code is
ever executed. The baseline is comparison only: it never feeds a tier, a probability the champion uses, bet
authority or sizing, and every baseline column is labelled ``EXTERNAL_BASELINE_NOT_AUTHORIZED``.

What nfelo supports, as in the recovered ChatGPT baseline contract:
* Moneyline: its published win probability for the home side (ties are not specified by the source);
* Spread: its published cover probability, only when the quoted line equals nfelo's closing home line exactly;
* Total: unsupported.

Provenance is recorded on every run: URL at a pinned commit, retrieval time and SHA-256 of the file used.
"""
from __future__ import annotations

import csv
import hashlib
import json
import subprocess
import urllib.request
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional

MODEL = "NFELO_EXTERNAL_BASELINE_V1"
REPO = "https://github.com/greerreNFL/nfelo"
RAW = "https://raw.githubusercontent.com/greerreNFL/nfelo/{commit}/output_data/nfelo_games.csv"
ALIASES = {"OAK": "LV", "SD": "LAC", "STL": "LA", "LAR": "LA", "WSH": "WAS"}
SUPPORTED = ("EXACT_PUBLISHED_SPREAD", "WIN_PUBLISHED_TIE_HANDLING_UNSPECIFIED")
NOT_SUPPLIED = "NOT_SUPPLIED"


def _sha(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def _code(t: str) -> str:
    return ALIASES.get(t, t)


def resolve_head() -> str:
    out = subprocess.run(["git", "ls-remote", REPO, "HEAD"], capture_output=True, text=True, timeout=60)
    sha = out.stdout.split()[0] if out.stdout.strip() else ""
    if len(sha) != 40:
        raise RuntimeError(f"could not resolve the nfelo HEAD commit: {out.stderr.strip()[:200]}")
    return sha


def fetch(dest_dir: Path, commit: Optional[str] = None) -> dict:
    """Download ``nfelo_games.csv`` at a pinned commit into ``dest_dir`` and write ``nfelo_source.json``."""
    dest_dir = Path(dest_dir)
    dest_dir.mkdir(parents=True, exist_ok=True)
    commit = commit or resolve_head()
    url = RAW.format(commit=commit)
    started = datetime.now(timezone.utc).isoformat()
    req = urllib.request.Request(url, headers={"User-Agent": "Gambling-NFL-baseline/1.0"})
    with urllib.request.urlopen(req, timeout=60) as r:
        data = r.read()
    src = dict(model=MODEL, url=url, commit=commit, request_started_utc=started,
               retrieved_utc=datetime.now(timezone.utc).isoformat(), sha256=_sha(data), bytes=len(data))
    (dest_dir / "nfelo_games.csv").write_bytes(data)
    (dest_dir / "nfelo_source.json").write_text(json.dumps(src, indent=2), encoding="utf-8")
    return src


def load(csv_path: Path, source_json: Optional[Path] = None) -> dict:
    """{(week, away, home): row} plus provenance. The source JSON, when given, must match the file's hash."""
    csv_path = Path(csv_path)
    data = csv_path.read_bytes()
    src = {"model": MODEL, "path": str(csv_path), "sha256": _sha(data), "url": None, "commit": None,
           "retrieved_utc": None}
    if source_json:
        meta = json.loads(Path(source_json).read_text(encoding="utf-8"))
        if meta.get("sha256") != src["sha256"]:
            raise ValueError("nfelo source JSON does not describe this file (hash mismatch)")
        src.update(url=meta["url"], commit=meta["commit"], retrieved_utc=meta["retrieved_utc"])
    rows = {}
    for r in csv.DictReader(data.decode("utf-8").splitlines()):
        season, week, away, home = str(r["game_id"]).split("_")
        if season != "2026":
            continue
        k = (int(week), _code(away), _code(home))
        if k in rows:
            raise ValueError(f"duplicate nfelo game {k}")
        rows[k] = r
    return {"rows": rows, "source": src}


def _probability(value):
    p = float(value)
    if not 0 <= p <= 1:
        raise ValueError("invalid published probability")
    return p


def baseline(row: Optional[dict], market: str, side: str, line: Optional[float]) -> dict:
    """Baseline for one quoted side. ``status`` is a supported status, or why nothing is supplied."""
    if row is None:
        return dict(status="NO_NFELO_GAME")
    if market == "Total":
        return dict(status="UNSUPPORTED_TOTAL")
    if market == "Moneyline":
        p = _probability(row["nfelo_home_probability_close"])
        return dict(status="WIN_PUBLISHED_TIE_HANDLING_UNSPECIFIED", p_win=p if side == "Home" else 1 - p)
    if market == "Spread":
        ref = float(row["nfelo_home_line_close"]) * (1 if side == "Home" else -1)
        if line is None or not abs(float(line) - ref) <= 1e-8:
            return dict(status="LINE_MISMATCH")
        key = "nfelo_" + side.lower() + "_cover_prob_close"
        return dict(status="EXACT_PUBLISHED_SPREAD", p_win=_probability(row[key]))
    return dict(status="UNSUPPORTED_MARKET")


__all__ = ["MODEL", "NOT_SUPPLIED", "baseline", "fetch", "load", "resolve_head"]
