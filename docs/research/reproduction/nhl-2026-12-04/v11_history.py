"""Original V11 files and window-level evidence. No grading or new quotes."""
from collections import defaultdict
from contextlib import closing
from datetime import datetime
from hashlib import sha256
from pathlib import Path
from zipfile import ZipFile
import json
import sqlite3

import v11_features as f
from v11_features import HERE, local, records, csv_report, write_once, sel

PLAN = "1f40dcd6a14959865d30a10d45a0ebcc53834bf03cc91109f0c30bff50c813f0"
URL = "https://api-web.nhle.com/v1/score/"
NATIVE = "NHL_NATIVE_HTTP_CAPTURE"
USER = "USER_SUPPLIED_NHL_JSON_UNVERIFIED"
STAGED = "ARCHIVED_STAGING"
DAYS = {"14":"14","15":"15_to_16","16":"15_to_16","17":"17_UPDATED","18":"18"}


def digest(data):
    return sha256(data).hexdigest()


def identity(r):
    return r["date"],r["away"],r["home"]


def parse_csv(data,prior):
    result = f.unique(records(data),identity)
    if any(result.get(k)!=r for k,r in prior.items()):
        raise ValueError("Staging overlap mismatch")
    return {k:r for k,r in result.items() if k not in prior}


def compare_feed(feed,day,rows):
    if feed["currentDate"]!=day:
        raise ValueError("Wrong date")
    games = f.unique(feed["games"],lambda g:str(g["id"]))
    assert len(games)==len(rows)
    for r in rows:
        g = games[r["official_id"]]
        assert g["gameState"] in ("FINAL","OFF") and g["gameType"]==2
        assert (day,g["awayTeam"]["abbrev"],g["homeTeam"]["abbrev"])==identity(r)
        assert (str(g["awayTeam"]["score"]),str(g["homeTeam"]["score"]),g["gameOutcome"]["lastPeriodType"])==(
            r["away_goals"],r["home_goals"],r["outcome"])


def sog_changes(before,after):
    def remove(feed):
        return {(g["id"],team):g[team].pop("sog",None)
                for g in feed["games"] for team in ("awayTeam","homeTeam")}
    a,b = remove(before),remove(after)
    if before!=after or a.keys()!=b.keys():
        raise ValueError("Other score feed changes")
    return sum(a[k]!=b[k] for k in a)


def captured(r,h,day,issued):
    assert r["sha256"]==h and r["source"]==URL+day
    a,b,c = map(datetime.fromisoformat,[r["request_started_utc"],r["captured_utc"],issued])
    if not (a.tzinfo and b.tzinfo and c.tzinfo and a<=b<c):
        raise ValueError("Invalid receipt chronology")
    return r["captured_utc"]


