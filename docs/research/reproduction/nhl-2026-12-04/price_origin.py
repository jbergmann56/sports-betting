"""Source sensitivity for the historical October 6 groups. No scoring or quote substitution."""
from collections import Counter, defaultdict
from datetime import date, datetime, timezone
from decimal import Decimal as D
from hashlib import sha256
from pathlib import Path
import sys

import price_group_support as ps
import workbook_duplicate_audit as wd
from slate_composition import HERE, local, records, csv_report, write_once, monday

PLAN = "a3fb7d47482ca1f2ee8fc563abaa19940d45038b82d26babf4033cad8abc94ba"
PINS = {"early_boards_pairs":"3de6861221d75a8a2d5782c7634648ec65b06a1ea52e2a779b9ab9b4d2a7ee8e",
        "early_boards_timeline":"6446e6e1942ce46d154112e002f69f4432c461ce4b35d1c6877947a4ea465212",
        "early_boards_receipts":"17fedaa6ca099d5f3318e91f03a1e782c6d595ba82fd111ddb2bd18a5a5494fe",
        "edition_market_pairs":"c01d044e0fd7a91fc0f2ea065faea65f1b85bf35bd840b3ddb80929848b227fb",
        "schema_market_first":wd.FIRST}
FAVORITES = ("Weeks 1-7","Home favorite","Favorite -250 or shorter")
SOURCES = ("WORKBOOK","CLOSING")


def read(name):
    return records(local(HERE/(name+".csv"),PINS[name]))


def price(s):
    x = D(100 if s=="EVEN" else s)
    assert x.is_finite() and 100<=abs(x)<=10000
    return x


def orient(m,side,other,first,second,line,opposite):
    assert m in ps.PREFIX and (side+other in ("AH","HA") if m!="OU" else side+other=="OU")
    a,b = price(first),price(second)
    if side=="H":
        a,b = b,a
    if m=="ML":
        assert not line and not opposite
        return (a,b)
    l,k = D(line),D(opposite)
    if m=="PL":
        assert l==-k and abs(l)==D("1.5")
        return (a,b,-l if side=="H" else l)
    assert l==k and l>0
    return a,b,l


def compare(source,orig,quoted):
    assert len(orig)==len(quoted)
    if source=="ABSENT":
        assert all(x is None for x in orig)
        return "ABSENT"
    assert source in SOURCES
    if None in orig:
        return "INCOMPLETE"
    if orig[2:]!=quoted[2:]:
        return "LINE_DIFFERS"
    return "EXACT_TERMS" if orig==quoted else "PRICES_DIFFER"


def original(g,m):
    values = tuple(None if k=="-" else D(k) for k in g[m+"_values"].split())
    assert len(values)==(2 if m=="ML" else 3)
    assert (None not in values)==bool(int(g[m+"_complete"]))
    return values


def stamp(s):
    return datetime.strptime(s,"%Y%m%d%H%M%S").replace(tzinfo=timezone.utc)


def chronology(capture,start,cutoff,book,request,received):
    clocks = [datetime.fromisoformat(s) for s in (start,cutoff,book,request,received)]
    assert all(x.utcoffset() is not None for x in clocks)
    assert stamp(capture)<min(clocks[:3]) and stamp(capture)<clocks[3]<clocks[4]


