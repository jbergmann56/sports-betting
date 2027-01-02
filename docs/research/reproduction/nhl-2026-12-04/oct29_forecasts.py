"""Verify two pregame communications. Never generate a probability, quote, stake or result."""
import csv
from collections import Counter
from datetime import datetime
from decimal import Decimal as D
from hashlib import sha256
import io
import json
from pathlib import Path
import re
import sqlite3
import sys

from league_srs_clock import end_report
from november_linkage import pin, write_once
from oct27_delivery import price

HERE = Path(__file__).resolve().parent
CACHE = "NHL_OCT29_FORECAST_20261229T190637Z"
SOURCE = "2eea8db48f34848ce7ac18a5433e4ec793d984754fbc8c56d92ad9f1213f717a"
RECEIPTS = "c63d9f6592859054e4e58685415c861b87cc653ee4b4338741c54deb41588e9f"
PLAN = "3501e888ef5632a11c00c15db2753e1aba61e09a584d3a02fe14461eec33c786"
DATABASE = "2e2ba9cda3f8f965daf844a11dc63c300ed4c26b6ee49d7da9b64920c457ac20"
CODES = "CBJ CAR UTA PIT WPG TBL CHI DET BOS STL MTL DAL NYI MIN WSH NSH BUF ANA OTT LAK VAN SJS".split()
TEAM = dict(zip(("Columbus Blue Jackets|Carolina Hurricanes|Utah Mammoth|Pittsburgh Penguins|"
                 "Winnipeg Jets|Tampa Bay Lightning|Chicago Blackhawks|Detroit Red Wings|Boston Bruins|"
                 "St. Louis Blues|Montreal Canadiens|Dallas Stars|New York Islanders|Minnesota Wild|"
                 "Washington Capitals|Nashville Predators|Buffalo Sabres|Anaheim Ducks|Ottawa Senators|"
                 "Los Angeles Kings|Vancouver Canucks|San Jose Sharks").split("|"), CODES, strict=True))
CITY = dict(zip(("Columbus|Carolina|Utah|Pittsburgh|Winnipeg|Tampa Bay|Chicago|Detroit|Boston|St. Louis|"
                 "Montreal|Dallas|NY Islanders|Minnesota|Washington|Nashville|Buffalo|Anaheim|Ottawa|"
                 "Los Angeles|Vancouver|San Jose").split("|"), CODES, strict=True))
dt = datetime.fromisoformat


def table(rows):
    f = io.StringIO()
    w = csv.DictWriter(f, fieldnames=rows[0], lineterminator="\n")
    w.writeheader()
    w.writerows(rows)
    return f.getvalue()


def parse_board(text, linked):
    # Both inputs list PL away/home, ML away/home and Over/Under before team names.
    parts = re.split(r"10/29/2026\s*\d+:\d+ PM\n", text)
    if len(parts) != 12:
        raise ValueError("wrong date or incomplete board")
    boards = {}
    for part in parts[1:]:
        fields = [s.strip() for s in part.splitlines() if s.strip() and not s.startswith("###")]
        a, ap, h, hp, am, hm, over, op, under, up = fields[:10]
        if linked:
            names = [re.fullmatch(r"\[([^]]+)\]\((https://www\.bovada\.lv/sports/hockey/nhl/[^)]+-20261029\d{4})\)", s)
                     for s in fields[10:12]]
            if not all(names) or names[0][2] != names[1][2]:
                raise ValueError("inconsistent event links")
            pair = tuple(TEAM[m[1]] for m in names)
        else:
            pair = tuple(TEAM[s] for s in fields[10:12])
        if pair in boards or len(pair) != 2 or pair[0] == pair[1]:
            raise ValueError("ambiguous teams")
        if D(a) != -D(h) or abs(D(a)) != D("1.5") or not over.startswith("o ") or under != "u "+over[2:]:
            raise ValueError("inconsistent paired lines")
        line = D(over[2:])
        boards[pair] = {"ML": {(pair[0], None):price(am), (pair[1], None):price(hm)},
                        "PL": {(pair[0], D(a)):price(ap), (pair[1], D(h)):price(hp)},
                        "OU": {("Over", line):price(op), ("Under", line):price(up)}}
    return boards


