"""Verify disputed rows without assigning any new prices or using results."""
from collections import defaultdict
from datetime import date, datetime, timedelta
from decimal import Decimal as D
from hashlib import sha256
import json
from pathlib import Path
import sys
from zipfile import ZipFile

import schema_market_support as sm
import schema_market_projection as projection
import workbook_lookup_scope as wl
from slate_composition import HERE, local, records, csv_report, write_once

PLAN = "ed2a74b8bf95f25f64350bcb8b1c815916fd3deb0bf4ad9c08a9fab7f9543653"
PIN = {"workbook_lookup_games":"aa9e6b564c968fada5393ef949590fcf40bfed0c19bfc0d11ee2ba1d0dd3657b",
       "schema_market_games":wl.wf.pre.INPUTS["games"],
       "schema_market_revisions":projection.PIN,
       "schema_market_bovada":"5db8f89595c1f4c79aaf9e93e2093717ee60d0eedbaa8199c6817dbc7c5752dc"}


def pick(group):
    # October 5 workbook ML branch, after the original identity mapping.
    def implied(x):
        return 100/(x+100) if x>0 else -x/(100-x)
    for r in sorted(group,key=lambda x:x["source_row"]):
        if r["opponent_repair"] or r["identity_requires_review"]:
            continue
        pair = r["source_ml_away"],r["source_ml_home"]
        if r["reversed_orientation"]:
            pair = pair[::-1]
        if None not in pair and .94<=sum(map(implied,pair))<=1.25:
            return r["source_row"],tuple(D(str(x)) for x in pair)
    return None


def workbook(home):
    dl = home/"Downloads"
    with ZipFile(dl/"NHL_ANALYSIS_AND_AUDIT_BUNDLE.zip") as z:
        script = wl.PIN(z.read("scripts/rebuild_nhl.py"),wl.wf.SCRIPT).decode()
        assert "clean=group[(group.opponent_repair==0)&(group.identity_requires_review==0)].sort_values('source_row')" in script
        assert "if pair_ok(a,h) and m['ml_away'] is None:" in script
        assert ".94<=probability(a)+probability(b)<=1.25" in script
        cells,forms = sm.wb.source_cells(wl.PIN(z.read(sm.wb.WORKBOOK),sm.eb.WB))
    w = sm.eb.source(dl)
    clean = {str(g["game_id"]):g for g in w["games"]}
    schedule = sm.clubs.index()
    source = wl.indexed(w["source"],"source_row")
    return cells,forms,clean,source,schedule


def contracts(cell):
    result = {}
    for market,prefix in sm.MARKETS.items():
        fields = sm.wb.market_values(prefix,cell,False)
        result[market] = sm.price_key(fields,market)
        assert result[market]
    return result


def exact_tuple(schedule,record):
    gid = str(int(record["game_id"]))
    event = schedule[record["date"]][gid]
    assert (record["away"],record["home"])==(event["away_abbr"],event["home_abbr"])
    return gid,event["start_time_utc"]


