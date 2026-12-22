"""Verify dated private receipts before merging a manual slate. No odds acquisition."""

import hashlib
import json
import re
from datetime import datetime, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

if __package__:
    from .intake import check_sources, finals_as_of, parse_time, validate_schedule
else:
    from intake import check_sources, finals_as_of, parse_time, validate_schedule


def key(name):
    token = re.sub(
        "[^a-z0-9]",
        "",
        re.sub(
            r" St\.$", " State", re.sub(r" \(#\d+\)", "", name.replace("é", "e"))
        ).lower(),
    )
    return dict(
        lemoynecollege="lemoyne",
        stpeters="saintpeters",
        collcharleston="charleston",
        arkansaslittlerock="littlerock",
        saintmarysca="saintmarys",
        illinoischicago="uic",
        umkc="kansascity",
        detroitu="detroitmercy",
        detroit="detroitmercy",
        wisconsinmilwaukee="milwaukee",
        wisconsingreenbay="greenbay",
        queensnc="queensuniversity",
        queens="queensuniversity",
        mcneesestate="mcneese",
        calbaptist="californiabaptist",
        southeasternlouisiana="selouisiana",
        loyolamd="loyolamaryland",
        texasamcorpuschris="texasamcorpuschristi",
        siue="siuedwardsville",
        utriograndevalley="utrgv",
        connecticut="uconn",
        bostonu="bostonuniversity",
        nebraskaomaha="omaha",
        fiu="floridainternational",
        csfullerton="calstatefullerton",
    ).get(token, token)


def _week(value):
    """Integer season week, or None when blank or malformed (the row is then blocked)."""
    try:
        return int(str(value).strip())
    except ValueError:
        return None


