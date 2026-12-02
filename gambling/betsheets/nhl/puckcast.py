"""Capture and validate PuckCast forecasts without altering frozen scoring."""
import argparse
import datetime as dt
import hashlib
import json
import os
from pathlib import Path
from urllib.request import Request, urlopen

ENDPOINT = "https://mcp.puckapi.com/v1/get_predictions"


def validate(raw, *, captured_utc):
    """Validate a PuckAPI get_predictions response and return normalized rows."""
    captured = dt.datetime.fromisoformat(captured_utc.replace("Z", "+00:00"))
    if captured.tzinfo is None:
        raise ValueError("capture timezone required")
    obj = json.loads(raw)
    if not isinstance(obj, dict):
        raise ValueError("missing games array")
    # The live MCP endpoint wraps the documented payload in a data envelope.
    # Keep the raw response unchanged, but validate the actual payload object.
    payload = obj.get("data", obj)
    if not isinstance(payload, dict) or not isinstance(payload.get("games"), list):
        raise ValueError("missing games array")
    model = payload.get("modelVersion")
    generated = payload.get("generatedAt")
    if not isinstance(model, str) or not model:
        raise ValueError("missing model version")
    if not isinstance(generated, str):
        raise ValueError("missing generation time")
    generated_at = dt.datetime.fromisoformat(generated.replace("Z", "+00:00"))
    if generated_at.tzinfo is None or generated_at > captured:
        raise ValueError("future or timezone-less generation time")
    rows = []
    seen = set()
    for game in payload["games"]:
        required = ("gameId", "gameDate", "startTimeUtc", "homeTeam", "awayTeam",
                    "homeWinProb", "awayWinProb", "grade")
        if any(k not in game for k in required):
            raise ValueError("incomplete forecast row")
        gid = str(game["gameId"])
        if not gid or gid in seen:
            raise ValueError("duplicate forecast game")
        start = dt.datetime.fromisoformat(str(game["startTimeUtc"]).replace("Z", "+00:00"))
        hp, ap = float(game["homeWinProb"]), float(game["awayWinProb"])
        if start.tzinfo is None or not (0 <= hp <= 1 and 0 <= ap <= 1) or abs(hp + ap - 1) > 1e-6:
            raise ValueError("invalid forecast probability or time")
        if game["grade"] not in {"A", "B", "C"}:
            raise ValueError("invalid forecast grade")
        seen.add(gid)
        rows.append(dict(game_id=gid, game_date=str(game["gameDate"]),
                         start_time_utc=start.astimezone(dt.timezone.utc).isoformat().replace("+00:00", "Z"),
                         home_team=str(game["homeTeam"]), away_team=str(game["awayTeam"]),
                         home_win_prob=hp, away_win_prob=ap, grade=game["grade"],
                         model_version=model, generated_at_utc=generated_at.astimezone(dt.timezone.utc).isoformat().replace("+00:00", "Z")))
    if payload.get("count") is not None and int(payload["count"]) != len(rows):
        raise ValueError("forecast count mismatch")
    return rows


def capture(output, *, api_key=None, opener=urlopen):
    output = Path(output).resolve()
    key = api_key or os.environ.get("PUCKAPI_KEY")
    if not key:
        raise ValueError("PUCKAPI_KEY is required")
    output.mkdir(parents=True, exist_ok=False)
    started = dt.datetime.now(dt.timezone.utc)
    request = Request(ENDPOINT, method="POST", headers={
        "Content-Type": "application/json", "Accept": "application/json",
        "User-Agent": "Sports-Betting/1.0", "x-api-key": key})
    with opener(request, timeout=25) as response:
        raw = response.read(4_000_001)
        status = response.status
        final_url = response.url
    if len(raw) > 4_000_000:
        raise ValueError("forecast response too large")
    captured = dt.datetime.now(dt.timezone.utc).isoformat()
    raw_sha = hashlib.sha256(raw).hexdigest()
    # Preserve the response even when validation blocks publication. This makes
    # API/schema failures diagnosable without ever persisting the API key.
    (output / "puckcast_raw.json").write_bytes(raw)
    try:
        rows = validate(raw, captured_utc=captured)
    except Exception as exc:
        try:
            parsed = json.loads(raw)
            top_level_keys = sorted(parsed) if isinstance(parsed, dict) else None
        except Exception:
            top_level_keys = None
        receipt = dict(status="BLOCKED_VALIDATION", endpoint=ENDPOINT,
                       response_url=final_url, http_status=status,
                       request_started_utc=started.isoformat(),
                       captured_utc=captured, raw_sha256=raw_sha,
                       response_size_bytes=len(raw),
                       response_top_level_keys=top_level_keys,
                       error=str(exc), api_key_recorded=False)
        (output / "puckcast_receipt.json").write_text(
            json.dumps(receipt, indent=2), encoding="utf-8")
        raise
    (output / "puckcast_predictions.json").write_text(
        json.dumps(rows, indent=2), encoding="utf-8")
    receipt = dict(status="CAPTURED", endpoint=ENDPOINT, response_url=final_url,
                   http_status=status, request_started_utc=started.isoformat(),
                   captured_utc=captured, raw_sha256=raw_sha,
                   generated_at_utc=rows[0]["generated_at_utc"] if rows else None,
                   model_version=rows[0]["model_version"] if rows else None,
                   games=len(rows), api_key_recorded=False)
    (output / "puckcast_receipt.json").write_text(
        json.dumps(receipt, indent=2), encoding="utf-8")
    return receipt


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--output", type=Path, required=True)
    capture(p.parse_args(argv).output)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
