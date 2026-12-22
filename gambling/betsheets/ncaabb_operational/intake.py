"""NCAABB Phase 1 source-receipt, schedule and finals as-of intake checks.

Fail-closed verification only: nothing here scores games, derives model features or
lifts week/release gates. Every check raises ``ValueError`` on bad input instead of
substituting defaults.
"""

import re
from datetime import date, datetime, timedelta, timezone
from urllib.parse import parse_qs, urlsplit
from zoneinfo import ZoneInfo

CHICAGO = ZoneInfo("America/Chicago")
MAX_AGE = timedelta(minutes=30)
ESPN_HOST = "site.api.espn.com"
ESPN_PATH = "/apis/site/v2/sports/basketball/mens-college-basketball/scoreboard"
TRANK_FILE = "trank.json"
TRANK_HOSTS = frozenset({"barttorvik.com", "www.barttorvik.com"})
TRANK_PATH = re.compile(
    r"/(trank\.php|[0-9]{4}_super_sked\.json|[0-9]{4}_team_results\.json)\Z"
)
DAILY_FILE = re.compile(r"([0-9]{8})\.json\Z")
SHA256 = re.compile(r"[0-9a-f]{64}\Z")
GAME_ID = re.compile(r"[0-9]+\Z")
MANIFEST_KEYS = frozenset({"file", "captured", "url", "sha256"})
SCHEDULE_KEYS = (
    "espn_game_id",
    "away_id",
    "home_id",
    "start_time_utc",
    "status",
    "neutral_site",
)
NOT_STARTED = frozenset({"pre", "delayed"})  # tip must still be after the cutoff
NOT_PLAYED = frozenset(
    {"postponed", "canceled", "cancelled"}
)  # retained, never scoreable
STARTED = frozenset({"in", "halftime", "end_period", "post", "final", "suspended"})


def _aware(value, what):
    if (
        not isinstance(value, datetime)
        or value.tzinfo is None
        or value.utcoffset() is None
    ):
        raise ValueError(f"{what}: timezone-aware datetime required")
    return value


def parse_time(value, what):
    """Parse an ISO-8601 string that carries an explicit UTC offset (``Z`` allowed)."""
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{what}: missing timestamp")
    try:
        parsed = datetime.fromisoformat(value.strip().replace("Z", "+00:00"))
    except ValueError:
        raise ValueError(f"{what}: malformed timestamp {value!r}") from None
    return _aware(parsed, f"{what} {value!r}")


def _url(url, what):
    if not isinstance(url, str):
        raise ValueError(f"{what}: url missing")
    parts = urlsplit(url)
    if parts.scheme != "https" or parts.fragment:
        raise ValueError(f"{what}: https url without fragment required")
    return parts


def _check_espn_url(url, stamp, what):
    parts = _url(url, what)
    if parts.netloc != ESPN_HOST or parts.path != ESPN_PATH:
        raise ValueError(
            f"{what}: not the ESPN men's college basketball scoreboard endpoint"
        )
    query = parse_qs(parts.query, keep_blank_values=True)
    if query.get("dates") != [stamp]:
        raise ValueError(
            f"{what}: url dates={query.get('dates')} does not match file date {stamp}"
        )
    if query.get("groups", ["50"]) != ["50"]:
        raise ValueError(f"{what}: url is not the Division I (groups=50) scoreboard")


def _check_trank_url(url, what):
    parts = _url(url, what)
    if parts.netloc not in TRANK_HOSTS or not TRANK_PATH.match(parts.path):
        raise ValueError(f"{what}: not a Barttorvik T-Rank baseline endpoint")


def required_files(day):
    """Receipts a board for ``day`` needs: previous day, day, next day and T-Rank."""
    return [
        (day + timedelta(days=n)).strftime("%Y%m%d") + ".json" for n in (-1, 0, 1)
    ] + [TRANK_FILE]


