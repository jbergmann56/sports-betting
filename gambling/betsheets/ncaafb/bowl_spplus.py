"""Optional, unverified published SP+ comparison. Preserve unmodified source bytes."""

import io
import json
import re
import zipfile
from datetime import datetime, timezone
from urllib.request import urlopen
from zoneinfo import ZoneInfo

from .bowl_inputs import code, save
from .r13_bridge import sha
from .spplus_descriptive import attach_published

URL = "https://docs.google.com/spreadsheets/d/1vwoVl-Dxy0es87Z9I1RTvFzr72Lb1fAkREfbLxbK-eg/export?format=xlsx"
SHEET = "FBS POSTSEASON PROJECTIONS"


def parse(raw, observed):
    from openpyxl import load_workbook

    wb = load_workbook(io.BytesIO(raw), read_only=True, data_only=True)
    try:
        rows = iter(wb[SHEET].values)
        if next(rows)[:6] != ("Date", "Time (ET)", "Game", "Proj. winner", "Proj. margin", "Win prob."):
            raise ValueError("Unexpected SP+ columns")
        results = []
        for row in rows:
            day, time, game, winner, margin, prob = row[:6]
            if not day or not time or not game or not winner:
                continue
            teams = re.split(r" (?:vs\.|at) ", game)
            if len(teams) != 2:
                continue
            kickoff = datetime.combine(day, time, tzinfo=ZoneInfo("America/New_York"))
            results.append(
                dict(
                    team1=teams[0],
                    team2=teams[1],
                    winner=winner,
                    winner_probability=prob,
                    margin=margin,
                    kickoff=kickoff.isoformat(),
                    source_reference=URL,
                    forecast_observed_utc=observed,
                )
            )
        return results
    finally:
        wb.close()


def capture(out, replay=None):
    name = "published_spplus.xlsx"
    if replay:
        source = replay / name
        if not source.exists():
            return []
        raw = source.read_bytes()
        record = json.loads((replay / "spplus_source.json").read_bytes())
        if sha(raw) != record["sha256"] or record["url"] != URL:
            raise ValueError("SP+ snapshot mismatch")
    else:
        try:
            with urlopen(URL, timeout=20) as resp:
                raw = resp.read()
        except OSError:
            save(out / "spplus_source.json", dict(url=URL, status="RETRIEVAL_FAILED"))
            return []
        record = dict(url=URL, observed=datetime.now(timezone.utc).isoformat(), sha256=sha(raw))
    (out / name).write_bytes(raw)
    try:
        sources = parse(raw, record["observed"])
    except (ValueError, KeyError, TypeError, zipfile.BadZipFile):
        sources = []
    save(
        out / "spplus_source.json",
        dict(record, rows=len(sources), status="UNVERIFIED" if sources else "UNREADABLE"),
    )
    return sources


def compare(rows, sources):
    names = [s[key] for s in sources for key in ("team1", "team2", "winner")]
    names += [t for r in rows for t in r["matchup"].split(" @ ")]
    aliases = {t.strip().casefold(): code(t) for t in names}
    result = []
    for row in rows:
        # A published forecast never resolves an unconfirmed game.
        valid = sources if row["matchup_status"] == "CONFIRMED" else []
        (compared,) = attach_published([row], valid, aliases)
        if compared["published_spplus_status"] == "NO_PUBLISHED_MATCH":
            pair = {code(t) for t in row["matchup"].split(" @ ")}
            if any({code(s["team1"]), code(s["team2"])} == pair for s in valid):
                compared["published_spplus_status"] = "TIME_OR_FORECAST_MISMATCH"
                compared["published_spplus_ml_ev_status"] = "TIME_OR_FORECAST_MISMATCH"
        result.append(compared)
    return result
