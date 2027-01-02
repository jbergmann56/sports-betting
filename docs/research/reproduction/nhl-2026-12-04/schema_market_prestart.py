"""Verify single-revision pregame support on the original schedule. No forecast, book or odds attribution."""
from collections import Counter, defaultdict
from datetime import datetime
from decimal import Decimal as D
from pathlib import Path
import re
import sys
import schema_market_support as sm
from slate_composition import HERE,local,records,csv_report,write_once

INPUTS = {"games":"dfe897c380d8b8695e3cbc1606e15c552377c47d2d6c1ed74f9947a46cb3baab",
          "exceptions":"52e568f482ef8e5503aab8547262b0bfab82fc9841d8da966ff89d255ac5d2b4",
          "first":"8e7abeb60db265c9a16225b18237469826c39b1888e83554a0c527a25705cb41",
          "bovada":"5db8f89595c1f4c79aaf9e93e2093717ee60d0eedbaa8199c6817dbc7c5752dc"}


def parse(row,m):
    # Second parser for exact pregame support. Require complete tokens.
    if m=="OU":
        pair = row[9].split("/")
        assert len(pair)==2
        raw = pair+[row[8]]
    else:
        raw = row[6:8] if m=="ML" else row[3:6]
    values = []
    for x in raw:
        token = x.strip()
        assert re.fullmatch(r"(?:\((?:EVEN|[+-]?\d+(?:\.\d+)?)\)|EVEN|[+-]?\d+(?:\.\d+)?)",token)
        token = token.strip("()")
        values.append(D(100 if token=="EVEN" else token))
    assert all(abs(z)>=100 for z in values[:2])
    return tuple(values)


def slate(scheduled,matched):
    assert set(matched)<=set(scheduled)
    assert all(set(v)<=set(sm.MARKETS) for v in matched.values())
    return len(matched)==len(scheduled)>0 and all(len(v)==3 for v in matched.values())


def verify(home):
    if not __debug__:
        raise RuntimeError("Require assertions")
    data = {k:records(local(HERE/f"schema_market_{k}.csv",v)) for k,v in INPUTS.items()}
    book = sm.eb.source(home/"Downloads")
    master = {str(x["game_id"]):x for x in book["games"]}
    games = {x["game_id"]:x for x in data["games"]}
    days = defaultdict(dict)
    for gid,x in games.items():
        days[x["date"]][gid] = x["start_utc"]
    sources = {x["source_row"]:x for x in book["source"]}
    refs = {rev:(stamp,rows) for rev,stamp,rows in sm.versions(home/"Documents/ChatGPT/Gambling/outputs")}
    groups = defaultdict(lambda:defaultdict(set))
    leads = defaultdict(list)
    detail = []
    for r in data["exceptions"]:
        if r["before_scheduled"]!="1":
            continue
        gid,rev,m = r["game_id"],r["revision"],r["market"]
        x = games[gid]
        t,rows = refs[rev]
        at = datetime.fromisoformat(t)
        assert t==r["modified"] and r["source_row"]==x[m+"_row"]
        lead = (datetime.fromisoformat(x["start_utc"])-at).total_seconds()
        assert lead>0 and r["identity"]=="exact"
        src = sources[int(r["source_row"])]
        assert (src["source_date"],src["away"],src["home"])==(x["date"],x["away"],x["home"])
        key = (datetime.strptime(x["date"],"%Y-%m-%d").strftime("%m/%d/%Y"),
               src["source_away"],src["source_home"])
        matches = [(n,row) for n,row in enumerate(rows,1981) if tuple(row[:3])==key]
        assert [n for n,_ in matches]==list(map(int,r["revision_rows"].split()))
        quotes = {parse(row,m) for _,row in matches}
        orig = tuple(D(str(master[gid][k])) for k in sm.FIELDS[m])
        status = "CONFLICT" if len(quotes)>1 else "SAME" if orig in quotes else "DIFFERENT"
        assert r["status"]==status
        if status=="SAME":
            groups[x["date"],rev][gid].add(m)
            leads[gid,m].append((t,rev,lead))
        else:
            assert m=="ML"
            detail.append(dict(game_id=gid,away=x["away"],home=x["home"],revision=rev,modified=t,
                               start=x["start_utc"],rows=r["revision_rows"],status=status,
                               entry_pairs=" ".join(f"{int(a)}/{int(b)}" for a,b in sorted(quotes)),
                               archived_pair="/".join(str(int(v)) for v in orig)))
    expected = {(r["game_id"],r["market"]):r for r in data["first"] if int(r["pregame_editions"])}
    assert leads.keys()==expected.keys() and len(leads)==85
    for k,obs in leads.items():
        assert min(obs)[:2]==(expected[k]["first_seen"],expected[k]["first_revision"])
        assert len(obs)==int(expected[k]["pregame_editions"])
    assert not {r["game_id"] for r in data["bovada"]}&{gid for gid,m in leads}
    reports = []
    for (day,rev),matched in sorted(groups.items()):
        stamp = refs[rev][0]
        scheduled = days[day]
        before = stamp<min(scheduled.values())
        first = (datetime.fromisoformat(min(scheduled.values()))-datetime.fromisoformat(stamp)).total_seconds()
        assert (first>0)==before
        hits = Counter(m for markets in matched.values() for m in markets)
        reports.append(dict(date=day,revision=rev,version_utc=stamp,first_start_utc=min(scheduled.values()),
                            seconds_before_first=first,scheduled=len(scheduled),games=len(matched),
                            ML=hits["ML"],PL=hits["PL"],OU=hits["OU"],three=sum(len(v)==3 for v in matched.values()),
                            whole_slate=int(before and slate(scheduled,matched)),bovada_matches=0,verified_issuance=0))
    return dict(slate_versions=reports,prestart_disputes=detail)


if __name__=="__main__":
    for name,rows in verify(Path.home()).items():
        body = csv_report(rows)
        print(name,len(rows),sm.sha256(body.encode()).hexdigest())
        if "--save" in sys.argv:
            write_once("schema_market_"+name,body)