def bind(board, source, day, *, archive=False, as_of=None):
    """Bind receipts to a board. ``as_of`` selects an inferred research replay.

    With ``as_of`` the receipts must be fresh relative to that explicit cutoff, which
    must fall on ``day`` in Central Time and not be in the future. Games tipping at or
    before it are blocked. The Week 8 live feature gate is replaced by the research-only
    inferred label downstream; it never makes a row production eligible.
    """
    checked_at = datetime.now(timezone.utc)
    now = checked_at
    if as_of is not None:
        if archive:
            raise ValueError("An as-of replay is not an archive replay")
        if not isinstance(as_of, datetime) or as_of.utcoffset() is None:
            raise ValueError("as_of: timezone-aware datetime required")
        if as_of > checked_at:
            raise ValueError("as_of cutoff is in the future")
        now = as_of
    source = Path(source)
    manifest = json.loads((source / "manifest.json").read_text(encoding="utf-8-sig"))
    cutoff = check_sources(manifest, now=now, day=day, archive=archive)
    schedule = {}
    finals = []
    forecast = {}
    for receipt in manifest:
        name = receipt["file"]
        raw = (source / name).read_bytes()
        if hashlib.sha256(raw).hexdigest() != receipt["sha256"]:
            raise ValueError("Changed receipt " + name)
        if name == "trank.json":
            if not receipt["url"].endswith(
                f"/{day.year + (day.month >= 7)}_super_sked.json"
            ):
                raise ValueError("Unexpected T-Rank season")
            for row in json.loads(raw):
                if row[1] == day.strftime("%m/%d/%y"):
                    forecast.setdefault((key(row[8]), key(row[14])), []).append(row)
            trank_time = receipt["captured"]
            continue
        for event in json.loads(raw)["events"]:
            eid = event["id"]
            if name == day.strftime("%Y%m%d.json"):
                if eid in schedule:
                    raise ValueError("Duplicate ESPN event")
                schedule[eid] = event
            elif (
                name < day.strftime("%Y%m%d.json")
                and event["status"]["type"]["completed"]
            ):
                teams = {
                    x["homeAway"]: x for x in event["competitions"][0]["competitors"]
                }
                if parse_time(event["date"], "tip") >= parse_time(
                    receipt["captured"], "capture"
                ):
                    raise ValueError("Premature final")
                finals.append(
                    dict(
                        espn_game_id=eid,
                        observed_at=receipt["captured"],
                        source=name,
                        away_score=int(teams["away"]["score"]),
                        home_score=int(teams["home"]["score"]),
                    )
                )
    snapshots = finals_as_of(finals, cutoff=cutoff)
    if any(x["status"] == "CONFLICT" for x in snapshots.values()):
        raise ValueError("Final score conflict")
    checked = []
    for g in board:
        eid = g["espn_game_id"]
        if eid not in schedule:
            raise ValueError("Event ID missing or changed")
        e = schedule[eid]
        co = e["competitions"][0]
        if (
            e["season"]["year"] != day.year + (day.month >= 7)
            or e["season"]["type"] != 2
            or g["game_date"] != str(day)
        ):
            raise ValueError("Wrong season, season type or game date")
        if g["game_id"] != "ESPN_" + eid or not isinstance(co.get("neutralSite"), bool):
            raise ValueError("Invalid event identity or venue")
        teams = {x["homeAway"]: x["team"] for x in co["competitors"]}
        pair = (key(g["away_team"]), key(g["home_team"]))
        actual = tuple(key(teams[k]["location"]) for k in ("away", "home"))
        neutral = co["neutralSite"]
        if pair != actual and not (neutral and pair == actual[::-1]):
            raise ValueError("Team orientation changed")
        ids = {key(x["location"]): x["id"] for x in teams.values()}
        if any(
            g.get(s + "_id") and ids[pair[i]] != g[s + "_id"]
            for i, s in enumerate(("away", "home"))
        ):
            raise ValueError("Team ID changed")
        if str(neutral).lower() != str(g["neutral_site"]).lower() or parse_time(
            e["date"], "schedule"
        ) != parse_time(g["start_time_utc"], "tip"):
            raise ValueError("Venue or tip changed")
        if (
            parse_time(e["date"], "tip").astimezone(ZoneInfo("America/Chicago")).date()
            != day
        ):
            raise ValueError("ESPN date is outside the CT slate")
        typ = e["status"]["type"]
        status = typ["name"].lower().removeprefix("status_")
        if status == "scheduled":
            status = typ["state"]
        if (
            typ["state"] != "pre"
            or status != "pre"
            or parse_time(e["date"], "tip") <= (cutoff if archive else now)
        ):
            g["block_reason"] = "Started or unavailable schedule"
        else:
            checked.append(
                dict(
                    espn_game_id=eid,
                    away_id=teams["away"]["id"],
                    home_id=teams["home"]["id"],
                    start_time_utc=e["date"],
                    status=status,
                    neutral_site=neutral,
                )
            )
        week = _week(g["season_week"])
        if as_of is not None:
            if week is None or week < 1:
                g["block_reason"] = g["block_reason"] or "Invalid season week"
        elif not archive and (
            week is None or not 1 <= week < 8 or day.isoformat() >= "2026-12-21"
        ):
            g["block_reason"] = g["block_reason"] or "Week 8 features uncertified"
        g.update(trank_away="", trank_home="", provider_date="", provider_forecast="")
        candidates = forecast.get(pair, []) + (
            forecast.get(pair[::-1], []) if neutral else []
        )
        if len(candidates) == 1 and not g["block_reason"].startswith("Started"):
            f = candidates[0]
            if (
                len(f) >= 54
                and not f[24]
                and all(isinstance(x, (float, int)) and 0 < x < 1 for x in f[52:54])
                and abs(sum(f[52:54]) - 1) < 1e-7
                and parse_time(trank_time, "forecast") < parse_time(e["date"], "tip")
            ):
                reverse = key(f[8]) != pair[0]
                g.update(
                    trank_away=f[53 if reverse else 52],
                    trank_home=f[52 if reverse else 53],
                    provider_date=trank_time,
                    provider_forecast=f[4],
                )
    validate_schedule(checked, cutoff=cutoff if archive else now)
    audit = dict(
        sources=manifest,
        checkedAt=checked_at.isoformat(),
        cutoff=cutoff.isoformat(),
        mode="archive" if archive else "live intake",
        finals=snapshots,
    )
    if as_of is not None:
        audit.update(
            asOf=as_of.isoformat(),
            mode=f"inferred research replay as of {as_of.isoformat()}; latest receipt",
        )
    return audit
