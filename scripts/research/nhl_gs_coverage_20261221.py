"""October 25 threshold sensitivity. No scoring or settlement authority."""
import hashlib
import json
from itertools import combinations
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2] / "docs/research/results"
PINS = {
    "2026-12-20-nhl-gs-oct25-inputs.json": "a1baf23bc3dec68995ae8f83d392dd8840d34ce472bec2e43016f030f64e573b",
    "2026-12-20-nhl-gs-oct25.json": "7862c78f2c9d18526cc3e1e5c5848808a16139f07f66efe1c491a4968bd0c305",
}


def pinned(name):
    raw = (ROOT / name).read_bytes()
    if hashlib.sha256(raw).hexdigest() != PINS[name]:
        raise ValueError("input changed")
    return json.loads(raw)


def sensitivity(games):
    margins = {g["id"]: g["away_goals"] - g["home_goals"] for g in games}
    if (len(games) != 5 or set(margins) != set(range(2026020180, 2026020185))
            or any(g["status"] != "Final" for g in games)):
        raise ValueError("need five distinct final games")
    rows = []
    for n in range(1, 6):
        values = [sum(margins[i] for i in ids) for ids in combinations(margins, n)]
        rows.append(dict(games=n, scenarios=len(values), min_margin=min(values),
                         max_margin=max(values), away_above=sum(v > 2.5 for v in values)))
    return rows


def analyze():
    source, replay = map(pinned, PINS)
    games = source["games"]
    rows = sensitivity(games)
    if rows[-1]["min_margin"] != replay["away_minus_home"]:
        raise ValueError("full slate mismatch")
    return dict(date=source["date"], pins=PINS, model=replay["model"],
                classification="retrospective fixed threshold stress test",
                threshold_away_minus_home=2.5, rows=rows,
                settlement="PENDING", prospective_added=0)