def imports(root,raw,rows,times):
    source = defaultdict(list)
    for r in rows:
        source[r["raw_sha"]].append(r)
    assert len([k for k,v in source.items() if v[0]["evidence"]!=NATIVE])==12
    archive = sel.DB.parent/"nhl_inline/v11/NHL_BETSHEET_AUTHORITY_V11.zip"
    assert digest(archive.read_bytes())==f.b.ARCHIVE
    seen,ledger = {},{}
    for h,part in sorted(source.items(),key=lambda entry:min(identity(x) for x in entry[1])):
        evidence, = {x["evidence"] for x in part}
        dates = sorted({x["date"] for x in part})
        day = dates[0]
        rec = dict(first=day,last=dates[-1],source_games=len(part),evidence=evidence,raw_sha256=h,
                   imported="|".join(sorted(times[h])),captured="",receipt_sha256="",source="",parser_sha256="",
                   later_received="",later_sha256="",sog_changes="",clock="IMPORT_ONLY")
        ledger[h] = rec
        if evidence==STAGED:
            member = "data/current_results.csv" if seen else "fixtures/2026-11-23/results.csv"
            with ZipFile(archive) as z:
                data = z.read("NHL_BETSHEET_AUTHORITY_V11/"+member)
            assert digest(data)==h
            inc = parse_csv(data,seen)
            assert len(inc)==len(part)
            for r in part:
                line = inc[identity(r)]
                assert all(r[k]==v for k,v in line.items())
            rec.update(source=member,overlap=len(seen))
            seen.update(inc)
            continue
        assert len(dates)==1 and {r["source"] for r in part}=={URL+day}
        if evidence==NATIVE:
            data = raw[h]
            assert digest(data)==h
            compare_feed(json.loads(data),day,part)
            rec.update(source=URL+day,clock="NATIVE_IMPORT")
            continue
        assert evidence==USER
        folder = root/("NHL-Dec05" if day>="2026-12-03" else "NHL-Dec03-04")
        file = folder/"finals"/(day+".json")
        rec["source"] = file.relative_to(root).as_posix()
        data = file.read_bytes()
        history = folder/"history/receipts"/day
        assert digest(data)==h and data==(history/(h+".json")).read_bytes()
        parser = (history/(h+".receipt.json")).read_bytes()
        proof = json.loads(parser)
        assert proof["source"]==URL+day and proof["sha256"]==h and proof["date"]==day
        assert proof["evidence"]==USER and proof["finals"]==proof["inserted"]==len(part)
        rec["parser_sha256"] = digest(parser)
        compare_feed(json.loads(data),day,part)
        companion = file.with_suffix(".json.receipt.json")
        if companion.exists():
            meta = companion.read_bytes()
            rec.update(captured=captured(json.loads(meta),h,day,min(times[h])),receipt_sha256=digest(meta),
                       clock="SEPARATE_RECEIPT")
        later = root/"NHL_V11_ARCHIVED_CHECK_20261229T1702Z"
        receipt = json.loads((later/(day+".receipt")).read_bytes())
        current = (later/(day+".json")).read_bytes()
        assert receipt["url"]==URL+day and receipt["sha256"]==digest(current)
        assert datetime.fromisoformat(receipt["received"])>max(map(datetime.fromisoformat,times[h]))
        compare_feed(json.loads(current),day,part)
        rec.update(later_received=receipt["received"],later_sha256=digest(current),
                   sog_changes=sog_changes(json.loads(data),json.loads(current)))
    assert len(seen)==384
    return ledger


def window(history,team,day):
    rows = sorted((r for r in history if team in identity(r)[1:]),key=identity,reverse=True)
    if len(rows)<10 or len({r["date"] for r in rows})!=len(rows) or rows[0]["date"]>=day:
        raise ValueError("Invalid team history")
    return rows[:10]


def price(value):
    return 100 if value=="EVEN" else int(value)


def compare_lines(lines,g,names):
    a,b = g["quote_away"],g["quote_home"]
    assert g["book_display_time"]==lines[1] and g["book_display_timezone"]=="America/Chicago"
    assert [names[g["away"]],names[g["home"]]]==lines[12:14]
    for i,q in enumerate((a,b)):
        assert q==dict(ml_price=price(lines[6+i]),pl_line=float(lines[2+2*i]),pl_price=price(lines[3+2*i]),
                       total_side="OU"[i],total_price=price(lines[9+2*i]),total_line=float(lines[8+2*i].split()[1]))
        assert lines[8+2*i].split()[0].upper()==q["total_side"]
    assert a["total_line"]==b["total_line"] and a["pl_line"]==-b["pl_line"]


NAMES = dict(pair.split("=",1) for pair in (
    "BUF=Buffalo Sabres|OTT=Ottawa Senators|FLA=Florida Panthers|PHI=Philadelphia Flyers|"
    "EDM=Edmonton Oilers|MTL=Montreal Canadiens|UTA=Utah Mammoth|COL=Colorado Avalanche|"
    "VAN=Vancouver Canucks|SJS=San Jose Sharks|CAR=Carolina Hurricanes|CBJ=Columbus Blue Jackets|"
    "CGY=Calgary Flames|BOS=Boston Bruins|NYR=New York Rangers|NJD=New Jersey Devils|"
    "TBL=Tampa Bay Lightning|PIT=Pittsburgh Penguins|LAK=Los Angeles Kings|DET=Detroit Red Wings|"
    "SEA=Seattle Kraken|NSH=Nashville Predators|TOR=Toronto Maple Leafs|MIN=Minnesota Wild|"
    "WPG=Winnipeg Jets|STL=St. Louis Blues|NYI=New York Islanders|WSH=Washington Capitals|"
    "DAL=Dallas Stars|ANA=Anaheim Ducks|VGK=Vegas Golden Knights").split("|"))