def check_sources(manifest, *, now, day, archive=False):
    """Verify a capture manifest and return the timezone-aware as-of cutoff.

    Live (``archive=False``): ``day`` must be today in America/Chicago and each required
    receipt must be captured within 30 minutes before the trusted ``now``. Older daily
    files (before ``day - 1``) may be any age. Archive mode replays a past
    day: required receipts must form one snapshot (within 30 minutes of each other) and
    nothing may be captured after ``now``. The cutoff is the latest capture time; an
    archive cutoff is a replay as-of, never evidence of a live board.
    """
    now = _aware(now, "now")
    if not isinstance(day, date) or isinstance(day, datetime):
        raise ValueError("day must be a datetime.date")
    if not isinstance(archive, bool):
        raise ValueError("archive must be a bool")
    today = now.astimezone(CHICAGO).date()
    if not archive and day != today:
        raise ValueError(
            f"live day {day} is not today ({today}) in America/Chicago; use archive=True to replay"
        )
    if archive and day >= today:
        raise ValueError(
            f"archive day {day} must precede today ({today}) in America/Chicago"
        )
    if not isinstance(manifest, list) or not manifest:
        raise ValueError("manifest must be a non-empty list")
    captured, urls, last_allowed = {}, set(), day + timedelta(days=1)
    for i, entry in enumerate(manifest):
        if not isinstance(entry, dict) or set(entry) != MANIFEST_KEYS:
            raise ValueError(
                f"manifest[{i}]: expected exactly keys {sorted(MANIFEST_KEYS)}"
            )
        name, url, digest = entry["file"], entry["url"], entry["sha256"]
        if not isinstance(name, str):
            raise ValueError(f"manifest[{i}]: file name must be a string")
        if name in captured:
            raise ValueError(f"{name}: duplicate manifest entry")
        if url in urls:
            raise ValueError(f"{name}: duplicate source url {url!r}")
        if not isinstance(digest, str) or not SHA256.match(digest):
            raise ValueError(f"{name}: sha256 must be 64 lowercase hex characters")
        when = parse_time(entry["captured"], f"{name} captured")
        if when > now:
            raise ValueError(
                f"{name}: captured {when.isoformat()} is after now {now.isoformat()}"
            )
        match = DAILY_FILE.match(name)
        if match:
            try:
                file_day = datetime.strptime(match.group(1), "%Y%m%d").date()
            except ValueError:
                raise ValueError(f"{name}: invalid calendar date") from None
            if file_day > last_allowed:
                raise ValueError(
                    f"{name}: dated after the required next-day window for {day}"
                )
            _check_espn_url(url, match.group(1), name)
        elif name == TRANK_FILE:
            _check_trank_url(url, name)
        else:
            raise ValueError(
                f"{name}: unrecognized source file (YYYYMMDD.json or {TRANK_FILE})"
            )
        captured[name] = when
        urls.add(url)
    needed = required_files(day)
    if archive and needed[2] not in captured:
        needed.pop(2)
    missing = [name for name in needed if name not in captured]
    if missing:
        raise ValueError(f"missing required receipts: {missing}")
    reference = max(captured[name] for name in needed) if archive else now
    stale = [name for name in needed if reference - captured[name] > MAX_AGE]
    if stale:
        basis = "the archive snapshot" if archive else "now"
        raise ValueError(f"receipts older than {MAX_AGE} relative to {basis}: {stale}")
    return max(captured.values())


def _slot(row):
    return frozenset((row["away_id"], row["home_id"])), row["start_time_utc"]