def paired(g,r,receipt=None,timing=None):
    m = r["market"]
    assert (g["game_id"],g["date"],g["away"],g["home"])==(r["game_id"],r["date"],r["away"],r["home"])
    source = g[m+"_source"]
    orig = original(g,m)
    if receipt is not None:
        at = r["capture"]
        assert at==receipt["capture_utc"]==timing["capture"] and timing["game_id"]==g["game_id"]
        assert r["response"]==receipt["archive_sha"] and r["both_ready"]==timing["both_ready"]
        assert datetime.fromisoformat(timing["scheduled"])==datetime.fromisoformat(g["start"])
        assert g["year"]=="2022" and r["issuance"]=="UNVERIFIED"
        assert source=={"Workbook":"WORKBOOK",wd.gap.SBR:"CLOSING"}[r["master_source"]]
        assert wd.gap.ORIGIN[r["master_source"]]==r["snapshot"]
        if source=="WORKBOOK":
            assert g[m+"_row"]==r["source_row"]
        line = r["line"]
        opposite = str(-D(line)) if m=="PL" else line
        q = orient(m,r["side"],r["other"],r["price"],r["other_price"],line,opposite)
        event,edition = r["event"],"selected"
        response,received = r["response"],receipt["received"]
        # The original archive download and the subsequent wire replay have separate clocks.
        request = receipt["requested"]
        initial_request,initial_receipt = receipt["original_requested"],""
        replay_request,replay_receipt,replay_sha = request,received,receipt["wire_sha"]
        assert (response==replay_sha)==bool(int(receipt["byte_equal"]))
        assert stamp(at)<datetime.fromisoformat(initial_request)<datetime.fromisoformat(replay_request)
        book,cutoff = timing["book"],timing["start_minute"]
        outcome,other_outcome = r["outcome"],r["other_outcome"]
        first,second,ready = r["quote"],r["other_quote"],r["both_ready"]
        url = receipt["original_url"]
        expected = {"EXACT":"EXACT_TERMS","DIFFERENT_PRICE":"PRICES_DIFFER",
                    "DIFFERENT_LINE":"LINE_DIFFERS","INCOMPLETE":"INCOMPLETE"}[r["comparison"]]
    else:
        assert r["start_utc"]==g["start"] and r["forecast_issuance"]=="UNVERIFIED" and r["registry_v01"]=="MISSING"
        assert r["price_source_row"]==g[m+"_row"]
        at,event,edition = r["capture_utc"],r["event_id"],r["edition"]
        q = orient(m,r["side"],r["other"],r["american"],r["other_american"],r["handicap"],r["other_handicap"])
        response,request,received = r["response_sha256"],r["request_utc"],r["retrieved_utc"]
        initial_request,initial_receipt = request,received
        replay_request,replay_receipt,replay_sha = "","",""
        book = datetime.fromtimestamp(int(r["book_start_ms"])/1000,timezone.utc).isoformat()
        cutoff,url = r["cutoff_utc"],r["original_url"]
        outcome,other_outcome = r["outcome_id"],r["other_outcome_id"]
        first,second,ready = r["price_id"],r["other_price_id"],r["team_clock"]
        expected = {"NO_ARCHIVED_TRACK":"ABSENT","LINE_ONLY":"PRICES_DIFFER","DIFFERENT_LINE":"LINE_DIFFERS",
                    "LINE_AND_BOTH_PRICES_MATCH":"EXACT_TERMS"}[r["price_contract"]]
    chronology(at,g["start"],cutoff,book,request,received)
    assert url.startswith("https://www.bovada.lv/") and len(response)==64
    assert r["replay"]=="BLOCKED" and all((event,r["market_id"],first,second,outcome,other_outcome))
    assert first!=second and outcome!=other_outcome and ready in ("0","1")
    state = compare(source,orig,q)
    # Two early workbook PL rows lack prices. Compare the actual selected closing pair separately.
    if source=="CLOSING":
        assert expected=="INCOMPLETE" and m=="PL" and receipt
    else:
        assert state==expected,(g["game_id"],m,state,expected)
    return dict(game_id=g["game_id"],date=g["date"],away=g["away"],home=g["home"],market=m,
                edition=edition,capture=at,initial_request=initial_request,initial_receipt=initial_receipt,
                response=response,recheck_request=replay_request,recheck_receipt=replay_receipt,
                recheck_sha=replay_sha,event=event,
                market_id=r["market_id"],side=r["side"],outcome=outcome,quote=first,
                other_outcome=other_outcome,other_quote=second,ordered_terms=wd.joined(q),
                original_terms=wd.joined(orig),source=source,source_row=g[m+"_row"],
                archive_index=g["archive_index"] if source=="CLOSING" else "",comparison=state,
                both_ready=int(ready),forecast_receipt="UNVERIFIED",replay="BLOCKED")


def collect(games):
    timing = ps.unique(read("early_boards_timeline"),"game_id")
    receipts = ps.unique(read("early_boards_receipts"),"capture_utc")
    ledger = []
    for r in read("early_boards_pairs"):
        gid = r["game_id"]
        ledger.append(paired(games[gid],r,receipts[r["capture"]],timing[gid]))
    assert len(ledger)==60
    ledger.extend(paired(games[r["game_id"]],r) for r in read("edition_market_pairs"))
    groups,boards = defaultdict(list),defaultdict(set)
    for r in ledger:
        groups[r["game_id"],r["market"]].append(r)
        boards[r["game_id"],r["capture"],r["response"],r["event"]].add(r["market"])
    assert len(ledger)==852 and len(groups)==714 and len(boards)==284
    assert all(v==set(ps.PREFIX) for v in boards.values())
    assert all(sum(x["edition"]=="selected" for x in group)==1 for group in groups.values())
    return ledger,groups