def quote_audit(root,raw,paths,e):
    day = e["date"]
    path = root/("NHL_BETSHEET_2026-12-"+DAYS[day[-2:]])/e["path"]
    assert digest(path.read_bytes())==e["receipt_sha256"]
    prefix = e["path"].removesuffix("native/daily_receipt.json")
    files = {k[len(prefix):]:v for k,v in paths.items() if k.startswith(prefix)}
    def doc(k):
        return json.loads(raw[files[k]])
    meta = doc("paste_run_receipt.json")
    schedule = doc("paste_intake/schedule.json")
    assert meta["quote_status"]=="USER_PASTED_UNAUTHENTICATED" and not meta["live_certified"]
    assert meta["schedule_sha256"]==files["paste_intake/schedule.json"]
    paste = (path.parents[1]/"paste_intake/raw.txt").read_bytes()
    assert digest(paste)==files["paste_intake/raw.txt"]==meta["raw_sha256"]
    assert files["paste_intake/board.json"]==meta["board_sha256"]==files["native/intake/raw.json"]
    intake = doc("native/intake/receipt.json")
    assert intake["date_ct"]==meta["date"]==schedule["date_ct"]==day
    assert intake["source_kind"]=="normalized" and intake["observed_utc"] is None
    assert intake["quote_status"]=="SAVED_INPUT_UNVERIFIED" and intake["raw_sha256"]==meta["board_sha256"]
    assert intake["normalized_sha256"]==files["native/intake/board.json"]==e["board_sha256"]
    board = doc("native/intake/board.json")
    lines = [x.strip() for x in paste.decode("utf-8-sig").splitlines() if x.strip()]
    offsets = [i for i,v in enumerate(lines) if v=="12/"+day[-2:]+"/2026"]
    assert len(offsets)==len(board)==int(e["games"])==intake["accepted_games"]
    by_names = {tuple(lines[i+12:i+14]):i for i in offsets}
    assert len(by_names)==len(offsets)==len({g["game_id"] for g in board})
    for g,src in zip(board,doc("paste_intake/board.json"),strict=True):
        idx = by_names[NAMES[g["away"]],NAMES[g["home"]]]
        match, = [s for s in schedule["games"] if (s["away"],s["home"])==(g["away"],g["home"])]
        if day!="2026-12-18":
            assert str(src.pop("official_game_id"))==str(match["official_game_id"])
        assert match["start_utc"]==g["schedule_start_utc"] and match["state"]=="PRE"
        assert all(g[k]==v for k,v in src.items())
        assert g["event_id"]==g["game_id"]=="NHL:"+day+":"+g["away"]+"@"+g["home"]
        assert g["quote_last_modified_utc"] is None and g["event_last_modified_utc"] is None
        assert datetime.fromisoformat(intake["ingested_utc"])<datetime.fromisoformat(g["start_utc"])
        compare_lines(lines[idx:idx+14],g,NAMES)
    return board,dict(date=day,games=len(board),ml=2*len(board),pl=2*len(board),ou=2*len(board),
        schedule_time=schedule["captured_utc"],ingested=intake["ingested_utc"],book_observed="UNVERIFIED",
        book_received="UNVERIFIED",book_ids=0,book_responses=0,eligible=0,paste_sha256=digest(paste),
        paste_receipt_sha256=files["paste_run_receipt.json"],input_sha256=meta["board_sha256"],
        normalized_sha256=e["board_sha256"],intake_sha256=files["native/intake/receipt.json"])


