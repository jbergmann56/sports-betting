"""Source audit of the 2023 schema-selection sample. Never run a model or dispatch a segment."""
from collections import Counter, defaultdict
from datetime import date, datetime, timedelta
from decimal import Decimal as D
from hashlib import sha256
import json
from pathlib import Path
import sys
from zipfile import ZipFile

import champion_registry_lineage as reg
import early_boards as eb
import earlier_drive_fields as old
import oct23_revisions as oct23
import workbook_market_origins as wb
import nhl_club_clock as clubs
import edition_market_provenance as ep
from slate_composition import HERE, local, csv_report, write_once, monday

PLAN = "e81a6d485dce86c15bbc7dae01fc3f8702577227723668a38c002a7da6fd1cfc"
DRIVE = "b339b175e7e7fdb63f61c8f5bdc432d9a32eecd9484c0c484dd2002c2dc1f724"
SHEET = "1NuuKXsfCao6cbL1b9KbKbD94J8CKqBa4pjjJruqGsis"
MARKETS = {"ML":"ml","PL":"pl","OU":"total"}
FIELDS = {"ML":("ml_away","ml_home"),"PL":("pl_price_away","pl_price_home","pl_away"),
          "OU":("over_price","under_price","total_line")}
EXPECTED = {"ML":301,"PL":300,"OU":287}


def price_key(r,m):
    fields = FIELDS[m]
    if not all(r[k] for k in fields):
        assert not any(r[k] for k in fields)
        return None
    vals = tuple(D(r[k]) for k in fields)
    assert all(x.is_finite() for x in vals) and all(abs(x)>=100 for x in vals[:2])
    if m=="PL":
        assert abs(vals[2])==D("1.5")
    if m=="OU":
        assert vals[2]>0
    return vals


def state(r,m):
    pair = price_key(r,m)
    flags = ("over_roi_eligible","under_roi_eligible","total_line_eligible") if m=="OU" else (m.lower()+"_eligible",)
    assert all(r[k]==str(int(bool(pair))) for k in flags)
    if not pair:
        return "MISSING"
    if m=="OU" and pair[2]==int(r["total_goals"]):
        return "PRICED_PUSH"
    return "USED"


def check_selection(files,w):
    schedule = {gid:r for day in clubs.index().values() for gid,r in day.items() if gid[:4] in ("2022","2023")}
    clean = {str(r["game_id"]):r for r in w["games"] if r["season_end"] in (2023,2024)}
    base = [r for r in files[reg.BASE] if r["season_end"] in ("2023","2024")]
    assert len(schedule)==len(base)==len(clean)==2800 and set(schedule)==set(clean)=={r["game_id"] for r in base}
    games,counts = {},Counter()
    for r in base:
        gid = r["game_id"]
        year = int(r["season_end"])
        g,official = clean[gid],schedule[gid]
        assert int(gid[:4])==int(r["base_fit_through_season"])==year-1
        assert r["game_type"]==g["game_type"]=={"02":"R","03":"P"}[gid[4:6]]
        assert r["date"]==r["feature_cutoff_exclusive"]==g["feature_cutoff_exclusive"]
        for k in ("away_abbr","home_abbr","date","start_time_utc","season_label"):
            assert r[k]==g[k]==official[k]
        assert int(r["total_goals"])==g["total_goals"]
        for m,prefix in MARKETS.items():
            status = state(r,m)
            for k in FIELDS[m]+(prefix+"_source_row",):
                assert (D(r[k])==D(str(g[k])) if r[k] else g[k] is None)
            assert (r[prefix+"_source"],r[prefix+"_snapshot"])==(
                ("","") if status=="MISSING" else ("Workbook","capture_time_unknown"))
            counts[year,m,status]+=1
        games[gid] = r
    checks = []
    for m,n in EXPECTED.items():
        rows = [x for x in files[reg.SELECTION] if x["track"]==m+"_price"]
        assert len(rows)==3 and {r["schema"] for r in rows}=={"0","1","2"}
        assert all(r["selection_season"]=="2023" and r["training_oos_seasons"]=="2021-2022"
                   and int(r["games"])==n for r in rows)
        assert counts[2023,m,"USED"]==n and counts[2024,m,"MISSING"]==1400
        for y in (2023,2024):
            used,push,missing = [counts[y,m,k] for k in ("USED","PRICED_PUSH","MISSING")]
            assert used+push+missing==1400
            checks.append(dict(year=y,market=m,scheduled=1400,quoted=used+push,pushes=push,used=used,
                               missing=missing,schemas_checked=3 if y==2023 else "",verified_issuance=0))
    return games,checks


