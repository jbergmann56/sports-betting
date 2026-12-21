"""Read the sealed postseason study as game context, independent of market pricing."""
from collections import Counter
import hashlib
import json
import math

from scripts.research.ncaafb_p6 import read, sha
from .bowl_inputs import stamp

VERSION = "NCAAFB_POSTSEASON_W8_ACTIVE_V1_20261220"
PIN = "9965e0480e0686632fc46a49f397ba96372d6c58c06bea2f7dc610139bf4ab17"
FOLDER = "postseason_w8_active_20261220_v1"
TITLE = "Postseason challenger"


def study(root):
    folder = root / FOLDER
    raw = (folder / "receipt.json").read_bytes()
    if hashlib.sha256(raw).hexdigest() != PIN:
        raise ValueError("Challenger receipt mismatch")
    info = json.loads(raw)
    if (info["version"] != VERSION or info["production"] != "NO" or
            sha(folder / "parameters.json") != info["model_sha256"]):
        raise ValueError("Challenger release mismatch")
    index = {}
    for name, n, status in (("forward.csv", 31, "FORECAST"), ("excluded.csv", 4, "BLOCKED_REPEAT_POSTSEASON")):
        rows = read(folder / name, info["files"][name])
        if len(rows) != n:
            raise ValueError("Challenger roster mismatch")
        for r in rows:
            if (r["espn_id"] in index or r["release"] != VERSION or r["production"] != "NO"
                    or r["status"] != status or stamp(r["start_utc"]) <= stamp(info["sealed"])):
                raise ValueError("Invalid challenger record")
            if status == "FORECAST" and not (0 <= float(r["active_win"]) <= 1
                                              and math.isfinite(float(r["active_margin"]))):
                raise ValueError("Invalid challenger forecast")
            index[r["espn_id"]] = r
    return info, index


def match(row, frozen, event, schedule, selection, sealed):
    if not frozen:
        return "BLOCKED_OUTSIDE_COHORT"
    if stamp(selection) < stamp(sealed):
        return "BLOCKED_BEFORE_SEAL"
    if (row["matchup_status"] != "CONFIRMED" or row["matchup"] != frozen["matchup"]
            or row["event_id"] != frozen["event_id"] or not event or not schedule):
        return "BLOCKED_IDENTITY"
    start = stamp(row["start_utc"])
    if (schedule["state"] != "pre" or start <= stamp(selection)
            or any(stamp(t) != start for t in (event["date"], schedule["start"], frozen["start_utc"]))):
        return "BLOCKED_SCHEDULE"
    comp, = event["competitions"]
    teams = comp["competitors"]
    if len(teams) != 2 or {t["homeAway"]: t["id"] for t in teams} != {
            "away": frozen["away_id"], "home": frozen["home_id"]}:
        return "BLOCKED_TEAM_ORDER"
    return frozen["status"]


def projections(root, run, loaded):
    receipt, originals = loaded[:2]
    schedule = loaded[6]
    games = {r["event_id"]: r for r in originals}
    counts = Counter(r["espn_id"] for r in games.values())
    metadata = dict(release=VERSION, production="NO", expected_receipt_sha256=PIN)
    try:
        info, index = study(root)
    except (OSError, ValueError, KeyError) as exc:
        # Losing the optional study must not suppress either daily phase or the parent.
        metadata.update(error=type(exc).__name__, reason="BLOCKED_MISSING_OR_INVALID_STUDY")
        index = {}
    else:
        metadata.update(sealed_utc=info["sealed"], feature_cutoff=info["feature_cutoff"],
                        model_sha256=info["model_sha256"], forward_sha256=info["files"]["forward.csv"])
    events = json.loads((run / "espn_bowls.json").read_bytes())["events"]
    live = {e["id"]: e for e in events}
    duplicates = {k for k, v in Counter(e["id"] for e in events).items() if v > 1}
    rows = []
    for r in sorted(games.values(), key=lambda g: (stamp(g["start_utc"]), g["event_id"])):
        key = r["espn_id"]
        frozen = index.get(key)
        reason = metadata.get("reason")
        if not reason:
            if counts[key] > 1 or key in duplicates:
                reason = "BLOCKED_AMBIGUOUS_GAME"
            else:
                try:
                    reason = match(r, frozen, live.get(key), schedule.get(key),
                                   receipt["selection_utc"], info["sealed"])
                except (KeyError, ValueError, TypeError):
                    reason = "BLOCKED_INVALID_FIXTURE"
        win = margin = None
        if reason == "FORECAST":
            win, margin = float(frozen["active_win"]), float(frozen["active_margin"])
        rows.append({"Time CT": r["start_utc"], "Matchup": r["matchup"], "Away win": win,
                     "Home win": None if win is None else 1 - win, "Away margin": margin,
                     "Source status": reason, "model": VERSION, "production": "NO",
                     "event_id": r["event_id"], "espn_id": key, "sealed_utc": metadata.get("sealed_utc"),
                     "feature_cutoff": metadata.get("feature_cutoff")})
    metadata["forecasts"] = sum(r["Away win"] is not None for r in rows)
    metadata["blocked"] = len(rows) - metadata["forecasts"]
    return rows, metadata
