"""Check the retained Bovada boards against both official club schedules. No forecast joins."""
import csv
import io
import json
from collections import defaultdict
from datetime import datetime, timezone
from zipfile import ZipFile

from alternate_bovada_editions import ledgers, utc
from day0_forward import HERE, csv_report, local, source

KEY = ("capture_utc", "response_sha256", "original_url", "request_utc", "retrieved_utc")
SIDES = {(name, side) for name, pair in (("Moneyline", "AH"), ("Puck Line", "AH"), ("Total", "OU"))
         for side in pair}


def index():
    receipts = json.loads(local(HERE/"gs_v13_receipts.json",
                               "db8a42eca28e8302457b2dcd2aa72cb4427f78160dd719ce116d5d0c42b9929e"))
    both = defaultdict(dict)
    with ZipFile(HERE/"gs_v13_clubs.zip") as z:
        for meta in receipts:
            path = meta["file"]
            club, year = path.removesuffix(".json").split("_")
            data = source.checked(z.read(path), meta["sha256"])
            for g in json.loads(data)["games"]:
                if g["gameType"] not in (2, 3):
                    continue
                gid = str(g["id"])
                a, h = g["awayTeam"]["abbrev"], g["homeTeam"]["abbrev"]
                assert str(g["season"]) == str(int(year)-1)+year
                assert club in (a, h) and club not in both[gid]
                both[gid][club] = (g["gameDate"], g["startTimeUTC"], a, h, g["gameType"])
    raw = local(HERE/"historical_market_recovery_index.csv",
                "604a13e8975fc72729fded2796e6bb439f95ecf2be4606d22f7d0dd3da3a0861")
    table = list(csv.DictReader(io.StringIO(raw.decode())))
    assert len(both) == len(table) == 4198 and set(both) == {r["game_id"] for r in table}
    dates = defaultdict(dict)
    for r in table:
        gid = r["game_id"]
        clubs = both[gid]
        assert len(clubs) == 2 and len(set(clubs.values())) == 1
        info = next(iter(clubs.values()))
        assert info == (r["date"], r["start_time_utc"], r["away_abbr"], r["home_abbr"], int(gid[4:6]))
        dates[r["date"]][gid] = r
    return dates


def verified_sides(cache):
    # Re-read the private raw responses and retrieval records. No network fallback.
    for name, data in ledgers(cache):
        assert (HERE/name).read_text(encoding="utf8") == data
    raw = local(HERE/"alternate_bovada_sides.csv",
                "e68c5491a42e59b2a229506f8873ea9d0801428a8adef94a85f322ce0e0cd79d")
    groups = defaultdict(list)
    for r in csv.DictReader(io.StringIO(raw.decode())):
        groups[(r["league_date"], tuple(r[k] for k in KEY), r["game_id"])].append(r)
    assert len(groups) == 264
    return groups


def board(rows, official):
    for k in (*KEY, "book_event_id", "book_start_ms", "game_id", "league_date", "game_start_utc",
              "away", "home", "edition", "population"):
        assert len({r[k] for r in rows}) == 1
    assert len(rows) == 6 and {(r["market"], r["side"]) for r in rows} == SIDES
    r = rows[0]
    assert (r["away"], r["home"], r["league_date"], r["game_start_utc"], r["game_id"]) == (
        official["away_abbr"], official["home_abbr"], official["date"], official["start_time_utc"], official["game_id"])
    start = datetime.fromisoformat(r["game_start_utc"])
    book = datetime.fromtimestamp(int(r["book_start_ms"])/1000, timezone.utc)
    assert abs((start-book).total_seconds()) <= 3600 and utc(r["capture_utc"]) < min(start, book)
    return r


def classify(expected, batches):
    first = min(datetime.fromisoformat(g["start_time_utc"]) for g in expected.values())
    selected, early, complete = {}, set(), []
    for key, games in sorted(batches.items()):
        assert games.keys() <= expected.keys()
        for gid, row in games.items():
            if row["edition"] == "selected":
                assert gid not in selected
                selected[gid] = key
        if utc(key[0]) >= first:
            continue
        early.update(games)
        if games.keys() == expected.keys():
            complete.append(key)
    assert set(selected) == {gid for games in batches.values() for gid in games}
    if complete:
        assert set(selected) == set(expected)
        assert len({k[0] for k in complete}) == len(complete)
    return first, selected, early, complete


def render(cache):
    schedule = index()
    grouped = defaultdict(lambda: defaultdict(dict))
    for (day, key, gid), rows in verified_sides(cache).items():
        grouped[day][key][gid] = board(rows, schedule[day][gid])
    assert set(grouped) <= set(schedule)
    coverage, receipts, sides = [], [], []
    for day, expected in sorted(schedule.items()):
        first, selected, early, complete = classify(expected, grouped[day])
        state = "COMPLETE" if complete else "PARTIAL" if selected else "NO_RETAINED_BOARD"
        for gid, key in selected.items():
            assert grouped[day][key][gid]["population"] == ("complete_date" if complete else "partial_date")
        example = next(iter(expected))
        assert all(gid[:6] == example[:6] for gid in expected)
        base = dict(date=day, season=expected[example]["season_label"], game_type=example[4:6],
                    scheduled=len(expected), first_utc=first.isoformat())
        coverage.append(dict(**base, status=state, individual=len(selected), before_first=len(early),
                             missing_at_first=len(expected)-len(early), selected_responses=len(set(selected.values())),
                             complete_responses=len(complete)))
        for key in complete:
            games = grouped[day][key]
            info = dict(**base, **dict(zip(KEY, key)), latest_complete=int(key == complete[-1]),
                        minutes_before_first=(first-utc(key[0])).total_seconds()/60,
                        selected_games=sum(k == key for k in selected.values()))
            receipts.append(info)
            if key == complete[-1]:
                for gid, row in sorted(games.items()):
                    sides.append(dict(date=day, game_id=gid, **dict(zip(KEY, key)),
                                      book_event_id=row["book_event_id"], edition=row["edition"],
                                      original_selection=int(selected[gid] == key)))
    assert len(coverage) == 678 and len(sides) == 168 == len({r["game_id"] for r in sides})
    return {"nhl_club_clock_"+k+".csv": csv_report(rows)
            for k, rows in (("coverage", coverage), ("receipts", receipts), ("members", sides))}