def disputes(inputs,context):
    cells,forms,clean,source,schedule = context
    lookup = wl.indexed(inputs["workbook_lookup_games"])
    games,ledger = {},[]
    for r in inputs["schema_market_games"]:
        if r["ML_state"]!="USED":
            continue
        gid = r["game_id"]
        g,h = clean[gid],lookup[gid]
        group = [source[int(n)] for n in r["rows"].split()]
        n,pair = pick(group)
        assert str(n)==h["row"]==r["ML_row"]==str(int(g["ml_source_row"]))
        assert pair==(D(str(g["ml_away"])),D(str(g["ml_home"])))
        assert all(exact_tuple(schedule,x)==(gid,r["start_utc"]) for x in group)
        assert (r["date"],r["away"],r["home"])==(g["date"],g["away_abbr"],g["home_abbr"])
        prices = {tuple(D(str(x[key])) for key in ("source_ml_away","source_ml_home")) for x in group}
        assert str(int(len(prices)>1))==h["price_conflict"]
        if len(prices)==1:
            continue
        alternative, = prices-{pair}
        assert str(n)==r["PL_row"]==r["OU_row"] and n==min(x["source_row"] for x in group)
        selected = contracts(cells[n])
        assert selected["ML"]==pair and all(selected[m]==tuple(D(str(g[k])) for k in sm.FIELDS[m]) for m in sm.MARKETS)
        assert all(x["source_away"]==cells[n]["K"] and x["source_home"]==cells[n]["L"] for x in group)
        labels = (cells[n]["K"],cells[n]["L"])
        games[gid] = dict(record=r,labels=labels,chosen=selected,alternate=alternative,observations=[])
        for x in group:
            i = x["source_row"]
            c = cells[i]
            assert not any(x[k] for k in ("reversed_orientation","opponent_repair","identity_requires_review"))
            assert not c.get("AL") and not c.get("AM") and (c["K"],c["L"])==labels
            assert (date(1899,12,30)+timedelta(days=int(c["C"]))).isoformat()==x["source_date"]
            assert all(sm.wb.origin(i,k,c,forms) in ("literal","numeric_constant") for k in sm.MARKETS.values())
            values = contracts(c)
            assert values["ML"]==(D(str(x["source_ml_away"])),D(str(x["source_ml_home"])))
            changes = [m for m in sm.MARKETS if selected[m]!=values[m]]
            ledger.append(dict(game_id=gid,date=r["date"],away=r["away"],home=r["home"],start=r["start_utc"],
                               source_date=x["source_date"],row=i,selected=int(i==n),identity=x["identity_status"],
                               changed=" ".join(changes),ml_away=values["ML"][0],ml_home=values["ML"][1],
                               pl_away=values["PL"][0],pl_home=values["PL"][1],away_line=values["PL"][2],
                               over=values["OU"][0],under=values["OU"][1],total=values["OU"][2]))
            games[gid]["observations"].append((i,x["source_date"],values))
    assert len({r["game_id"] for r in inputs["schema_market_games"] if r["ML_state"]=="USED"})==301
    assert len(lookup)==301 and len(games)==8 and len(ledger)==19
    assert not set(games)&{x["game_id"] for x in inputs["schema_market_bovada"]}
    return games,ledger


def before(stamp,start):
    times = [datetime.fromisoformat(x) for x in (stamp,start)]
    assert all(x.utcoffset() is not None for x in times)
    return times[0]<times[1]


def label(keys,selected,alternate):
    if not keys:
        return "ABSENT"
    if None in keys:
        return "INCOMPLETE"
    if len(keys)>1:
        return "CONFLICT"
    if selected in keys:
        return "SELECTED"
    return "ALTERNATE" if alternate in keys else "NEITHER"


def projection_index(rows):
    index = defaultdict(list)
    for n,row in enumerate(rows,1981):
        try:
            day = datetime.strptime(row[0],"%m/%d/%Y").date().isoformat()
        except ValueError:
            assert row[0]=="111/27"
            continue
        index[day,*row[1:3]].append((n,{m:sm.revision_key(row,m) for m in sm.MARKETS}))
    return index


def versions(root,inputs):
    refs = wl.indexed(inputs["schema_market_revisions"],"revision")
    seen = set()
    for rev,stamp,rows in sm.versions(root):
        ref = refs[rev]
        assert rev not in seen and stamp==ref["modified"] and len(rows)==int(ref["rows"])
        digest = sha256(json.dumps(rows,separators=(",",":")).encode()).hexdigest()
        assert digest==ref["projection_sha256"]
        seen.add(rev)
        yield rev,stamp,projection_index(rows)
    assert seen==set(refs) and len(seen)==22

def inspect(v,game,rev,stamp,index):
    r = game["record"]
    entries = index.get((r["date"],*game["labels"]),[])
    keys = {k["ML"] for _,k in entries}
    selected,alt = game["chosen"],game["alternate"]
    return dict(game_id=v,revision=rev,modified=stamp,before=int(before(stamp,r["start_utc"])),
                exact_rows=" ".join(str(n) for n,_ in entries),
                ML=label(keys,selected["ML"],alt),selected_seen=int(selected["ML"] in keys),
                alternate_seen=int(alt in keys),
                same_row_all_three=sum(int(k==selected) for n,k in entries),
                PL=label({k["PL"] for _,k in entries},selected["PL"],()),
                OU=label({k["OU"] for _,k in entries},selected["OU"],()))