def run(home):
    if not __debug__:
        raise RuntimeError("Assertions required")
    local(HERE.parents[1]/"decisions/2026-12-29-nhl-v11-history-protocol.md",PLAN)
    root = home/"Documents/ChatGPT/Gambling/outputs"
    selected = {r["receipt_sha256"] for r in records(local(HERE/"v11_boards_transfer.csv",f.TRANSFER))}
    editions = [r for r in records(local(HERE/"v11_boards_editions.csv",f.EDITION)) if r["receipt_sha256"] in selected]
    assert len(editions)==len(selected)==5
    official = f.official()
    quotes,positions,times,previous = [],[],{},{}
    versions = {}
    with closing(sqlite3.connect(sel.DB.as_uri()+"?mode=ro",uri=True)) as db:
        raw,_,_ = sel.catalog(db)
        f.b.assets(db,raw)
        for e in editions:
            paths = dict(db.execute("SELECT stage_path,source_sha256 FROM md_run_inputs WHERE run_id=?",(e["run_id"],)))
            prefix = e["path"].removesuffix("daily_receipt.json")
            files = {k[len(prefix):]:v for k,v in paths.items() if k.startswith(prefix)}
            day = e["date"]
            f.verify_history(raw,files,day,json.loads(raw[e["receipt_sha256"]]),official)
            with closing(sqlite3.connect(":memory:")) as c:
                c.deserialize(raw[files["state_snapshot/nhl.sqlite"]])
                c.execute("PRAGMA trusted_schema=OFF")
                c.execute("PRAGMA query_only=ON")
                stamps = dict(c.execute("SELECT sha,imported_utc FROM imports WHERE kind='results'"))
                for h,t in stamps.items():
                    assert t is not None
                    times.setdefault(h,set()).add(t)
            rows = records(raw[files["run/asof/result_provenance.csv"]])
            lookup = f.unique(rows,identity)
            for k,v in previous.items():
                assert all(lookup[k][name]==val for name,val in v.items() if name!="raw_sha")
                if lookup[k]["raw_sha"]!=v["raw_sha"]:
                    assert day=="2026-12-17" and v["date"]=="2026-12-15" and v["evidence"]==NATIVE
            for k,v in lookup.items():
                versions[k,v["raw_sha"]] = v
            previous = lookup
            board,receipt = quote_audit(root,raw,paths,e)
            quotes.append(receipt)
            for g in board:
                for team in [g["away"],g["home"]]:
                    for rank,r in enumerate(window(rows,team,day),1):
                        positions.append(dict(game=g["game_id"],team=team,rank=rank,
                            prior_id=official[identity(r)][0],date=r["date"],source=r["raw_sha"],imported=stamps[r["raw_sha"]]))
        ledger = imports(root,raw,versions.values(),times)
        early,late = sorted((h for h,v in ledger.items() if v["first"]=="2026-12-15"),key=lambda h:min(times[h]))
        ledger[early]["sog_changes"] = sog_changes(json.loads(raw[early]),json.loads(raw[late]))
        ledger[early]["later_sha256"] = late
        batches = list(db.execute("SELECT batch_id,count(*) FROM market_quotes WHERE sport='NHL' "
                                  "GROUP BY 1 ORDER BY 1"))
        assert all("202611" in x[0] for x in batches) and len(batches)==13 and sum(x[1] for x in batches)==708
        assert not db.execute("SELECT 1 FROM market_quotes WHERE sport='NHL' AND "
            "(batch_id GLOB '*2026121[45678]*' OR substr(quote_captured_utc,1,10) BETWEEN '2026-12-14' AND '2026-12-19' "
            "OR substr(received_utc,1,10) BETWEEN '2026-12-14' AND '2026-12-19') LIMIT 1").fetchone()
    for r in positions:
        r["clock"] = ledger[r["source"]]["clock"]
    assert len(positions)==700 and len({r["game"] for r in positions})==35
    summaries = []
    for n in (5,10):
        for kind in ["ALL","NATIVE_IMPORT","SEPARATE_RECEIPT","IMPORT_ONLY"]:
            part = [p for p in positions if p["rank"]<=n and kind in ("ALL",p["clock"])]
            summaries.append(dict(last=n,clock=kind,positions=len(part),unique_prior=len({p["prior_id"] for p in part}),
                forecasts_affected=len({p["game"] for p in part}),source_files=len({p["source"] for p in part})))
    return list(ledger.values()),summaries,positions,quotes


if __name__=="__main__":
    for name,data in zip(("imports","windows","positions","quotes"),run(Path.home()),strict=True):
        write_once("v11_history_"+name,csv_report(data))