def trace(dl,games,w):
    with ZipFile(dl/"NHL_ANALYSIS_AND_AUDIT_BUNDLE.zip") as z:
        cells,formulas = wb.source_cells(eb.pin(z.read(wb.WORKBOOK),eb.WB))
    sources = defaultdict(list)
    for row in w["source"]:
        if row["game_id"] and str(int(row["game_id"])) in games:
            sources[str(int(row["game_id"]))].append(row)
    ledger,chosen = [],{}
    for gid,r in sorted(games.items()):
        group = sources[gid]
        assert len(group)==int(r["source_record_count"])
        item = dict(game_id=gid,date=r["date"],week=monday(date.fromisoformat(r["date"])),
                    away=r["away_abbr"],home=r["home_abbr"],phase=r["game_type"],start_utc=r["start_time_utc"],
                    fit_through=r["base_fit_through_season"],rows=" ".join(str(s["source_row"]) for s in group),
                    identity=" ".join(sorted({s["identity_status"] for s in group})))
        for m,prefix in MARKETS.items():
            status = state(r,m)
            number = r[prefix+"_source_row"]
            origin = ""
            if status=="MISSING":
                assert not number
                if group and all(x["opponent_repair"] for x in group):
                    status = "OPPONENT_CORRECTED_NO_PRICES"
                elif group:
                    assert m=="PL" and all(abs(D(str(cells[x["source_row"]]["Q"])))==D("2.5") for x in group)
                    status = "NONSTANDARD_2_5"
            else:
                n = int(number)
                s, = [x for x in group if x["source_row"]==n]
                assert (r["date"],r["away_abbr"],r["home_abbr"])==(s["date"],s["away"],s["home"])
                cell = cells[n]
                assert (cell["K"],cell["L"])==(s["source_away"],s["source_home"])
                assert (date(1899,12,30)+timedelta(days=int(cell["C"]))).isoformat()==s["source_date"]
                assert not s["reversed_orientation"] and not cell.get("AL") and not cell.get("AM")
                origin = wb.origin(n,prefix,cell,formulas)
                assert origin in ("literal","numeric_constant")
                values = wb.market_values(prefix,cell,False)
                assert all(D(values[k])==D(r[k]) for k in FIELDS[m])
                assert chosen.setdefault(gid,s)==s
            item[m+"_row"],item[m+"_state"],item[m+"_origin"] = number,status,origin
        ledger.append(item)
    assert len(chosen)==301 and sum(len(v) for v in sources.values())==607
    return ledger,chosen


def days(ledger):
    by = defaultdict(list)
    for r in ledger:
        by[r["date"]].append(r)
    result = []
    for day,group in sorted(by.items()):
        assert len({x["game_id"] for x in group})==len(group)
        rec = dict(date=day,week=group[0]["week"],phase=group[0]["phase"],scheduled=len(group))
        for m in MARKETS:
            n = sum(bool(r[m+"_row"]) for r in group)
            rec[m+"_quoted"] = n
            rec[m+"_used"] = sum(r[m+"_state"]=="USED" for r in group)
            rec[m+"_coverage"] = "FULL" if n==len(group) else ("PARTIAL" if n else "ABSENT")
        rec["all_three"] = sum(all(r[m+"_row"] for m in MARKETS) for r in group)
        result.append(rec)
    return result

