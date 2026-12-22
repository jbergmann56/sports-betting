"""Verified 2026 FBS finals and the December 15 bowl feature population."""

import csv
import io
import json
import re
from datetime import datetime, timezone
from urllib.request import Request, urlopen
from zoneinfo import ZoneInfo

from .r13_bridge import sha

CENTRAL = ZoneInfo("America/Chicago")
FIRST_BOARD = "20261215T222321Z_e9d24c"
BOARD_SHA = "6955beed442ed531bc38f3053ebc87955a297d76486cdd4ef821b3ce55898eee"
FREEZE = "2026-12-15T22:18:26+00:00"
ESPN = "https://site.api.espn.com/apis/site/v2/sports/football/college-football/scoreboard"
FLEX = {
    "401860926": ("boisestate", "coloradostate", 49, 28),
    "401860929": ("sandiegostate", "washingtonstate", 14, 20),
    "401860928": ("texasstate", "utahstate", 31, 37),
    "401860927": ("oregonstate", "fresnostate", 38, 10),
}
ALIASES = {
    "miamiflorida": "miamifl",
    "miamiohio": "miamioh",
    "ullafayette": "louisiana",
    "centralflorida": "ucf",
    "pittsburgh": "pitt",
    "uconn": "connecticut",
    "appstate": "appalachianstate",
    "middletennessee": "middletennesseestate",
}


def code(team):
    key = re.sub("[^a-z]", "", team.lower())
    return ALIASES.get(key, key)


def stamp(s):
    value = datetime.fromisoformat(s)
    if value.utcoffset() is None:
        raise ValueError("Missing timestamp offset")
    return value.astimezone(timezone.utc)


def save(path, data):
    with path.open("x", encoding="utf-8") as f:
        json.dump(data, f, indent=2, allow_nan=False)


def scoreboards(out, replay=None):
    """Keep each source's bytes and clock separately, including the current bowl states."""
    batches, receipts = {}, {}
    saved = json.loads((replay / "sources.json").read_bytes()) if replay else {}
    for week in (13, 14, 15, "bowls"):
        url = (
            ESPN
            + (
                "?dates=2026&seasontype=3&week=1"
                if week == "bowls"
                else f"?dates=2026&seasontype=2&week={week}"
            )
            + "&groups=80&limit=500"
        )
        name = f"espn_{week}.json"
        if replay:
            raw = (replay / name).read_bytes()
            receipt = saved[name]
            if receipt["sha256"] != sha(raw) or receipt["url"] != url:
                raise ValueError(f"ESPN receipt mismatch for {name}")
        else:
            with urlopen(Request(url, headers={"Accept": "application/json"}), timeout=25) as resp:
                raw = resp.read()
            receipt = dict(url=url, observed=datetime.now(timezone.utc).isoformat(), sha256=sha(raw))
        (out / name).write_bytes(raw)
        receipts[name] = receipt
        events = json.loads(raw)["events"]
        if not events or len({e["id"] for e in events}) != len(events):
            raise ValueError(f"Empty or duplicate ESPN events in {name}")
        batches[week] = events
    save(out / "sources.json", receipts)
    return batches, max(r["observed"] for r in receipts.values())


def sides(event):
    (comp,) = event["competitions"]
    teams = {t["homeAway"]: t for t in comp["competitors"]}
    if len(comp["competitors"]) != 2 or set(teams) != {"away", "home"}:
        raise ValueError(f"Ambiguous participants {event['id']}")
    return teams["away"], teams["home"]