def evidence(v):
    matched = [x for x in v if x["comparison"]=="EXACT_TERMS"]
    selected = [x for x in v if x["edition"]=="selected"]
    assert not v or len(selected)==1
    return dict(boards=len(v),exact_editions=len(matched),captured=int(bool(v)),exact=int(bool(matched)),
                original_capture=int(any(x["edition"]=="selected" for x in matched)),
                selected_ready=int(any(x["edition"]=="selected" and x["both_ready"] for x in matched)),
                history_ready=int(any(x["both_ready"] for x in matched)))


def contract_table(context,tracks,quotes):
    games = context[2]
    sheets = read("schema_market_first")
    verified = {(x["game_id"],x["market"]):x for x in sheets if int(x["pregame_editions"])>0}
    assert len(verified)==85 and not set(verified)&set(quotes)
    contracts,calendar = {},defaultdict(Counter)
    choice = {(gid,m):key for m,(_,_,tests) in tracks.items() for y,gid,key,n in tests if y==2025}
    for g in games.values():
        gid,y = g["game_id"],g["year"]
        week = monday(date.fromisoformat(g["date"]))
        for m in ps.PREFIX:
            ids = tracks[m][0]
            detail = evidence(quotes.get((gid,m),[]))
            sheet = verified.get((gid,m))
            if sheet:
                assert sheet["league_date"]==g["date"] and sheet["source_row"]==g[m+"_row"]
                assert sheet["original_identity"]=="exact" and sheet["bookmaker"]=="UNVERIFIED"
            training = gid in ids
            test = (gid,m) in choice
            if y in ("2023","2025") and g[m+"_complete"]=="1":
                assert g[m+"_source"]=="WORKBOOK"
            if training or test:
                assert g[m+"_complete"]=="1" and training!=test
            source = g[m+"_source"]
            if source=="CLOSING":
                assert g["archive_index"]!="" and not g[m+"_row"]
            if source=="WORKBOOK":
                assert context[3][g[m+"_row"]]["game_id"]==gid
            rec = dict(game_id=gid,year=y,date=g["date"],week=week,market=m,source=source,
                       complete=int(g[m+"_complete"]),conflict=int(g[m+"_conflict"]),
                       training=int(training),test=int(test),sheet=int(bool(sheet)),**detail)
            if training:
                rec["union_flag"] = int(ids[gid][2]["union"])
            else:
                rec["union_flag"] = 0
            rec["fixed_test_group"] = " | ".join(choice.get((gid,m),()))
            rec["issuance"] = "UNVERIFIED"
            if detail["captured"] or sheet:
                contracts[gid,m] = rec
            for period in ("season",week):
                c = calendar[y,period,m]
                c["scheduled"]+=1
                c[source]+=1
                for k in ("complete","training","test","sheet","boards","captured","exact_editions",
                          "exact","original_capture","selected_ready","history_ready","union_flag"):
                    c[k]+=rec[k]
                c["missing_fields_with_capture"]+=detail["captured"]*(1-rec["complete"])
                c["complete_with_capture"]+=detail["captured"]*rec["complete"]
                c["training_exact"]+=detail["exact"]*rec["training"]
                c["test_exact"]+=detail["exact"]*rec["test"]
    assert set(contracts)==set(verified)|set(quotes)
    rollups = []
    for (y,period,m),c in sorted(calendar.items()):
        assert c["WORKBOOK"]+c["CLOSING"]+c["ABSENT"]==c["scheduled"]
        rollups.append(dict(year=y,period=period,market=m,scheduled=c["scheduled"],
                            workbook=c["WORKBOOK"],closing=c["CLOSING"],absent=c["ABSENT"],
                            **{k:v for k,v in c.items() if k not in ("scheduled","WORKBOOK","CLOSING","ABSENT")}))
    return list(contracts.values()),rollups