def versions(root):
    for folder,meta in (("1609",oct23.REVISIONS),("1526",old.REVISIONS)):
        for rev,info in meta.items():
            data = (root/("NHL_WORKBOOK_FIELDS_20261229T"+folder+"Z")/(rev+".json")).read_bytes()
            obj = json.loads(eb.pin(data,info[-1]))
            assert obj["revision"]==rev and obj["modified"]==info[0] and obj["fileId"]==SHEET
            assert obj["columns"]=="C K L O P Q R S T U"
            yield rev,info[0],obj["rows"][1980:]
    data = (root/"NHL_WORKBOOK_FIELDS_20261229T2130Z"/"fields.json").read_bytes()
    packed = json.loads(eb.pin(data,DRIVE))
    assert len(packed["versions"])==17
    for obj in packed["versions"]:
        assert obj["first_row"]==1981 and obj["fileId"]==SHEET and obj["columns"]=="C K L O P Q R S T U"
        assert all(0<=i<len(packed["unique"]) for i in obj["indices"])
        yield obj["revision"],obj["modified"],[packed["unique"][i] for i in obj["indices"]]


def revision_key(row,m):
    assert len(row)==10
    def number(text):
        v = text.strip()
        if v.startswith("(") and v.endswith(")"):
            v = v[1:-1].strip()
        return D("100" if v=="EVEN" else v)
    if m=="ML":
        values = row[6:8]
    elif m=="PL":
        values = row[3:6]
    else:
        prices = row[9].split("/")
        if len(prices)!=2:
            return None
        values = prices+[row[8]]
    try:
        key = tuple(map(number,values))
    except ArithmeticError:
        return None
    if not all(v.is_finite() for v in key) or any(abs(v)<100 for v in key[:2]):
        return None
    if m=="PL" and abs(key[2])!=D("1.5") or m=="OU" and key[2]<=0:
        return None
    return key


def comparison(entries,m,ref):
    if not entries:
        return "ABSENT"
    keys = {revision_key(row,m) for n,row in entries}
    if len(keys)>1:
        return "CONFLICT"
    first, = keys
    if first is None:
        return "INVALID"
    return "SAME" if first==ref else "DIFFERENT"


def history(root,games,chosen):
    checks,summary = [],[]
    seen = defaultdict(list)
    times = set()
    for rev,stamp,rows in versions(root):
        at = datetime.fromisoformat(stamp)
        assert at not in times
        times.add(at)
        index = defaultdict(list)
        bad = 0
        for n,row in enumerate(rows,1981):
            try:
                day = datetime.strptime(row[0],"%m/%d/%Y").date().isoformat()
            except ValueError:
                assert rev=="27311" and row[0]=="111/27"
                bad+=1
                continue
            index[day,*row[1:3]].append((n,row))
        counts = Counter()
        for gid,r in games.items():
            if gid not in chosen:
                # Check exact league date and ordered names for leads outside the original mapping.
                if index.get((r["date"],r["away_team"],r["home_team"])):
                    counts["unmapped_hits"]+=1
                continue
            source = chosen[gid]
            entries = index.get((source["source_date"],source["source_away"],source["source_home"]),[])
            before = at<datetime.fromisoformat(r["start_time_utc"])
            statuses = {}
            for m in MARKETS:
                ref = price_key(r,m)
                if not ref:
                    continue
                status = comparison(entries,m,ref)
                counts[status]+=1
                statuses[m] = status
                if status=="SAME":
                    seen[gid,m].append((at,rev,stamp,before))
                    counts["pregame_same"]+=int(before)
                if entries and (before or status!="SAME"):
                    checks.append(dict(revision=rev,modified=stamp,game_id=gid,market=m,
                            source_row=source["source_row"],identity=source["identity_status"],
                            revision_rows=" ".join(str(n) for n,row in entries),status=status,
                            before_scheduled=int(before),bookmaker="UNVERIFIED",forecast_issued="UNVERIFIED"))
            counts["covered"]+=int(bool(entries))
            counts["all_agree"]+=int(all(v=="SAME" for v in statuses.values()))
        assert sum(counts[k] for k in ("SAME","ABSENT","CONFLICT","INVALID","DIFFERENT"))==902
        summary.append(dict(revision=rev,modified=stamp,rows=len(rows),invalid_dates=bad,
                           mapped_games=counts["covered"],all_agree=counts["all_agree"],
                           same=counts["SAME"],conflict=counts["CONFLICT"],invalid=counts["INVALID"],
                           different=counts["DIFFERENT"],absent=counts["ABSENT"],pregame_same=counts["pregame_same"],
                           unmapped_hits=counts["unmapped_hits"],
                           projection_sha256=sha256(json.dumps(rows,separators=(",",":")).encode()).hexdigest()))
    assert len(times)==22
    first = []
    for gid,source in sorted(chosen.items()):
        r = games[gid]
        for m in MARKETS:
            if not price_key(r,m):
                continue
            entries = sorted(seen[gid,m])
            first.append(dict(game_id=gid,market=m,status=state(r,m),source_row=source["source_row"],
                       source_date=source["source_date"],league_date=r["date"],start=r["start_time_utc"],
                       original_identity=source["identity_status"],editions=len(entries),
                       first_revision=entries[0][1] if entries else "",first_seen=entries[0][2] if entries else "",
                       pregame_editions=sum(int(t[3]) for t in entries),bookmaker="UNVERIFIED",
                       forecast_issued="UNVERIFIED"))
    assert len(first)==902
    return dict(revisions=summary,first=first,exceptions=checks)


