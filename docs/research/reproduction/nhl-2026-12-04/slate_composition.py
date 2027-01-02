"""Schedule coverage only. No grading, results, new quotes or forecast selection."""
from collections import Counter, defaultdict
from datetime import date, datetime, timedelta
from hashlib import sha256
import io
import csv
from pathlib import Path
from zipfile import ZipFile

import nhl_club_clock as clock
import selected_game_boards as selected
from v11_selection import HERE, local, records, csv_report, write_once

PROTOCOL = "58ff3a3b527ea4952457a3e3b2297facfabbee0a7e872c7f84efe0ef1ad57e47"
PINS = {"coverage":"675408d2578b838de02702285d90e7fbec6259667ab0d8aca3e96d0500d2addd",
        "receipts":"623f3bef532ed3a4ada62019146cadf91908bee41a18be1cb29381cc9ab7c9b4",
        "members":"9fafd18bb6a0292c68d635758e2ce1f9b7bd0dee285fcce6f723235aed4f7930"}
BOARD = "11a4f17b90cf8e6d68317e279fc4b329c710a0ff1d4946c5b827c6357cfe65c5"
ARCHIVE = "cf369649bcd18e23375f5903d1bcb89d38db06e0208b00d4a5539d344913ab96"
MASTER = "9eeb84d9a7a201380aa6118c14bfa03b59330172ee6ddbc351041274c2cb341f"
SEASONS = ("2022-23","2023-24","2024-25")
GROUPS = dict(phase=("regular","playoffs"),feature=("week_1_7","later"),
              elapsed=("week_1_7","later"),weekday=("Mon_Fri","Sat_Sun"),
              size=("1_3","4_7","8_11","12_plus"),slot=("first","within_120","after_120"))
POOLS = ("scheduled","individual","complete","partial")


def week_map(archive):
    assert sha256(archive.read_bytes()).hexdigest()==ARCHIVE
    with ZipFile(archive) as z:
        data = z.read("outputs/nhl_rebuild_2025/NHL_DB_CLEAN_REBUILT_2025.csv")
    assert sha256(data).hexdigest()==MASTER
    result = {}
    for r in csv.DictReader(io.StringIO(data.decode("utf-8-sig"))):
        if r["season_label"] in SEASONS:
            k = r["game_id"]
            assert k not in result
            result[k] = (r["date"],r["away_abbr"],r["home_abbr"],int(r["analysis_week"]))
    return result


def size_band(n):
    if n<1:
        raise ValueError("Empty date")
    return GROUPS["size"][int(n>=4)+int(n>=8)+int(n>=12)]


def slot(seconds):
    if seconds<0:
        raise ValueError("Before first scheduled game")
    return GROUPS["slot"][int(seconds>0)+int(seconds>7200)]


def monday(day):
    return (day-timedelta(days=day.weekday())).isoformat()


def build(home):
    local(HERE.parents[1]/"decisions/2026-12-29-nhl-slate-composition-protocol.md",PROTOCOL)
    root = home/"Documents/ChatGPT/Gambling/outputs"
    schedule = clock.index()
    weeks = week_map(home/"Downloads/NHL_SEGMENT_CHAMPION_CHALLENGER_PACKAGE.zip")
    assert weeks.keys()=={g for day in schedule.values() for g in day}
    # Replay the schedule, the 264 editions and the original six-side selection separately.
    reports = clock.render(root)
    for key,pin in PINS.items():
        name = "nhl_club_clock_"+key+".csv"
        assert reports[name].encode()==local(HERE/name,pin)
    dates = {r["date"]:r for r in records(reports["nhl_club_clock_coverage.csv"].encode())}
    sides = selected.build(root)
    assert csv_report(sides).encode()==local(HERE/"selected_game_boards.csv",BOARD)
    selected_games = {r["game_id"]:r for r in sides}
    assert len({r["response_sha256"] for r in sides})==35
    potential = defaultdict(set)
    for r in records(local(HERE/"alternate_bovada_sides.csv",
                      "e68c5491a42e59b2a229506f8873ea9d0801428a8adef94a85f322ce0e0cd79d")):
        if clock.utc(r["capture_utc"])<datetime.fromisoformat(dates[r["league_date"]]["first_utc"]):
            potential[r["league_date"]].add(r["game_id"])
    rows,first_day = [],{}
    for day,slate in sorted(schedule.items()):
        meta = dates[day]
        d = date.fromisoformat(day)
        season = meta["season"]
        first = datetime.fromisoformat(meta["first_utc"])
        complete = meta["status"]=="COMPLETE"
        elapsed = 1+(d-first_day.setdefault(season,d)).days//7
        assert len(potential[day])==int(meta["before_first"])
        assert len(slate.keys() & selected_games.keys())==int(meta["individual"])
        assert complete==(len(potential[day])==len(slate))
        for gid,g in sorted(slate.items()):
            start = datetime.fromisoformat(g["start_time_utc"])
            regular = gid[4:6]=="02"
            when,a,h,w = weeks[gid]
            assert (when,a,h)==(day,g["away_abbr"],g["home_abbr"]) and w>=1
            board = selected_games.get(gid)
            if board:
                assert board["population"]==("complete_date" if complete else "partial_date")
                assert clock.utc(board["capture_utc"])<datetime.fromisoformat(board["cutoff_utc"])==(
                    first if complete else start)
            assert not complete or board
            rows.append(dict(season=season,date=day,game_id=gid,away=a,home=h,week=monday(d),
                phase="regular" if regular else "playoffs",analysis_week=w,elapsed_week=elapsed,
                feature="week_1_7" if regular and w<=7 else "later",
                elapsed="week_1_7" if regular and elapsed<=7 else "later",
                weekday="Sat_Sun" if d.weekday()>=5 else "Mon_Fri",size=size_band(len(slate)),
                slot=slot((start-first).total_seconds()),scheduled=1,individual=int(bool(board)),
                complete=int(complete),partial=int(bool(board) and not complete),
                start_utc=g["start_time_utc"],first_utc=meta["first_utc"],date_status=meta["status"],
                by_first=int(gid in potential[day])))
    assert len(rows)==4198 and len(dates)==678
    assert [sum(r[k] for r in rows) for k in POOLS]==[4198,218,168,50]
    return rows