def cells(text):
    for line in text.replace("\\","").replace("\u2212","-").replace("**","").splitlines():
        if line.startswith("| "):
            yield [s.strip() for s in line.strip("|").split("|")]


def initial(text):
    section = text.split("### 2\\.", 1)
    supplements = {}
    for c in cells(section[0]):
        t = c[0].split()
        if len(t)==5 and t[1]=="@" and t[3] in ("Over","Under"):
            key = (t[0],t[2]), t[3], D(t[4]), c[2]
            assert key not in supplements
            supplements[key] = price(c[1])
    for c in cells(section[0]):
        if not re.fullmatch(r"[A-Z]{3} @ [A-Z]{3}", c[0]):
            continue
        pair = tuple(c[0].split(" @ "))
        for market, cell in zip(("ML", "PL", "OU"), c[1:], strict=True):
            label, ev = cell.split(": ")
            parts = label.split()
            line = None if market=="ML" else D(parts[1])
            odds = price(parts[-1]) if market=="ML" else supplements.pop((pair, parts[0], line, ev),None)
            yield (pair, market, "Day-0", parts[0], line, odds, None, ev)
    assert not supplements
    for c in cells(section[1]):
        t = c[0].split()
        if len(t)==5 and t[1]=="@" and t[3] in ("Over","Under"):
            yield ((t[0],t[2]), "OU", "V15 count", t[3], D(t[4]), price(c[1]), None, c[2])
        if len(t)==4 and t[2] in ("@","vs"):
            pair = (t[0],t[3]) if t[2]=="@" else (t[3],t[0])
            yield (pair, "PL", "V15 joint", t[0], D(t[1]), price(c[1]), None, c[2])


def update(text, joint):
    if not joint:
        day, total = text.split("### V15 totals challenger")
        tables = [(day,"Day-0"),(total.split("### Grand Salami")[0],"V15 total")]
    else:
        tables = [(text,"V15 joint")]
    for c, label in ((c, label) for section,label in tables for c in cells(section)):
        if " @ " not in c[0]:
            continue
        pair = tuple(CITY[s] for s in c[0].split(" @ "))
        if len(c)==4 and joint and c[-1]=="Pass":
            # A market anchor or pick'em display contains no independent model probability.
            yield (pair, "ML", "ML V3", CITY.get(c[1], c[1]), None, tuple(price(s) for s in c[2].split(" / ")), None, None)
            continue
        if len(c)!=6:
            raise ValueError("unrecognized display")
        name, line = c[1].rsplit(" ",1)
        if joint:
            market, model, side = "PL", "V15 joint", CITY[name]
        elif line=="ML":
            market, model, side = "ML", "Day-0", CITY[name]
        else:
            market, side = "OU", name
            model = label
        yield (pair, market, model, side, None if line=="ML" else D(line), price(c[2]), c[3], c[4])


def check_terms(board, side, line, odds):
    if odds is None:
        return (side,line) in board
    if isinstance(odds,tuple):
        if side=="Pick'em":
            return len(odds)==2 and odds[0]==odds[1] and sorted(odds)==sorted(board.values())
        return len(odds)==1 and board.get((side,line))==odds[0] and odds[0]<max(board.values())
    return board.get((side,line))==odds


def compatible(odds, printed, ev, integer):
    # Compare displayed rounding intervals in percentage points. No implied win or push estimates.
    match = re.fullmatch(r"(\d+\.\d\d)%(?: win, (\d+\.\d\d)% push)?", printed)
    if not match or bool(match[2]) != integer or not re.fullmatch(r"[+-]\d+\.\d\d%",ev):
        raise ValueError("incomplete printed figures")
    p, push = D(match[1]), D(match[2] or "0")
    if p<0 or push<0 or p+push>100:
        raise ValueError("invalid displayed probabilities")
    multiplier = 1+(D(100)/abs(odds) if odds<0 else D(odds)/100)
    return abs(p*multiplier+push-100-D(ev[:-1]))<=D("0.005")*(multiplier+int(integer)+1)