def contract(r,m,p):
    ref = price_key(r,m)
    if not ref:
        return "NO_WORKBOOK_PAIR"
    if m=="PL" and D(p["handicap"])!=-ref[2]:
        return "LINE_CHANGED"
    if m=="OU" and D(p["handicap"])!=ref[2]:
        return "LINE_CHANGED"
    prices = tuple(D("100" if p[k]=="EVEN" else p[k]) for k in ("american","other_american"))
    assert all(abs(v)>=100 for v in prices)
    expected = ref[:2] if m=="OU" else (ref[1],ref[0])
    return "SAME_NUMBERS" if expected==prices else "PRICES_DIFFER"


def compare_book(root,games):
    ep.check_raw(root)
    boards = ep.build()
    assert ep.table(boards).encode()==local(HERE/"edition_market_pairs.csv",
          "c01d044e0fd7a91fc0f2ea065faea65f1b85bf35bd840b3ddb80929848b227fb")
    rows = []
    for p in boards:
        gid,m = p["game_id"],p["market"]
        if not gid.startswith("2022"):
            continue
        r = games[gid]
        assert (p["date"],p["away"],p["home"],p["start_utc"])==(r["date"],r["away_abbr"],r["home_abbr"],r["start_time_utc"])
        assert (p["side"],p["other"])==(("O","U") if m=="OU" else ("H","A"))
        if m=="PL":
            assert D(p["handicap"])==-D(p["other_handicap"])
        elif m=="OU":
            assert D(p["handicap"])==D(p["other_handicap"])
        assert p["forecast_issuance"]=="UNVERIFIED"
        assert eb.stamp(p["capture_utc"])<datetime.fromisoformat(p["cutoff_utc"])
        assert eb.stamp(p["capture_utc"]).timestamp()*1000<int(p["book_start_ms"])
        rows.append(dict(game_id=gid,date=p["date"],market=m,capture=p["capture_utc"],edition=p["edition"],
                         response=p["response_sha256"],event=p["event_id"],market_id=p["market_id"],
                         price_id=p["price_id"],other_price_id=p["other_price_id"],
                         workbook_row=r[MARKETS[m]+"_source_row"],comparison=contract(r,m,p),
                         verified_issuance=0,replay="BLOCKED"))
    assert len(rows)==len({(r["game_id"],r["market"]) for r in rows})==63
    return rows


def run(home):
    if not __debug__:
        raise RuntimeError("Require assertions")
    local(HERE/"../../decisions/2026-12-29-nhl-schema-market-protocol.md",PLAN)
    dl,root = home/"Downloads",home/"Documents/ChatGPT/Gambling/outputs"
    model,files = reg.archives(dl/"NHL_SEGMENT_CHAMPION_CHALLENGER_PACKAGE.zip",
           root/"NHL_RESEARCH_20261205_RECOVERED/NHL_MODEL_CURRENT_AUTHORITATIVE.zip")
    w = eb.source(dl)
    games,checks = check_selection(files,w)
    ledger,chosen = trace(dl,games,w)
    return dict(counts=checks,games=ledger,dates=days(ledger),**history(root,games,chosen),
                bovada=compare_book(root,games))


if __name__=="__main__":
    for name,rows in run(Path.home()).items():
        data = csv_report(rows)
        print(name,len(rows),sha256(data.encode()).hexdigest())
        if "--save" in sys.argv:
            write_once("schema_market_"+name,data)