def validate_schedule(rows, *, cutoff, prior=None):
    """Validate normalized schedule rows and return ``{espn_game_id: row}``.

    ``prior`` is an earlier result of this function; ESPN ids are immutable, so an id
    whose teams change or swap, or a new id for an existing teams+tip slot, is rejected.
    Games started at or before ``cutoff`` (by status or by tip time) are rejected.
    Postponed/canceled games are retained with their status and are never scoreable.
    """
    cutoff = _aware(cutoff, "cutoff")
    if not isinstance(rows, list):
        raise ValueError("schedule rows must be a list")
    prior = prior or {}
    slots = {_slot(r): (gid, r["away_id"]) for gid, r in prior.items()}
    out = {}
    for i, raw in enumerate(rows):
        if not isinstance(raw, dict) or any(k not in raw for k in SCHEDULE_KEYS):
            raise ValueError(f"schedule[{i}]: required keys {list(SCHEDULE_KEYS)}")
        gid, away, home = raw["espn_game_id"], raw["away_id"], raw["home_id"]
        if not isinstance(gid, str) or not GAME_ID.match(gid):
            raise ValueError(f"schedule[{i}]: espn_game_id must be a digit string")
        if gid in out:
            raise ValueError(f"{gid}: duplicate espn_game_id")
        for side, team in (("away_id", away), ("home_id", home)):
            if not isinstance(team, str) or not team.strip():
                raise ValueError(f"{gid}: {side} missing")
        if away == home:
            raise ValueError(f"{gid}: away_id equals home_id")
        tip = parse_time(raw["start_time_utc"], f"{gid} start_time_utc")
        if tip.utcoffset() != timedelta(0):
            raise ValueError(f"{gid}: start_time_utc must be UTC")
        status = raw["status"]
        if not isinstance(status, str):
            raise ValueError(f"{gid}: status missing")
        status = status.strip().lower()
        if status in STARTED:
            raise ValueError(f"{gid}: game already started (status {status})")
        if status not in NOT_STARTED | NOT_PLAYED:
            raise ValueError(f"{gid}: unrecognized status {raw['status']!r}")
        if status in NOT_STARTED and tip <= cutoff:
            raise ValueError(
                f"{gid}: tip {tip.isoformat()} is not after cutoff {cutoff.isoformat()}"
            )
        if not isinstance(raw["neutral_site"], bool):
            raise ValueError(f"{gid}: neutral_site must be a bool")
        row = dict(
            raw, status=status, start_time_utc=tip.astimezone(timezone.utc).isoformat()
        )
        if gid in prior and (prior[gid]["away_id"], prior[gid]["home_id"]) != (
            away,
            home,
        ):
            raise ValueError(f"{gid}: teams changed or swapped versus prior schedule")
        key = _slot(row)
        if key in slots and slots[key][0] != gid:
            kind = "changed id" if slots[key][1] == away else "home/away swap"
            raise ValueError(
                f"{gid}: {kind} for the same teams and tip as {slots[key][0]}"
            )
        slots[key] = (gid, away)
        out[gid] = row
    return out


def finals_as_of(observations, *, cutoff):
    """Resolve final scores per game as of ``cutoff`` from multiple finals snapshots.

    Each observation needs ``espn_game_id``, ``observed_at`` (offset ISO), integer
    ``away_score``/``home_score`` and a non-empty ``source``. All observations are
    retained (sorted). The latest observation at or before the cutoff wins, so later
    corrections supersede earlier values. Disagreeing observations at that same latest
    time yield ``CONFLICT`` with no score; games seen only after the cutoff yield
    ``NO_FINAL_AS_OF_CUTOFF``.
    """
    cutoff = _aware(cutoff, "cutoff")
    if not isinstance(observations, list):
        raise ValueError("observations must be a list")
    games = {}
    for i, obs in enumerate(observations):
        keys = ("espn_game_id", "observed_at", "away_score", "home_score", "source")
        if not isinstance(obs, dict) or any(k not in obs for k in keys):
            raise ValueError(f"observations[{i}]: required keys {list(keys)}")
        gid = obs["espn_game_id"]
        if not isinstance(gid, str) or not GAME_ID.match(gid):
            raise ValueError(f"observations[{i}]: espn_game_id must be a digit string")
        for side in ("away_score", "home_score"):
            score = obs[side]
            if isinstance(score, bool) or not isinstance(score, int) or score < 0:
                raise ValueError(f"{gid}: {side} must be a non-negative int")
        if not obs["source"]:
            raise ValueError(f"{gid}: source observation reference missing")
        when = parse_time(obs["observed_at"], f"{gid} observed_at")
        games.setdefault(gid, []).append((when, i, dict(obs)))
    result = {}
    for gid, seen in games.items():
        seen.sort(key=lambda item: (item[0], item[1]))
        usable = [(w, o) for w, _, o in seen if w <= cutoff]
        entry = {
            "status": "NO_FINAL_AS_OF_CUTOFF",
            "away_score": None,
            "home_score": None,
            "observed_at": None,
            "observations": [o for _, _, o in seen],
        }
        if usable:
            latest = usable[-1][0]
            values = {
                (o["away_score"], o["home_score"]) for w, o in usable if w == latest
            }
            entry["observed_at"] = latest.isoformat()
            if len(values) > 1:
                entry["status"] = "CONFLICT"
            else:
                ((away, home),) = values
                entry.update(status="FINAL", away_score=away, home_score=home)
        result[gid] = entry
    return result