def sources(folder):
    pin((HERE/"../../decisions/2026-12-29-nhl-oct29-forecast-protocol.md").read_text(encoding="utf8").encode(),PLAN)
    docs = json.loads(pin((folder/"source.json").read_bytes(),SOURCE))
    pin(b"".join(p.read_bytes() for p in sorted(folder.glob("*.receipt"))),RECEIPTS)
    rec = json.loads((folder/"schedule.json.receipt").read_bytes())
    assert rec["url"]=="https://api-web.nhle.com/v1/score/2026-10-29" and rec["status"]==200
    games = json.loads(pin((folder/"schedule.json").read_bytes(),rec["sha256"]))["games"]
    slate = {}
    for g in games:
        gid = str(g["id"])
        pair = g["awayTeam"]["abbrev"],g["homeTeam"]["abbrev"]
        assert pair not in slate and g["gameDate"]=="2026-10-29" and g["gameType"]==2
        assert (folder/(gid+".json")).read_bytes()==(folder/(gid+".htm.receipt")).read_bytes()
        r = end_report(folder,dict(game_id=gid,start_time_utc=g["startTimeUTC"]))
        slate[pair] = dict(game_id=gid,away=pair[0],home=pair[1],scheduled=g["startTimeUTC"],
                           reported=r["start_utc"],url=r["url"],received=r["received"],sha256=r["sha256"])
    assert len(slate)==len({r["game_id"] for r in slate.values()})==11
    return docs,slate


def database(db,slate):
    with db.open("rb") as stream:
        from hashlib import file_digest
        assert file_digest(stream,"sha256").hexdigest()==DATABASE
    conn = sqlite3.connect(db.resolve().as_uri()+"?mode=ro",uri=True)
    pattern = re.compile(r"2026[_/-]?10[_/-]?29|10/29/2026|"+"|".join(g["game_id"] for g in slate.values()))
    counts = []
    try:
        for t in ("events","market_quotes","model_scores","md_model_runs","pipeline_runs","external_forecast_rows"):
            sql = "select * from "+t+(" where upper(sport)='NHL'" if t!="external_forecast_rows" else "")
            rows = conn.execute(sql).fetchall()
            counts.append(dict(source=t,examined=len(rows),date_or_id_hits=sum(bool(pattern.search(str(r))) for r in rows)))
    finally:
        conn.close()
    return counts


def chronology(docs,slate):
    first = min(dt(r[k]) for r in slate.values() for k in ("scheduled","reported"))
    for r in docs:
        if not dt(r["start"])<=dt(r["end"])<first:
            raise ValueError("delivery not established before earliest start")
    m = {r["id"][:8]:r for r in docs}
    assert len(m)==len(docs)==10
    for a,b in (("bbb21ac1","5fe56c12"),("563a7279","061ed478"),("563a7279","a75a0cd9")):
        if not m[a]["start"]<=m[b]["start"]<m[b]["end"] or m[a]["type"]!="userMessage" or m[b]["type"]!="agentMessage":
            raise ValueError("input after display")
    assert m["5fe56c12"]["end"] < m["88e8c697"]["start"] < m["83e018ea"]["start"] < m["563a7279"]["start"]
    return m