def history(members, batches):
    orig = list(
        csv.DictReader(
            io.StringIO(
                members["data/feature_audit/cfb_retrospective_schedule.csv"].decode("utf-8-sig")
            )
        )
    )
    keys = "game_id season week start_date completed neutral_site away_points home_points a h".split()
    rows, ids = [], {}
    for r in orig:
        if int(r["week"]) > 12:
            continue
        for side in ("away", "home"):
            eid = str(int(float(r[side + "_id"])))
            if ids.setdefault(eid, r[side[0]]) != r[side[0]]:
                raise ValueError("Ambiguous ESPN team ID")
        rows.append({k: r[k] for k in keys} | {"actual_phase": "regular"})
    expected = {
        r["game_id"]: (r["a"], r["h"])
        for r in orig
        if r["week"] == "13" and not r["game_id"].startswith("LOCAL_REVIEW:")
    }
    expected.update({k: v[:2] for k, v in FLEX.items()})
    for week, size in [(13, 69), (14, 10), (15, 1)]:
        batch = batches[week]
        if len(batch) != size or (week == 13 and {e["id"] for e in batch} != set(expected)):
            raise ValueError(f"Incomplete 2026 FBS week {week}")
        for e in sorted(batch, key=lambda x: x["id"]):
            status = e["status"]["type"]
            away, home = sides(e)
            a, h = (ids[t["team"]["id"]] for t in (away, home))
            ap, hp = int(away["score"]), int(home["score"])
            gid = e["id"]
            neutral = e["competitions"][0]["neutralSite"]
            if (
                status["name"] != "STATUS_FINAL"
                or not status["completed"]
                or status["state"] != "post"
                or not isinstance(neutral, bool)
                or e["week"]["number"] != week
                or e["season"]["year"] != 2026
                or stamp(e["date"]) >= stamp(FREEZE)
                or (week == 13 and expected[gid] != (a, h))
                or (gid in FLEX and FLEX[gid] != (a, h, ap, hp))
            ):
                raise ValueError(f"Unverified 2026 final {gid}")
            rows.append(
                dict(
                    game_id=gid,
                    season=2026,
                    week=week,
                    start_date=e["date"],
                    completed=True,
                    neutral_site=neutral,
                    away_points=ap,
                    home_points=hp,
                    a=a,
                    h=h,
                    actual_phase="championship" if week == 14 else "regular",
                )
            )
    return rows, ids


def feature_schedule(members, batches, board_file, out):
    # Preserve the original population so removed games cannot change the Z denominator.
    raw = board_file.read_bytes()
    if sha(raw) != BOARD_SHA:
        raise ValueError("December 15 reference board checksum mismatch")
    rows, ids = history(members, batches)
    targets = {}
    for event in json.loads(raw):
        a, h = code(event["away"]), code(event["home"])
        if a not in ids.values() or h not in ids.values() or (a, h) in targets:
            raise ValueError(f"Review reference matchup {a} @ {h}")
        targets[a, h] = event["event_id"]
        rows.append(
            dict(
                game_id=event["event_id"],
                season=2026,
                week=16,
                start_date=event["start_utc"],
                completed=False,
                neutral_site=None,
                away_points=None,
                home_points=None,
                a=a,
                h=h,
                actual_phase="postseason",
            )
        )
    # R13 expects regular-season inputs. Only this isolated compatibility file maps the phase.
    with (out / "model_input.csv").open("x", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, list(rows[0]) + ["season_type", "away_division", "home_division"])
        writer.writeheader()
        for row in rows:
            writer.writerow(dict(row, season_type="regular", away_division="fbs", home_division="fbs"))
    return ids, targets


PLAYOFF_IDS = {"401874300", "401874301", "401874322"}


def extend_bracket(events, schedule, targets, out):
    """Only confirmed ESPN semifinal/title pairs may extend the frozen cohort."""
    additions = {}
    for g in schedule:
        if g["espn_id"] not in PLAYOFF_IDS or not g["away"] or not g["home"]:
            continue
        for event in events:
            if not event["physical_game"] or not event["away"] or not event["home"]:
                continue
            pair = code(event["away"]), code(event["home"])
            if set(pair) != {g["away"], g["home"]} or pair in targets:
                continue
            key = "CFP_" + g["espn_id"]
            if key in additions:
                raise ValueError("Duplicate playoff fixture")
            targets[pair] = key
            additions[key] = dict(
                game_id=key,
                season=2026,
                week=16,
                start_date=g["start"],
                completed=False,
                a=pair[0],
                h=pair[1],
                actual_phase="postseason",
                season_type="regular",
                away_division="fbs",
                home_division="fbs",
            )
    if additions:
        with (out / "model_input.csv").open(encoding="utf-8") as f:
            original = list(csv.DictReader(f))
        with (out / "playoff_input.csv").open("x", encoding="utf-8", newline="") as f:
            w = csv.DictWriter(f, list(original[0]))
            w.writeheader()
            w.writerows(original)
            w.writerows(additions.values())
    return list(additions)


def postseason(events, ids):
    rows = []
    for e in events:
        if e["season"]["year"] != 2026 or e["season"]["type"] != 3:
            raise ValueError("Wrong postseason schedule")
        away, home = sides(e)
        a, h = (ids.get(t["team"]["id"]) for t in (away, home))
        state = e["status"]["type"]
        final = state["state"] == "post" and state["completed"] and state["name"] == "STATUS_FINAL"
        rows.append(
            dict(
                espn_id=e["id"],
                start=e["date"],
                away=a,
                home=h,
                status=state["name"],
                state=state["state"],
                away_points=int(away["score"]) if final else None,
                home_points=int(home["score"]) if final else None,
            )
        )
    return rows
