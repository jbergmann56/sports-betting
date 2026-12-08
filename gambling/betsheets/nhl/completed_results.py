"""Normalize completed NHL score API evidence without changing frozen scoring."""
from __future__ import annotations

import datetime as dt
import hashlib
import json
from pathlib import Path

from .pasted_board import CT, TEAMS


def normalize(raw, date, captured_utc):
    day = dt.date.fromisoformat(date)
    captured = dt.datetime.fromisoformat(captured_utc.replace("Z", "+00:00"))
    if captured.tzinfo is None:
        raise ValueError("capture timezone required")
    obj = json.loads(raw)
    if not isinstance(obj, dict) or obj.get("currentDate") != date:
        raise ValueError("wrong result date")
    games = []
    ids = set()
    pairs = set()
    for game in obj.get("games", []):
        if game.get("gameDate") != date:
            raise ValueError("wrong game date")
        state = game.get("gameState")
        if state not in {"FINAL", "OFF"} or game.get("gameScheduleState") != "OK":
            raise ValueError("non-final game in completed result capture")
        start = dt.datetime.fromisoformat(str(game["startTimeUTC"]).replace("Z", "+00:00"))
        if start.tzinfo is None or start.astimezone(CT).date() != day:
            raise ValueError("game outside requested Central date")
        gid = game.get("id")
        away = game.get("awayTeam", {}).get("abbrev")
        home = game.get("homeTeam", {}).get("abbrev")
        away_score = game.get("awayTeam", {}).get("score")
        home_score = game.get("homeTeam", {}).get("score")
        if (type(gid) is not int or gid <= 0 or gid in ids or away == home
                or not {away, home} <= set(TEAMS.values())
                or (away, home) in pairs
                or type(away_score) is not int or away_score < 0
                or type(home_score) is not int or home_score < 0):
            raise ValueError("invalid completed result identity or score")
        ids.add(gid)
        pairs.add((away, home))
        status = "AWAY_WIN" if away_score > home_score else "HOME_WIN" if home_score > away_score else "TIE"
        games.append({
            "official_game_id": str(gid), "game_date": date,
            "start_utc": start.astimezone(dt.timezone.utc).isoformat().replace("+00:00", "Z"),
            "away_team": away, "home_team": home,
            "away_score": away_score, "home_score": home_score,
            "game_state": state, "result_status": status,
        })
    if not games:
        raise ValueError("empty completed result slate")
    return {
        "date_ct": date, "source": "NHL official score API",
        "source_url": f"https://api-web.nhle.com/v1/score/{date}",
        "captured_utc": captured_utc,
        "raw_sha256": hashlib.sha256(raw).hexdigest(),
        "games": sorted(games, key=lambda item: (item["start_utc"], item["official_game_id"])),
    }


def verify_saved(raw, normalized):
    if normalized.get("source") != "NHL official score API":
        raise ValueError("not an official result capture")
    expected = normalize(raw, normalized["date_ct"], normalized["captured_utc"])
    if expected != normalized:
        raise ValueError("official result evidence mismatch")
    return expected


def main(argv=None):
    import argparse
    from urllib.request import Request, urlopen
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--date", required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args(argv)
    date = dt.date.fromisoformat(args.date).isoformat()
    request = Request(
        f"https://api-web.nhle.com/v1/score/{date}",
        headers={"User-Agent": "Mozilla/5.0 (compatible; Sports-Betting/1.0)",
                 "Accept": "application/json", "Referer": "https://www.nhl.com/"},
    )
    with urlopen(request, timeout=25) as response:
        raw = response.read(4_000_001)
        if response.status != 200:
            raise ValueError(f"official API HTTP status {response.status}")
    if len(raw) > 4_000_000:
        raise ValueError("response too large")
    captured = dt.datetime.now(dt.timezone.utc).isoformat()
    normalized = normalize(raw, date, captured)
    args.output.mkdir(parents=True, exist_ok=False)
    raw_path = args.output / "official_results_raw.json"
    normalized_path = args.output / "official_results.json"
    raw_path.write_bytes(raw)
    normalized_path.write_text(json.dumps(normalized, indent=2), encoding="utf-8")
    receipt = {
        "status": "CAPTURED", "endpoint": f"https://api-web.nhle.com/v1/score/{date}",
        "response_url": f"https://api-web.nhle.com/v1/score/{date}",
        "http_status": 200, "date_ct": date, "captured_utc": captured,
        "raw_sha256": normalized["raw_sha256"], "games": len(normalized["games"]),
        "normalized_sha256": hashlib.sha256(normalized_path.read_bytes()).hexdigest(),
    }
    (args.output / "official_results_receipt.json").write_text(
        json.dumps(receipt, indent=2), encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
