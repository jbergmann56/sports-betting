"""Outcome-blind source partition only. Never produces a history audit PASS."""
from collections import Counter, defaultdict
from datetime import date, datetime
from decimal import Decimal, InvalidOperation
import csv, hashlib, io, json, re
import nba_extension_identity_lineage as source

PROTOCOL = "NBA_HISTORY_SOURCE_PARTITION_V1"
ROUTES = ("FROZEN_REFERENCE_CONTENT", "EXTENSION_REFERENCE_CONTENT", "ESPN_CAPTURE_REQUIRED")
ESPN = re.compile(r"ESPN_SCOREBOARD:([0-9a-f]{16}|[0-9a-f]{64})")
EXTENSION_LABELS = {"ESPN_GAME_URL", "FROZEN_NOV11_SCRIPT_MANUAL_FINALS",
                    "2026-11-11_CROSS_VERIFIED_KP_SPORTS_AND_WHYNBA", "ARCHIVED_ESPN_20261110_FINALS"}

class UnsupportedSource(ValueError):
    pass

def require(ok, message):
    if not ok:
        raise ValueError(message)

def sha(raw):
    return hashlib.sha256(raw).hexdigest()

def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False)

def digest(value):
    return sha(canonical(value).encode())

def clock(value):
    require(isinstance(value, str), "recorded scoring-start clock")
    result = datetime.fromisoformat(value.replace("Z", "+00:00"))
    require(result.utcoffset() is not None, "recorded scoring-start timezone")
    return result

def score(value):
    require(isinstance(value, str) and value and value == value.strip(), "reference score syntax")
    try:
        result = Decimal(value)
    except InvalidOperation as error:
        raise ValueError("reference score syntax") from error
    require(result.is_finite() and result >= 0 and result == result.to_integral_value(),
            "finite nonnegative integral reference score")
    return int(result)

def parse(raw, expected, name):
    require(isinstance(raw, bytes) and re.fullmatch("[0-9a-f]{64}", expected or "") and
            sha(raw) == expected, name + " byte pin")
    reader = csv.reader(io.StringIO(raw.decode("utf-8-sig")))
    try:
        header = next(reader)
    except StopIteration:
        raise ValueError("empty " + name)
    require(header == source.HEADERS, name + " schema")
    rows = []
    for values in reader:
        require(len(values) == len(header), name + " row width")
        row = dict(zip(header, values))
        day = date.fromisoformat(row["date"])
        require(day.isoformat() == row["date"] and
                all(row[k] and row[k] == row[k].strip() for k in ("away", "home", "season", "source")),
                name + " identity")
        require(source.team(row["away"]) != source.team(row["home"]) and
                row["game_key"] == row["date"] + "|" + row["away"] + "|" + row["home"],
                name + " canonical key")
        year = day.year if day.month >= 8 else day.year - 1
        require(row["season"] == str(year) + "/" + str(year+1), name + " season")
        require(row["holdout_flag"] in {"True", "False"} and
                row["market_model_eligible"] in {"True", "False"}, name + " flag representation")
        score(row["away_score"]); score(row["home_score"])
        rows.append(row)
    require(rows, "empty " + name)
    require(len({r["game_key"] for r in rows}) == len(rows) and
            len({source.identity(r) for r in rows}) == len(rows), name + " duplicate identities")
    return rows

def content(row):
    return dict(date=row["date"], season=row["season"],
                away=source.team(row["away"]), home=source.team(row["home"]),
                away_score=score(row["away_score"]), home_score=score(row["home_score"]),
                source=row["source"], original_game_id=row["original_game_id"],
                holdout_flag=row["holdout_flag"], market_model_eligible=row["market_model_eligible"])

