"""Research-only extension score/receipt integrity. Does not certify model eligibility."""
from collections import Counter, defaultdict
from datetime import date, datetime
from decimal import Decimal, InvalidOperation
from pathlib import Path, PurePosixPath
from urllib.parse import parse_qs, urlsplit
from zoneinfo import ZoneInfo
import hashlib, json, re, zipfile
import nba_extension_identity_lineage as identities

PREFIX = "platform/live_platform/receipts/"
META_KEYS = {"url", "request_utc", "received_utc", "status", "sha256", "http_date",
             "provider_quote_creation_time", "raw_file"}
BODY_KEYS = {"events", "requestedSeason", "season", "status", "team", "timestamp"}
HEX = re.compile(r"[0-9a-f]{64}")
NAME = re.compile(r"ESPN_TEAM_(?P<year>[0-9]{4})_(?P<team>[0-9]+)_2_(?P<clock>[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{12}[+-][0-9]{4})_(?P<digest>[0-9a-f]{10})\.metadata\.json")

def require(ok, message):
    if not ok:
        raise ValueError(message)

def digest(raw):
    return hashlib.sha256(raw).hexdigest()

def object_pairs(pairs):
    result = {}
    for key, value in pairs:
        require(key not in result, "duplicate JSON field")
        result[key] = value
    return result

def decode(raw):
    require(isinstance(raw, bytes), "source bytes required")
    return json.loads(raw.decode("utf-8"), object_pairs_hook=object_pairs,
                      parse_constant=lambda value: (_ for _ in ()).throw(ValueError("nonfinite JSON")))

def clock(value):
    require(isinstance(value, str), "recorded clock string")
    parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    require(parsed.utcoffset() is not None, "recorded clock timezone")
    return parsed

def number(value):
    require(not isinstance(value, bool) and isinstance(value, (str, int, float)), "score type")
    try:
        parsed = Decimal(str(value))
    except InvalidOperation as exc:
        raise ValueError("score syntax") from exc
    require(parsed.is_finite() and parsed >= 0 and parsed == parsed.to_integral_value(),
            "finite nonnegative integer score")
    return parsed

def source_url(value):
    require(isinstance(value, str), "source URL type")
    url = urlsplit(value)
    match = re.fullmatch(r"/apis/site/v2/sports/basketball/nba/teams/([0-9]+)/schedule", url.path)
    require(url.scheme == "https" and url.netloc == "site.api.espn.com" and
            not url.fragment and match is not None, "verified ESPN schedule URL")
    query = parse_qs(url.query, keep_blank_values=True)
    require(set(query) == {"season", "seasontype"} and query["seasontype"] == ["2"] and
            len(query["season"]) == 1 and re.fullmatch(r"[0-9]{4}", query["season"][0]),
            "verified schedule query")
    return match.group(1), int(query["season"][0])

def pairs(requested, archived):
    require(requested, "nonempty extension scope")
    for row in requested:
        require(set(row) == set(identities.HEADERS), "verified current history schema")
        require(date.fromisoformat(row["date"]).isoformat() == row["date"] and
                all(isinstance(row[k], str) and row[k] and row[k].strip() == row[k]
                    for k in ("date", "season", "away", "home")) and row["away"] != row["home"] and
                row["game_key"] == row["date"] + "|" + row["away"] + "|" + row["home"],
                "canonical requested identity")
    require(len({r["game_key"] for r in requested}) == len(requested), "duplicate requested key")
    require(len({identities.identity(r) for r in requested}) == len(requested),
            "duplicate requested physical identity")
    byid = defaultdict(list)
    for row in archived:
        byid[identities.identity(row)].append(row)
    output = []
    for current in requested:
        candidates = byid[identities.identity(current)]
        require(len(candidates) == 1, "unique original identity")
        original = candidates[0]
        require(current["season"] == original["season"], "original season identity")
        require(original["provenance"] == "ESPN_COMPLETED_API", "supported original provenance")
        require(HEX.fullmatch(original["receipt_sha256"]) is not None, "original receipt digest")
        output.append((current, original))
    require(len({r["provider_event_id"] for _, r in output}) == len(output) and
            all(r["provider_event_id"] for _, r in output), "unique provider event IDs")
    return output

def receipt_map(names, wanted):
    found = {}
    for sha in wanted:
        candidates = [name for name in names if name.startswith(PREFIX) and
                      NAME.fullmatch(name[len(PREFIX):]) and name.endswith("_" + sha[:10] + ".metadata.json")]
        require(len(candidates) == 1, "unique explicitly referenced receipt metadata")
        found[sha] = candidates[0]
    return found

