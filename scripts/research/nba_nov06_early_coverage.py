"""Descriptive prior-game counts on processed NBA histories. No score reads."""
import csv
import hashlib
import io
import json
from collections import Counter
from datetime import date
from pathlib import Path
from zipfile import ZipFile
PINS={"nov06":"09a2c9837121da564771beea093705cbe406bf790ebf6cea07708f44699813ef",
"nov07":"058914eb28849cedc4a376c1872622fd0b57bcb2864635d66691f76889ea7f2c"}
HISTORY_PINS={"production":"f6be177725c5e5899fb53622b84781ac1604c47932871ab6455598537cc3bf3d",
"R3_challenger":"682aef95d8b77438fdc178b6c3ca26c606a43fdc6e1eab6e9085a49966dcf499"}


def check(ok,message):
    if not ok: raise ValueError(message)


def digest(b):
    return hashlib.sha256(b).hexdigest()


def member(z,n):
    check(z.namelist().count(n)==1,"member")
    return z.read(n)


def identity_rows(data,fields):
    reader=csv.DictReader(io.StringIO(data.decode("utf-8-sig"),newline=""))
    check(all(reader.fieldnames.count(f)==1 for f in fields),"schema")
    return [{f:r[f] for f in fields} for r in reader]


def counts(history,board):
    cutoff="2026-11-06"
    known,keys=set(),set()
    teams=Counter()
    for r in history:
        day=date.fromisoformat(r["date"])
        check(day<date.fromisoformat(cutoff),"future history")
        key="|".join(r[k] for k in ["date","away","home"])
        check(r["game_key"]==key and key not in keys and r["away"]!=r["home"],"history key")
        keys.add(key);known.update((r["away"],r["home"]))
        if r["season"]=="2026/2027":
            teams.update((r["away"],r["home"]))
    seen_events,seen_games=set(),set()
    records=[]
    for r in board:
        key=(r["away"],r["home"])
        check(r["sport"]=="NBA" and r["away"]!=r["home"],"board sport")
        check(all(t in known for t in key),"unknown team")
        check(r["event_id"] and r["event_id"] not in seen_events and key not in seen_games,"board identity")
        seen_events.add(r["event_id"]);seen_games.add(key)
        a,h=teams[r["away"]],teams[r["home"]]
        records.append(dict(event_id=r["event_id"],away=r["away"],home=r["home"],
                            away_prior_games=a,home_prior_games=h))
    check(records,"empty board")
    allcounts=[r[k] for r in records for k in ["away_prior_games","home_prior_games"]]
    return dict(matchups=sorted(records,key=lambda x:x["event_id"]),
                games=len(records),team_appearances=len(allcounts),
                unique_teams=len({r[k] for r in records for k in ["away","home"]}),
                prior_min=min(allcounts),prior_max=max(allcounts),
                prior_histogram=dict(sorted(Counter(allcounts).items())),
                zero_prior=sum(x==0 for x in allcounts),
                first_ten_0_to_9_prior=sum(0<=x<=9 for x in allcounts),
                exactly_10_prior=sum(x==10 for x in allcounts),
                exactly_20_prior=sum(x==20 for x in allcounts),
                exactly_25_prior=sum(x==25 for x in allcounts),
                both_teams_first_ten=sum(r["away_prior_games"]<10 and r["home_prior_games"]<10 for r in records))


def audit(earlier,later):
    raw6,raw7=Path(earlier).read_bytes(),Path(later).read_bytes()
    check(digest(raw6)==PINS["nov06"] and digest(raw7)==PINS["nov07"],"archive pins")
    with ZipFile(io.BytesIO(raw6)) as z:
        q=member(z,"quotes/nba_game_lines.csv")
        board=identity_rows(q,["sport","event_id","away","home"])
    check(len(board)==9,"board count")
    lanes={}
    with ZipFile(io.BytesIO(raw7)) as z:
        for lane,pin in HISTORY_PINS.items():
            b=member(z,"NBA_R4_R3_SCORE/"+lane+"/NBA_HISTORY_THROUGH_OCT28.csv")
            check(digest(b)==pin,"history pin")
            rs=identity_rows(b,["game_key","date","season","away","home"])
            check(len(rs)==10347,"history rows")
            lanes[lane]=counts(rs,board)
    check(lanes["production"]==lanes["R3_challenger"],"lane identity/count disagreement")
    return dict(evidence_class="descriptive processed-history reference; original availability unauthenticated",
                archive_pins=PINS,history_pins=HISTORY_PINS,quote_board_sha256=digest(q),
                forecast_date="2026-11-06",season="2026/2027",history_rows_per_lane=10347,
                history_end="2026-11-05",lanes=lanes,lanes_agree=True,
                new_evaluation_games=0,new_reproduced_forecasts=0,new_certified_oos_games=0)


def validate(earlier,later):
    v=audit(earlier,later)
    check(v==audit(earlier,later),"repeat")
    board=[dict(sport="NBA",event_id="1",away="A",home="B")]
    def history(n):
        return [dict(game_key=f"2026-10-{i+1:02d}|A|B",date=f"2026-10-{i+1:02d}",
                     season="2026/2027",away="A",home="B") for i in range(n)]
    for n in [1,9,10,20,25]:
        c=counts(history(n),board)
        check(c["prior_min"]==c["prior_max"]==n and c["first_ten_0_to_9_prior"]==(2 if n<10 else 0),"boundary")
    zero=history(1);zero[0]["season"]="2025/2026"
    check(counts(zero,board)["zero_prior"]==2,"zero prior")
    cases=[(history(1)*2,board),(history(1),board*2),
           ([dict(game_key="2026-11-06|A|B",date="2026-11-06",season="2026/2027",away="A",home="B")],board),
           (history(1),[{**board[0],"away":"Alias"}])]
    for h,b in cases:
        try: counts(h,b)
        except ValueError: continue
        raise AssertionError("rejection")
    check(digest(Path(earlier).read_bytes())==PINS["nov06"] and digest(Path(later).read_bytes())==PINS["nov07"],"unchanged")
    v["tests"]=dict(deterministic=True,input_hashes_unchanged=True,positive_fixtures=6,negative_fixtures=4)
    return v