def partition(history_bytes, reference_bytes, expected_pins, reference_records, *,
              slate_date, history_last, scoring_start, candidate_context_sha256):
    require(set(reference_bytes) == {"base", "extension"} and
            set(expected_pins) == {"history", "base", "extension"} and
            set(reference_records) == {"base", "extension"}, "exact source collections")
    require(re.fullmatch("[0-9a-f]{64}", candidate_context_sha256 or ""), "candidate context digest")
    target = date.fromisoformat(slate_date)
    require(target.isoformat() == slate_date, "canonical target date")
    start = clock(scoring_start)
    history = parse(history_bytes, expected_pins["history"], "history")
    refs = {kind:parse(reference_bytes[kind], expected_pins[kind], kind)
            for kind in ("base", "extension")}
    require(all(row["date"] < slate_date for row in history), "strict prior-slate history")
    latest = max(r["date"] for r in history)
    require(latest == history_last and 0 < (target-date.fromisoformat(latest)).days <= 7,
            "history recency")
    records = {}
    for kind in ("base", "extension"):
        record = reference_records[kind]
        require(isinstance(record, dict) and set(record) == {"artifact_sha256", "recorded_available_at", "record_reference_sha256"},
                "recorded reference schema")
        require(record["artifact_sha256"] == expected_pins[kind] and
                re.fullmatch("[0-9a-f]{64}", record["record_reference_sha256"] or ""),
                "recorded reference byte binding")
        require(clock(record["recorded_available_at"]) <= start, "reference recorded after scoring start")
        records[kind] = dict(record)
    base = {source.identity(row):row for row in refs["base"]}
    require(not any(ESPN.fullmatch(row["source"]) for row in refs["base"]), "base reference source scope")
    # The pinned extension reference is a complete prior input; only its non-base,
    # non-scoreboard rows define the separately investigated extension scope.
    extension = {}
    for row in refs["extension"]:
        if ESPN.fullmatch(row["source"]):
            continue
        key = source.identity(row)
        if key in base:
            require(content(row) == content(base[key]), "overlapping base reference conflict")
        else:
            require(source.label(row["source"]) in EXTENSION_LABELS, "unsupported extension reference label")
            extension[key] = row
    require(extension, "empty extension reference scope")
    mapped = []
    scoreboard_ids = set()
    counts = Counter()
    aliases = Counter()
    for row in history:
        key = source.identity(row)
        scoreboard = ESPN.fullmatch(row["source"])
        if scoreboard:
            require(key not in base and key not in extension, "scoreboard/reference route overlap")
            require(re.fullmatch("ESPN-[0-9]+", row["original_game_id"]) and
                    row["original_game_id"] not in scoreboard_ids, "unique scoreboard event ID")
            require(row["holdout_flag"] == row["market_model_eligible"] == "False", "scoreboard builder flags")
            scoreboard_ids.add(row["original_game_id"])
            route = "ESPN_CAPTURE_REQUIRED"
            match = dict(capture_prefix=scoreboard.group(1), provider_event_id=row["original_game_id"][5:])
        else:
            choices = [("base", base[key])] if key in base else [("extension", extension[key])] if key in extension else []
            if not choices:
                raise UnsupportedSource("unmapped non-ESPN source; no history report")
            kind, original = choices[0]
            require(content(row) == content(original), "reference content/claim mismatch")
            route = "FROZEN_REFERENCE_CONTENT" if kind == "base" else "EXTENSION_REFERENCE_CONTENT"
            match = dict(reference=kind, reference_sha256=expected_pins[kind],
                         reference_record_sha256=records[kind]["record_reference_sha256"])
            if row["game_key"] != original["game_key"]:
                aliases[route] += 1
        counts[route] += 1
        mapped.append(dict(game_key=row["game_key"], identity=list(key), route=route,
                           row_content_sha256=digest(content(row)), source=match))
    context = dict(candidate_context_sha256=candidate_context_sha256, slate_date=slate_date,
                   history_last=history_last, scoring_start=scoring_start,
                   source_sha256=dict(expected_pins), recorded_reference_evidence=records)
    proof = canonical(dict(protocol=PROTOCOL, context=context, context_sha256=digest(context),
                           rows=sorted(mapped,key=lambda row:row["game_key"]),
                           status="PARTITION_MAPPED_NOT_AUTHENTICATED",
                           full_history_report_eligible=False,
                           reference_content_is_not_provider_authentication=True,
                           recorded_availability_is_not_independent_clock_authentication=True)).encode()
    return dict(private_partition_bytes=proof,
                summary=dict(protocol=PROTOCOL, history_rows=len(history),
                    routes={kind:counts[kind] for kind in ROUTES},
                    documented_aliases={kind:aliases[kind] for kind in ROUTES},
                    partition_sha256=sha(proof), context_sha256=digest(context),
                    status="PARTITION_MAPPED_NOT_AUTHENTICATED", full_history_report_eligible=False,
                    raw_source_checks_executed=0, actual_model_evaluations=0,
                    new_admissions=0, certified_untouched=0),
                limitation="Partition/content and recorded-reference consistency only. No history_availability report, provider authentication, snapshot source/run verification or admission.")