def reconcile(docs,slate):
    m = chronology(docs,slate)
    early = parse_board(m["bbb21ac1"]["body"],True)
    late = parse_board(m["563a7279"]["body"],False)
    if set(early)!=set(late) or set(late)!=set(slate):
        raise ValueError("unresolved or reversed matchup")
    boards = []
    for pair in sorted(slate):
        for market in ("ML","PL","OU"):
            a,b = early[pair][market],late[pair][market]
            boards.append(dict(game_id=slate[pair]["game_id"],away=pair[0],home=pair[1],market=market,
                          pair_changed=int(a!=b),selection_or_line_changed=int(a.keys()!=b.keys()),
                          same_terms_price_changes=sum(a[t]!=b[t] for t in a.keys() & b.keys()),
                          verified_quote_sides=0,status="BLOCKED_NO_ORIGINAL_RECEIPT"))
    display, seen, prior = [],set(),{}
    for key, rows in (("5fe56c12",initial(m["5fe56c12"]["body"])),
                      ("061ed478",update(m["061ed478"]["body"],False)),
                      ("a75a0cd9",update(m["a75a0cd9"]["body"],True))):
        first = key=="5fe56c12"
        source = "bbb21ac1" if first else "563a7279"
        for pair,market,model,side,line,odds,p,ev in rows:
            uid = pair,market,model
            if (key,uid) in seen:
                raise ValueError("duplicate display")
            seen.add((key,uid))
            current, other = (early,late) if first else (late,early)
            matched = check_terms(current[pair][market],side,line,odds)
            status = "ANCHOR_ONLY" if isinstance(odds,tuple) else "PRICE" if odds is not None else "SIDE_LINE_ONLY"
            alt = check_terms(other[pair][market],side,line,odds)
            rounding = compatible(odds,p,ev,market=="OU" and line==int(line)) if p else None
            previous = None
            if first:
                prior[uid] = (side,line,odds,ev)
            elif model=="V15 joint" and uid in prior:
                s,t,o,v = prior[uid]
                if (s,t)==(side,line):
                    previous = compatible(o,p,v,False)
            display.append(dict(game_id=slate[pair]["game_id"],away=pair[0],home=pair[1],market=market,
                           model_label=model,input_id=source,display_id=key,scope=status,
                           own_input_matches=int(matched),other_input_matches=int(alt),
                           rounded_identity=None if rounding is None else int(rounding),
                           joint_pl_earlier_identity=None if previous is None else int(previous),
                           enrollment="BLOCKED_NO_RELEASE_BINDING_OR_RECEIPT"))
    return boards,display



def history(root,slate):
    """Check the stated 202 completed games against the two adjacent source collections."""
    from oct28_seasonal import check_history
    from october_cohort import freeze, official
    from november_receipts import RECEIPTS as november
    files, stamps, _, _ = freeze(root)
    history_rows, _ = check_history(root,files)
    games = [(r["date"],r["away"],r["home"]) for r in history_rows]
    previous = official(root,28,stamps[28])
    folder = root/"NHL_NOVEMBER_LINEAGE_20261229T112650Z"
    meta = json.loads(pin((folder/"receipts.json").read_bytes(),november))["2026-10-28"]
    assert meta["url"]=="https://api-web.nhle.com/v1/schedule/2026-10-28" and meta["status"]==200
    week = json.loads(pin((folder/"2026-10-28.json").read_bytes(),meta["sha256"]))["gameWeek"]
    ids = set()
    for day in week:
        if day["date"] not in ("2026-10-28","2026-10-29"):
            continue
        for g in day["games"]:
            teams = tuple(g[k+"Team"]["abbrev"] for k in ("away","home"))
            assert g["gameType"]==2 and g["id"] not in ids
            ids.add(g["id"])
            if day["date"]=="2026-10-28":
                scores = tuple(g[k+"Team"]["score"] for k in ("away","home"))
                assert previous.pop(teams)==(str(g["id"]),scores,g["startTimeUTC"])
                games.append((day["date"],*teams))
            else:
                assert (str(g["id"]),g["startTimeUTC"])==(slate[teams]["game_id"],slate[teams]["scheduled"])
    assert not previous and len(ids)==15 and len(set(games))==len(games)==202
    assert all(day<"2026-10-29" for day,_,_ in games)
    rows = []
    for pair in sorted(slate):
        for team in pair:
            dates = sorted(day for day,a,h in games if team in (a,h))
            rows.append(dict(game_id=slate[pair]["game_id"],team=team,earlier_games=len(dates),
                             last_game=dates[-1],oct28=int(dates[-1]=="2026-10-28"),
                             feature_issuance="UNVERIFIED"))
    return rows



