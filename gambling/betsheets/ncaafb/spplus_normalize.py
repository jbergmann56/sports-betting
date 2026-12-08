"""Normalize published forecast values; no pricing or scoring authorization."""
from datetime import datetime
from math import isfinite

def normalize(source, target, aliases=None):
    aliases = aliases or {}
    def team(s):
        s = s.strip().casefold()
        return aliases.get(s, s)
    a,b = map(team, (target["away"], target["home"]))
    x,y = map(team, (source["team1"], source["team2"]))
    if a == b or x == y or {a,b} != {x,y}:
        raise ValueError("Matchup mismatch")
    def instant(s):
        d = datetime.fromisoformat(s)
        if d.utcoffset() is None:
            raise ValueError("Timestamp must include offset")
        return d
    if instant(source["kickoff"]) != instant(target["kickoff"]):
        raise ValueError("Kickoff mismatch")
    winner = team(source["winner"])
    if winner not in (a,b):
        raise ValueError("Unknown projected winner")
    if any(isinstance(source[k], bool) for k in ("winner_probability", "margin")):
        raise ValueError("Invalid forecast")
    p,m = float(source["winner_probability"]), float(source["margin"])
    if not isfinite(p) or not isfinite(m) or not .5 <= p <= 1 or m < 0:
        raise ValueError("Invalid forecast")
    return {"game_id": target["game_id"], "source_winner": source["winner"],
            "orientation": "board_second" if winner == b else "board_first",
            "source_reference": source.get("source_reference"),
            "board_second_win_probability": p if winner == b else 1 - p,
            "board_second_projected_margin": m if winner == b else -m,
            "published_winner_probability": p,
            "published_margin": m,
            "source_kickoff": source["kickoff"],
            "forecast_observed_utc": source.get("forecast_observed_utc"),
            "quote_observed_utc": target.get("quote_observed_utc"),
            "status": "NORMALIZED_UNVERIFIED",
            "forecast_observation_verified": False,
            "quote_observation_verified": False,
            "import_authorized": False}