def verify(requested, archived, names, read, associated_run_at):
    selected = pairs(requested, archived)
    run = clock(associated_run_at)
    mapping = receipt_map(names, {r["receipt_sha256"] for _, r in selected})
    verified = {}
    pins = []
    for sha, path in sorted(mapping.items()):
        raw_meta = read(path)
        require(len(raw_meta) <= 4096, "receipt metadata size")
        meta = decode(raw_meta)
        require(isinstance(meta, dict) and set(meta) == META_KEYS, "verified receipt metadata schema")
        require(type(meta["status"]) is int and meta["status"] == 200 and meta["sha256"] == sha,
                "receipt status/digest binding")
        team_id, year = source_url(meta["url"])
        match = NAME.fullmatch(path[len(PREFIX):])
        require((int(match.group("year")), match.group("team"), match.group("digest")) == (year, team_id, sha[:10]),
                "receipt filename/source binding")
        raw_name = meta["raw_file"]
        require(isinstance(raw_name, str) and PurePosixPath(raw_name).name == raw_name and
                raw_name == path[len(PREFIX):].replace(".metadata.json", ".json"),
                "receipt raw file binding")
        requested_at, received_at = clock(meta["request_utc"]), clock(meta["received_utc"])
        require(requested_at <= received_at <= run, "recorded receipt chronology")
        require(datetime.strptime(match.group("clock"), "%Y-%m-%dT%H%M%S%f%z") == received_at,
                "receipt filename clock binding")
        body_path = PREFIX + raw_name
        raw = read(body_path)
        require(len(raw) <= 2_000_000 and digest(raw) == sha, "receipt body byte binding")
        body = decode(raw)
        require(isinstance(body, dict) and set(body) == BODY_KEYS and isinstance(body["events"], list),
                "verified ESPN team schedule schema")
        require(isinstance(body["team"], dict) and body["team"].get("id") == team_id,
                "body schedule team binding")
        event_index = defaultdict(list)
        for event in body["events"]:
            require(isinstance(event, dict), "schedule event object")
            if isinstance(event.get("id"), str):
                event_index[event["id"]].append(event)
        verified[sha] = (meta, event_index, team_id, year)
        pins.append(dict(metadata_path=path, metadata_sha256=digest(raw_meta),
                         body_path=body_path, body_sha256=sha, body_bytes=len(raw)))
    counts = Counter()
    groups = Counter()
    observations = []
    for current, original in selected:
        meta, event_index, team_id, year = verified[original["receipt_sha256"]]
        require(original["source_url"] == meta["url"], "row receipt URL binding")
        require(clock(original["observed_utc"]) == clock(meta["received_utc"]), "row receipt clock binding")
        observations.append(clock(original["observed_utc"]))
        events = event_index[original["provider_event_id"]]
        require(len(events) == 1, "unique selected provider event")
        event = events[0]
        require(type(event.get("season", {}).get("year")) is int and
                event["season"]["year"] == year and
                type(event.get("seasonType", {}).get("type")) is int and
                event["seasonType"]["type"] == 2 and
                current["season"] == str(year-1) + "/" + str(year), "event season binding")
        start = clock(event.get("date"))
        require(start == clock(original["start_utc"]) and start < clock(meta["request_utc"]),
                "event start and prior-game chronology")
        require(start.astimezone(ZoneInfo("America/New_York")).date().isoformat() == original["date"],
                "recorded Eastern game date")
        competitions = event.get("competitions")
        require(isinstance(competitions, list) and len(competitions) == 1, "one NBA competition")
        competition = competitions[0]
        require(competition.get("id") == event["id"] and clock(competition.get("date")) == start,
                "competition identity/start binding")
        status = competition.get("status", {}).get("type", {})
        require(status.get("completed") is True and status.get("state") == "post" and
                status.get("name") == "STATUS_FINAL" and status.get("id") == "3", "completed final required")
        competitors = competition.get("competitors")
        require(isinstance(competitors, list) and len(competitors) == 2 and
                {q.get("homeAway") for q in competitors} == {"home", "away"}, "two unique NBA sides")
        require(team_id in {q.get("team", {}).get("id") for q in competitors}, "schedule team participates")
        for side in ("away", "home"):
            competitor = next(q for q in competitors if q["homeAway"] == side)
            require(identities.team(competitor.get("team", {}).get("displayName")) ==
                    identities.team(original[side]), "provider side/team binding")
            score = competitor.get("score")
            require(isinstance(score, dict) and set(score) == {"value", "displayValue"},
                    "verified provider score schema")
            value = number(score["value"])
            require(value == number(score["displayValue"]), "provider numeric/display score parity")
            require(value == number(original[side + "_score"]), "provider original score parity")
            require(value == number(current[side + "_score"]), "provider current input score parity")
            counts["score_fields_verified"] += 1
        counts["game_score_pairs_verified"] += 1
        counts["exact_keys" if current["game_key"] == original["game_key"] else "documented_aliases"] += 1
        counts["overtime_finals" if "OT" in str(status.get("detail", "")) else "other_finals"] += 1
        groups[identities.label(current["source"])] += 1
    return dict(status="CONTENT_MATCHED_RECORDED_CLOCKS_ONLY",
                requested_game_pairs=len(selected), **dict(counts),
                receipts_byte_bound=len(pins), receipt_body_bytes=sum(p["body_bytes"] for p in pins),
                recorded_observed_first=min(observations).isoformat(),
                recorded_observed_last=max(observations).isoformat(),
                recorded_receipts_before_associated_run=len(selected),
                http_date_present=sum(bool(v[0]["http_date"]) for v in verified.values()),
                provider_quote_creation_time_present=sum(bool(v[0]["provider_quote_creation_time"]) for v in verified.values()),
                source_groups=dict(sorted(groups.items())), source_pins=pins,
                independent_original_clock_authenticated=False, full_history_pass=False,
                training_membership_verified=False, actual_model_evaluations=0,
                new_admissions=0, certified_untouched=0)

def audit_archive(path, archive_sha256, member, member_sha256, requested, associated_run_at):
    require(HEX.fullmatch(archive_sha256) and HEX.fullmatch(member_sha256), "full archive/member pins")
    require(member.startswith("platform/live_platform/runs/") and member.endswith("/HISTORY_ASOF.csv") and
            not PurePosixPath(member).is_absolute() and ".." not in PurePosixPath(member).parts,
            "exact pinned history scope")
    with Path(path).open("rb") as stream:
        require(hashlib.file_digest(stream, "sha256").hexdigest() == archive_sha256, "archive byte binding")
    with zipfile.ZipFile(path) as archive:
        names = archive.namelist()
        require(len(names) == len(set(names)) and names.count(member) == 1, "unique archive members")
        raw = archive.read(member)
        original = identities.parse(raw, member_sha256, identities.ARCHIVE_HEADERS)
        return verify(requested, original, names, archive.read, associated_run_at)