def split(group,ids,games,m,contracts,clean):
    retained = {i for i in group if not (clean and ids[i][2]["union"])}
    counts = Counter(games[i][m+"_source"] for i in retained)
    assert set(counts)<=set(SOURCES)
    tally = Counter()
    for i in retained:
        x = contracts.get((i,m))
        if x:
            for label in ("sheet","captured","exact","history_ready","original_capture"):
                tally[label]+=x[label]
    return dict(n=len(retained),workbook=counts["WORKBOOK"],closing=counts["CLOSING"],
                sheet=tally["sheet"],captured=tally["captured"],exact=tally["exact"],
                ready=tally["history_ready"],selected_exact=tally["original_capture"])


def support(games,tracks,contracts):
    groups,summary,favorites,affected = [],[],[],[]
    for m,(ids,members,tests) in tracks.items():
        fixed = {i:k for y,i,k,n in tests if y==2025}
        counts = Counter(fixed.values())
        if m=="ML":
            assert len(members[FAVORITES])==98
            for i in sorted(members[FAVORITES]):
                x = games[i]
                favorites.append(dict(game_id=i,date=x["date"],year=x["year"],source=x["ML_source"],
                                 workbook_row=x["ML_row"],archive_index=x["archive_index"] if x["ML_source"]=="CLOSING" else "",
                                 excluded=int(ids[i][2]["union"]),pregame_sheet=contracts.get((i,m),{}).get("sheet",0),
                                 bovada_capture=contracts.get((i,m),{}).get("captured",0),
                                 exact=contracts.get((i,m),{}).get("exact",0)))
        for clean in (False,True):
            cohort = "union_excluded" if clean else "original"
            lookup = {}
            for k,group in sorted(members.items()):
                part = split(group,ids,games,m,contracts,clean)
                item = dict(market=m,cohort=cohort,group=" | ".join(k),level=len(k),test_records=counts[k],**part)
                groups.append(item)
                lookup[k] = item
            for source in SOURCES:
                keep = "closing" if source=="WORKBOOK" else "workbook"
                selected = [x for x in lookup.values() if x["n"]>=ps.reg.LIMIT]
                assert all(lookup[k]["n"]>=ps.reg.LIMIT for k in fixed.values())
                below = {k for k,x in lookup.items() if ps.crossed(x["n"],x[keep])}
                lost = 0
                for gid,k in sorted(fixed.items()):
                    x = lookup[k]
                    lost+=int(k in below)
                    affected.append(dict(market=m,cohort=cohort,removed=source,game_id=gid,group=x["group"],
                                     n=x["n"],remaining=x[keep],below50=int(k in below)))
                assert lost==sum(counts[k] for k in below)
                whole = split(set(ids),ids,games,m,contracts,clean)
                assert all(sum(x[keep] for x in lookup.values() if x["level"]==j)==whole[keep] for j in range(1,4))
                summary.append(dict(market=m,cohort=cohort,removed=source,**whole,retained=whole[keep],
                                    supported=len(selected),lost_groups=len(below),
                                    empty_groups=sum(x[keep]==0 for x in selected),
                                    records=len(fixed),below50_records=lost))
    assert len(groups)==188 and len(affected)==432
    return dict(groups=groups,summary=summary,favorites=favorites,exposure=affected)


def run(home):
    if not __debug__:
        raise RuntimeError("Assertions required")
    local(HERE/"../../decisions/2026-12-29-nhl-price-origin-protocol.md",PLAN)
    ctx = ps.load(home)
    tracks = {m:ps.verify_track(m,ctx) for m in ps.PREFIX}
    for r in ctx[1][ps.reg.BASE]:
        g = ctx[2][r["game_id"]]
        for m,p in ps.PREFIX.items():
            src = {"WORKBOOK":"Workbook","CLOSING":wd.gap.SBR,"ABSENT":""}[g[m+"_source"]]
            assert r[p+"_source"]==src and r[p+"_snapshot"]==wd.gap.ORIGIN[src]
            assert tuple(wd.number(r[k]) for k in wd.FIELDS[m])==original(g,m)
    ledger,quotes = collect(ctx[2])
    contracts,calendar = contract_table(ctx,tracks,quotes)
    out = support(ctx[2],tracks,{(x["game_id"],x["market"]):x for x in contracts})
    return dict(ledger=ledger,contracts=contracts,calendar=calendar,**out)


if __name__=="__main__":
    for name,rows in run(Path.home()).items():
        data = csv_report(rows)
        print(name,len(rows),sha256(data.encode()).hexdigest())
        if "--save" in sys.argv:
            write_once("price_origin_"+name,data)