def summarize(gid,game,checks):
    r = game["record"]
    group = [x for x in checks if x["game_id"]==gid]
    assert len(group)==22
    pre = [x for x in group if x["before"] and x["exact_rows"]]
    post = [x for x in group if not x["before"] and x["exact_rows"]]
    seen = {x["ML"] for x in pre}
    if not seen:
        status = "MISSING"
    elif "CONFLICT" in seen:
        status = "CONFLICT"
    elif "INCOMPLETE" in seen:
        status = "INCOMPLETE"
    elif seen=={"SELECTED","ALTERNATE"}:
        status = "BOTH_IN_SEPARATE_VERSIONS"
    elif len(seen)>1:
        status = "MIXED"
    else:
        status = next(iter(seen))
    return dict(game_id=gid,date=r["date"],away=r["away"],home=r["home"],start=r["start_utc"],
                selected_row=r["ML_row"],pregame_exact_versions=len(pre),pregame_ML=status,
                selected_only=sum(x["ML"]=="SELECTED" for x in pre),
                alternate_only=sum(x["ML"]=="ALTERNATE" for x in pre),
                coexisting=sum(x["selected_seen"]*x["alternate_seen"] for x in pre),
                pregame_PL=sum(x["PL"]=="SELECTED" for x in pre),
                pregame_OU=sum(x["OU"]=="SELECTED" for x in pre),
                later_versions=len(post),first_later=post[0]["revision"] if post else "",
                later_selected=sum(x["ML"]=="SELECTED" for x in post),
                later_conflict=sum(x["ML"]=="CONFLICT" for x in post),
                verified_bookmaker=0,forecast_issuance="UNVERIFIED",replay="BLOCKED")


def overlaps(games,context,editions):
    # A duplicated full vector in another game is a collision, never a remapping.
    cells,forms,clean,source,schedule = context
    out = []
    for gid,game in games.items():
        for i,day,prices in game["observations"]:
            if prices["ML"]!=game["alternate"]:
                continue
            for j,other in source.items():
                if (other["source_date"]!=day or other["identity_status"]!="exact" or
                        not other["game_id"] or str(int(other["game_id"]))==gid):
                    continue
                if contracts(cells[j])!=prices:
                    continue
                other_id,_ = exact_tuple(schedule,other)
                assert other["date"]==day and (cells[j]["K"],cells[j]["L"])!=game["labels"]
                assert not other["reversed_orientation"]
                matched = []
                for rev,stamp,index in editions:
                    a = index.get((day,*game["labels"]),[])
                    b = index.get((day,cells[j]["K"],cells[j]["L"]),[])
                    if any(x==prices for _,x in a) and any(x==prices for _,x in b):
                        matched.append(rev)
                out.append(dict(game_id=gid,source_date=day,alternate_row=i,other_game=other_id,other_row=j,
                                other_away=other["away"],other_home=other["home"],versions=len(matched),
                                revisions=" ".join(matched),action="NO_REASSIGNMENT"))
    return out


def run(home):
    if not __debug__:
        raise RuntimeError("Require assertions")
    local(HERE/"../../decisions/2026-12-29-nhl-workbook-conflict-protocol.md",PLAN)
    root = home/"Documents/ChatGPT/Gambling/outputs"
    inputs = {k:records(local(HERE/(k+".csv"),digest)) for k,digest in PIN.items()}
    context = workbook(home)
    games,rows = disputes(inputs,context)
    editions = sorted(versions(root,inputs),key=lambda item:item[1])
    checks = [inspect(gid,g,rev,stamp,index) for gid,g in games.items() for rev,stamp,index in editions]
    summary = [summarize(gid,g,checks) for gid,g in games.items()]
    matches = overlaps(games,context,editions)
    return dict(rows=rows,versions=checks,games=summary,collisions=matches)


if __name__=="__main__":
    for name,rows in run(Path.home()).items():
        out = csv_report(rows)
        print(name,len(rows),sha256(out.encode()).hexdigest())
        if "--save" in sys.argv:
            write_once("workbook_conflict_"+name,out)