TARGET = "6e9f6b1c684bf6bdf46aa1f16383c7447c7cbdd40bedb4d313470dd6ed6c6be3"
OVERLAY = "f2efa786a2ad0ad11c63a6d937d1e89cc47b658bcd456ec16ab729c2d5595bce"


def overlap(a,b):
    left,right = max(a[0],b[0]),min(a[1],b[1])
    if left>=right:
        raise ValueError("no interior overlap between rounded summaries")
    return left,right


def allowed(total,day,pooled):
    """Feasible day means given independent rounding to four decimal places."""
    e = D("0.00005")
    return overlap((day-e,day+e),tuple((25*(pooled+x)-total)/11 for x in (-e,e)))


def aggregate(root):
    import october_cohort as prior
    source = root/"GAMBLING_PROJECT_SETTINGS_EXPORT_20261128/source_texts/17_NHL_OCT27_29_MATCHED_CHALLENGER_AUDIT_20261118.md"
    raw = pin(source.read_bytes(),OVERLAY).decode("utf8")
    assert TARGET in raw and "NHL_PRODUCTION_AUTHORITY_FORWARD_VALIDATION_EXECUTED_20261029.zip" in raw
    games = prior.reports(root)["october_cohort_games.csv"]
    assert games==(HERE/"october_cohort_games.csv").read_text()
    rows = [r for r in csv.DictReader(io.StringIO(games)) if r["market"]=="OU"]
    dates = {c[0]:c for c in cells(raw) if c[0].startswith("2026-10-")}
    combined, = [c for c in cells(raw) if c[0]=="OU" and c[1]=="V15 Conditional Count"]
    assert combined[2:4]==["25","3"] and dates["2026-10-29"][1]=="11"
    output, bounds = [],[]
    for i,field in enumerate(("baseline_brier","challenger_brier","brier_gain")):
        for day,n in (("2026-10-27",10),("2026-10-28",4)):
            values = [D(r[field]) for r in rows if r["date"]==day]
            assert len(values)==n==int(dates[day][1])
            assert round(sum(values)/n,4)==D(dates[day][2+i])
        total = sum(D(r[field]) for r in rows)
        printed = D(dates["2026-10-29"][2+i])
        pooled = D(combined[4+i])
        bounds.append(allowed(total,printed,pooled))
        output.append(dict(metric=field,reproduced_games=14,reported_only_games=11,
                           reported_oct29=printed,reported_all=pooled,
                           if_using_rounded_day=round((total+11*printed)/25,8),
                           status="ROUNDING_COMPATIBLE_ONLY"))
    x,y,gain = bounds
    intersection = overlap(gain,(x[0]-y[1],x[1]-y[0]))
    output[-1].update(feasible_gain_low=round(intersection[0],10),feasible_gain_high=round(intersection[1],10))
    return [dict(feasible_gain_low="",feasible_gain_high="") | row for row in output]


def audit(root,db):
    docs,slate = sources(root/CACHE)
    boards,display = reconcile(docs,slate)
    assert Counter(r["display_id"] for r in display)=={"5fe56c12":48,"061ed478":13,"a75a0cd9":22}
    refs = [dict(message_id=r["id"],role=r["type"],turn_start=r["start"],turn_end=r["end"],
                 text_sha256=sha256(r["body"].encode()).hexdigest()) for r in docs]
    return dict(oct29_messages=table(refs),oct29_clocks=table(sorted(slate.values(),key=lambda r:r["game_id"])),
                oct29_aggregate=table(aggregate(root)),oct29_history=table(history(root,slate)),oct29_boards=table(boards),oct29_display=table(display),oct29_database=table(database(db,slate)))


if __name__=="__main__":
    if not __debug__:
        raise RuntimeError("verification requires assertions")
    results = audit(Path(sys.argv[1]),Path(sys.argv[2]))
    for name,body in results.items():
        if "--save" in sys.argv:
            write_once(name,body)
        else:
            print(name,sha256(body.encode()).hexdigest())
