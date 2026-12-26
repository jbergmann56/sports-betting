"""N25-02. Read only the pinned snapshot. Never execute archived code."""
import csv
import hashlib
import io
import json
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
from zipfile import ZipFile
from zoneinfo import ZoneInfo

ARCHIVE = "09a2c9837121da564771beea093705cbe406bf790ebf6cea07708f44699813ef"
LANES = {
    "r3": ("NBA_AUTHORITATIVE_R3_20261029", "402f6b0e9a31f5299e575544b25f6b5c8adab32177b6ea219e52c327047a61c2"),
    "r4": ("NBA_PREVIOUS_PRODUCTION_R4_20261030", "15d31a2975eaf524f63788ad5202b435af6d6735942ab6e54145257a027e5529"),
}
DAY = "2026-11-06"
ZONE = ZoneInfo("America/Chicago")
MARKETS = ("Moneyline", "Spread", "Total")


def check(ok, reason):
    if not ok:
        raise ValueError(reason)


def digest(data):
    return hashlib.sha256(data).hexdigest()


def utc(value):
    t = datetime.fromisoformat(value.replace("Z", "+00:00"))
    check(t.utcoffset() is not None, "naive time")
    return t.astimezone(timezone.utc)


def rows(data, fields):
    reader = csv.DictReader(io.StringIO(data.decode("utf-8-sig"), newline=""))
    check(all(reader.fieldnames.count(k) == 1 for k in fields), "schema")
    for r in reader:
        check(None not in r and all((r[k] or "").strip() for k in fields), "incomplete")
        yield tuple(r[k] for k in fields)


def index_quotes(records):
    events, seen = {}, set()
    for sport, event, away, home, start, captured, live, pre in records:
        start, captured = utc(start), utc(captured)
        key = (start.astimezone(ZONE).date().isoformat(), away, home)
        check(key[0] == DAY and sport == "NBA" and away != home, "identity")
        check(event not in seen and key not in events, "ambiguous quote")
        check((live, pre) == ("False", "True") and captured < start, "pregame")
        events[key] = (captured, start)
        seen.add(event)
    check(events, "empty board")
    return events


def audit_lane(records, label, events):
    keys, times, delays, leads, tags = set(), set(), [], [], Counter()
    expected = {(*game, market) for game in events for market in MARKETS}
    for date, away, home, market, release, frozen, tag in records:
        key = date, away, home, market
        check(key in expected and key not in keys and release == label, "lane identity")
        capture, start = events[key[:3]]
        freeze = utc(frozen)
        check(capture <= freeze < start, "clock order")
        keys.add(key)
        tags[tag] += 1
        times.add(freeze.isoformat())
        delays.append((freeze - capture).total_seconds())
        leads.append((start - freeze).total_seconds())
    check(keys == expected, "market coverage")
    return dict(rows=len(keys), recorded_label=label, freeze_utc=sorted(times),
                quote_source=dict(tags), ordered_rows=len(leads),
                capture_to_freeze_seconds=[min(delays), max(delays)],
                freeze_to_start_seconds=[min(leads), max(leads)])


def audit(path):
    raw = Path(path).read_bytes()
    check(digest(raw) == ARCHIVE, "archive hash")
    pins, lanes = {}, {}
    with ZipFile(io.BytesIO(raw)) as z:
        def read(name, expected=None):
            check(z.namelist().count(name) == 1, "archive member")
            data = z.read(name)
            pins[name] = digest(data)
            check(expected is None or pins[name] == expected, "forecast hash")
            return data

        manifest = json.loads(read("report/manifest.json"))
        script = read("scripts/score_nba_current.py").decode()
        history = "NBA_R4_history_through_20261105.csv"
        check(history in script and "'--production-history',str(history)" in script
              and "'--challenger-history',str(history)" in script, "history reference")
        board = index_quotes(rows(read("quotes/nba_game_lines.csv"),
                                  "sport event_id away home start_utc captured_utc live pregame".split()))
        check(len(board) == 9, "ledger game count")
        for lane, (label, pin) in LANES.items():
            data = read(f"scoring/nba_{lane}_full.csv", pin)
            fields = "Date Away Home Market Release Frozen_UTC Quote_Source".split()
            lanes[lane] = audit_lane(rows(data, fields), label, board)
        retained = any(Path(n).name == history for n in z.namelist())
    return dict(archive_sha256=ARCHIVE, archive_bytes=len(raw), member_sha256=pins,
                batch="FIVE_SPORT_20261106_AFTERNOON_V1", local_date=DAY,
                manifest_created_utc=utc(manifest["created_utc"]).isoformat(),
                model_source_pointer=manifest["source_model_library_ids"]["NBA_R4"],
                history_reference=history, history_member_present=retained,
                distinct_board_event_ids=len(board), matched_games=len(board),
                paired_keys_by_market={k: len(board) for k in MARKETS},
                captures_utc=dict(Counter(c.isoformat() for c, _ in board.values())),
                starts_utc=dict(Counter(s.isoformat() for _, s in board.values())),
                lanes=lanes, authenticated_input_chronology=False,
                new_admissions=0, outcomes_evaluated=0)


def validate(path):
    result = audit(path)
    check(result == audit(path), "replay")
    quote = ("NBA", "1", "A", "B", "2026-11-07T00:00:00Z",
             "2026-11-06T22:00:00Z", "False", "True")
    board = index_quotes([quote])
    sample = [(DAY, "A", "B", m, "L", "2026-11-06T16:00:00-06:00", "test")
              for m in MARKETS]
    check(audit_lane(sample, "L", board)["capture_to_freeze_seconds"] == [0, 0],
          "offset equality")
    cases = {
        "duplicate event": lambda: index_quotes([quote, quote]),
        "duplicate matchup": lambda: index_quotes([quote, (quote[0], "2", *quote[2:])]),
        "live": lambda: index_quotes([(*quote[:6], "True", "False")]),
        "missing market": lambda: audit_lane(sample[:-1], "L", board),
        "duplicate market": lambda: audit_lane(sample + sample[:1], "L", board),
        "wrong label": lambda: audit_lane(sample, "X", board),
        "wrong home": lambda: audit_lane([(DAY, "A", "C", *sample[0][3:]), *sample[1:]], "L", board),
    }
    for name, t in [("tip", quote[4]), ("before quote", "2026-11-06T21:59:59Z"),
                    ("naive", "2026-11-06T22:01:00")]:
        cases[name] = lambda t=t: audit_lane([(*sample[0][:5], t, "test"), *sample[1:]], "L", board)
    for name, case in cases.items():
        try:
            case()
        except ValueError:
            continue
        raise AssertionError(name)
    result["synthetic_rejections"] = sorted(cases)
    return result