def coverage(part):
    result = {}
    for pop in POOLS:
        members = [r for r in part if r[pop]]
        result[pop+"_games"] = len(members)
        result[pop+"_dates"] = len({r["date"] for r in members})
        if pop!="scheduled":
            result[pop+"_pct"] = 100*len(members)/len(part) if part else ""
    return result


def effective(counts):
    return sum(counts)**2/sum(n*n for n in counts) if sum(counts) else ""


def concentration(rows,pop):
    overall = Counter(r["week"] for r in rows)
    weeks = Counter(r["week"] for r in rows if r[pop])
    days = Counter(r["date"] for r in rows if r[pop])
    n = sum(weeks.values())
    deleted = {w:100*(n-weeks[w])/(len(rows)-size) for w,size in overall.items() if size<len(rows)}
    return dict(pool=pop,games=n,dates=len(days),weeks=len(weeks),schedule_weeks=len(overall),
        effective_dates=effective(list(days.values())),effective_weeks=effective(list(weeks.values())),
        max_week_games=max(weeks.values(),default=0),
        max_week_share_pct=100*max(weeks.values())/n if n else "",
        max_week=" ".join(sorted(w for w in weeks if weeks[w]==max(weeks.values()))),
        omit_min_pct=min(deleted.values(),default=""),omit_max_pct=max(deleted.values(),default=""))


def tables(rows):
    stats,blocks,gaps = [],[],[]
    for season in (*SEASONS,"all"):
        games = [r for r in rows if season in ("all",r["season"])]
        stats.append(dict(season=season,group="all",band="all",**coverage(games)))
        for field,bands in GROUPS.items():
            assert {r[field] for r in games}<=set(bands)
            for band in bands:
                part = [r for r in games if r[field]==band]
                stats.append(dict(season=season,group=field,band=band,**coverage(part)))
        for pop in POOLS:
            blocks.append(dict(season=season,**concentration(games,pop)))
        for band in GROUPS["size"]:
            part = [r for r in games if r["size"]==band]
            item = dict(season=season,size=band)
            for k,state in (("empty","NO_RETAINED_BOARD"),("partial","PARTIAL")):
                group = [r for r in part if r["date_status"]==state]
                item[k+"_dates"] = len({r["date"] for r in group})
                item[k+"_missing"] = sum(1-r["individual"] for r in group)
                item[k+"_need_by_first"] = sum(1-r["by_first"] for r in group)
            gaps.append(item)
    targets = [dict(game_id=r["game_id"],date=r["date"],season=r["season"],size=r["size"],
                    away=r["away"],home=r["home"],deadline=r["first_utc"],start=r["start_utc"],
                    status=r["date_status"],reason="LATE_ONLY" if r["individual"] else "ABSENT")
               for r in rows if not r["by_first"]]
    assert len(targets)==len({r["game_id"] for r in targets})
    return stats,blocks,gaps,targets


if __name__=="__main__":
    if not __debug__:
        raise RuntimeError("Enable verification")
    for name,result in zip(("coverage","blocks","gaps","targets"),tables(build(Path.home())),strict=True):
        write_once("slate_composition_"+name,csv_report(result))
