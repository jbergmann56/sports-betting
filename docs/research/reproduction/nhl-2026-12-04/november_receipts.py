"""Verify November history against existing receipts only. No new price fetches or scoring."""
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import sys
from zipfile import ZipFile

from count_forward import HERE, records, table
from november_linkage import FIRST, RETRY, START, audit, dt, group, num, pin, read, write_once

ARCHIVES = {FIRST:"f409d269ed9c9ca67367be7743c38da2380bb0e97e766e4d5b8d97b073e25090",
            RETRY:"058914eb28849cedc4a376c1872622fd0b57bcb2864635d66691f76889ea7f2c"}
RECEIPTS = "d4bfaef45cd437f3bc403dfbca8e0da565ff9637375d40d32ff8c83da6455335"
DAY0 = "ae1f9c5bf3b26deb5b421a235c14bbb28a259429edfa198db422f05265107579"
# Transcribed from Gambling / Model overview. Only displayed values.
MORNING = {"CBJ-BUF":(-117,"0.5820"),"SJS-MIN":(-125,"0.5934"),"ANA-CGY":(-120,"0.5545")}
# Total, O/U prices, away/home moneylines. No puck prices reported.
LATER = {
    "FLA-WSH":(6.5,105,-125,100,-120), "STL-NSH":(6,-105,-115,-112,-108),
    "NYR-SEA":(6,-122,102,-130,110), "MTL-TOR":(6.5,-115,-105,-117,-103),
    "NJD-NYI":(6,-105,-115,-147,127), "UTA-OTT":(6.5,-110,-110,-117,-103),
    "CHI-CAR":(6.5,105,-125,355,-490), "SJS-DAL":(6.5,105,-125,240,-290),
    "TBL-MIN":(6.5,102,-122,-135,115), "DET-COL":(6.5,-105,-115,185,-225),
    "PIT-LAK":(6.5,100,-120,107,-128), "VAN-EDM":(7,107,-128,285,-370),
}


def name(t):
    full = t["placeName"]["default"]+" "+t["commonName"]["default"]
    return "Montreal Canadiens" if full=="Montr\u00e9al Canadiens" else full


def schedule(folder,events):
    files = json.loads(pin((folder/"receipts.json").read_bytes(),RECEIPTS))
    fixtures,prior = {},set()
    for stamp,meta in files.items():
        assert meta["status"]==200 and meta["url"]=="https://api-web.nhle.com/v1/schedule/"+stamp
        raw = pin((folder/(stamp+".json")).read_bytes(),meta["sha256"])
        for day in json.loads(raw)["gameWeek"]:
            if day["date"]>"2026-11-11":
                continue
            for g in day["games"]:
                assert g["gameType"]==2
                if day["date"]<"2026-11-06":
                    assert "2026-10-28"<=day["date"] and g["id"] not in prior
                    assert g["gameState"]=="OFF"
                    prior.add(g["id"])
                    continue
                key = name(g["awayTeam"]),name(g["homeTeam"])
                assert key not in fixtures
                fixtures[key] = (day["date"],g,meta)
    assert len(prior)==63 and len(fixtures)==37
    games = []
    for e in sorted(events,key=group):
        if not e["physical_game"]:
            assert e["game"]=="Away Goals @ Home Goals"
            continue
        date,g,meta = fixtures[e["away"],e["home"]]
        start,book = dt(g["startTimeUTC"]),dt(e["start_utc"])
        delta = (book-start).total_seconds()
        assert delta in (0,480) and dt(e["quote_captured_utc"])<min(start,book)
        games.append(dict(batch=e["batch_id"],event_id=e["event_id"],nhl_id=g["id"],date=date,
            matchup=g["awayTeam"]["abbrev"]+"-"+g["homeTeam"]["abbrev"],capture=e["quote_captured_utc"],
            nhl_start=g["startTimeUTC"],book_start=e["start_utc"],book_minus_nhl_seconds=int(delta),
            url=meta["url"],received=meta["received"],schedule_sha256=meta["sha256"]))
    assert len(games)==59 and len({g["nhl_id"] for g in games})==len({g["event_id"] for g in games})==37
    assert len({(g["nhl_id"],g["event_id"]) for g in games})==37
    return games


def raw_sides(a,e,quotes):
    assert a["live"] is False and a["type"]=="GAMEEVENT" and a["sport"]=="HCKY" and a["status"]=="U"
    assert a["id"]==e["event_id"] and a["description"]==e["game"]
    assert len(a["competitors"])==2 and {t["home"]:t["name"] for t in a["competitors"]}=={True:e["home"],False:e["away"]}
    assert a["startTime"]==int(dt(e["start_utc"]).timestamp()*1000)
    lines, = [d for d in a["displayGroups"] if d["description"]=="Game Lines" and d["defaultType"] and not d["alternateType"]]
    markets = [m for m in lines["markets"] if m["period"]["main"] and not m["period"]["live"] and m["period"]["description"]=="Game"]
    assert len(markets)==3
    index = {(q["market"],q["side"]):q for q in quotes}
    assert len(index)==len(quotes)==6
    for m in markets:
        market = {"2W-12":"Moneyline","2W-HCAP":"Spread","2W-OU":"Total"}[m["key"]]
        assert m["status"]=="O" and len(m["outcomes"])==2
        for o in m["outcomes"]:
            side = {"A":"Away","H":"Home","O":"Over","U":"Under"}[o["type"]]
            q = index.pop((market,side))
            assert q["batch_id"]==RETRY and group(q)==group(e)
            assert o["status"]=="O" and o["description"]==(side if market=="Total" else e[side.lower()])
            p = o["price"]
            assert num(p["american"])==num(q["odds_american"]) and num(p.get("handicap"))==num(q["line"])
            yield dict(event_id=e["event_id"],quote_id=q["quote_id"],cohort=q["quote_cohort_id"],
                captured=q["quote_captured_utc"],market=market,side=side,line=q["line"],american=q["odds_american"],
                market_id=m["id"],outcome_id=o["id"],price_id=p["id"])
    assert not index


def multiset(rows):
    return Counter(json.dumps(r,sort_keys=True) for r in rows)


def evidence(path,batch,events,quotes,scores,sources,official):
    pin(path.read_bytes(),ARCHIVES[batch])
    files,sides = [],[]
    with ZipFile(path) as z:
        man = json.loads(z.read("SOURCE_MANIFEST.json"))
        hashes = man["file_sha256"]
        assert hashes["models/nhl_day0_production.py"]==DAY0
        if batch==FIRST:
            old = json.loads((HERE/"../../results/2026-12-22-nhl-nov7-damaged-archive.json").read_bytes())
            assert all(hashes[k]==v for k,v in old["verified_nhl_members"].items())
        for k,v in sorted(hashes.items()):
            if "nhl" not in k.lower() and k!="FETCH_MANIFEST.json":
                continue
            present = k in z.namelist()
            if present:
                pin(z.read(k),v)
            else:
                assert batch==FIRST and k.startswith(("nhl_events/","nhl_new_events/","scripts/"))
            files.append(dict(batch=batch,archive_sha256=ARCHIVES[batch],packaged=man["packaged_utc"],
                              member=k,expected_sha256=v,verified=int(present)))
        for k in ("NHL_main_board.csv","NHL_DAY0_ALL_SCORES.csv"):
            assert hashes[k]==sources[batch,k]
        model = json.loads(z.read("NHL_DAY0_MODEL_MANIFEST.json"))
        assert (model["games"],model["all_model_rows"],model["v15_unscored"])==(12,144,24)
        boards = [r for r in records(z.read("NHL_main_board.csv")) if r["pregame"]=="True"]
        lookup = {e["event_id"]:e for e in events if e["batch_id"]==batch}
        assert len(lookup)==len(boards)==12
        assert multiset(boards)==multiset(json.loads(e["raw_board_json"]) for e in lookup.values())
        assert multiset(records(z.read("NHL_DAY0_ALL_SCORES.csv")))==multiset(
            json.loads(s["source_row_json"]) for s in scores if s["batch_id"]==batch)
        fetch, = [f for f in json.loads(z.read("FETCH_MANIFEST.json")) if f["sport"]=="NHL"]
        raw = z.read("NHL_league_raw.json")
        assert len(raw)==fetch["bytes"] and dt(fetch["captured_utc"])<dt(man["packaged_utc"])
        if batch==FIRST:
            assert raw==b"{}" and fetch["events"]==0 and len({e["quote_captured_utc"] for e in lookup.values()})==12
            assert all(dt(fetch["captured_utc"])<dt(e["quote_captured_utc"])<dt(man["packaged_utc"]) for e in lookup.values())
            return files,sides
        league, = json.loads(raw)
        assert len(league["events"])==fetch["events"]==14
        for a in league["events"]:
            if a["live"]:
                continue
            e = lookup.pop(a["id"])
            assert dt(e["quote_captured_utc"])==dt(fetch["captured_utc"])
            for r in raw_sides(a,e,[q for q in quotes if group(q)==group(e)]):
                sides.append(dict(**r,nhl_id=official[group(e)]["nhl_id"],url=fetch["endpoint"],
                                  raw_sha256=sha256(raw).hexdigest()))
        assert not lookup and len(sides)==72
        for col,n in (("quote_id",72),("market_id",36),("outcome_id",72),("price_id",72)):
            assert len({r[col] for r in sides if r[col]})==n
    return files,sides


def compare(official,events,scores):
    rows = []
    for e in sorted(events,key=group):
        b = e["batch_id"]
        if not e["physical_game"] or b not in (FIRST,RETRY,START):
            continue
        g = official[group(e)]
        m = g["matchup"]
        r = json.loads(e["raw_board_json"])
        if b==START:
            if m not in MORNING:
                continue
            price,p = MORNING[m]
            s, = [s for s in scores if group(s)==group(e) and s["model_version"]=="NHL_V15_FROZEN_MORNING"]
            assert num(s["model_probability"])==num(p)==num(json.loads(s["source_row_json"])["V15_P"])
            assert dt(s["model_probability_asof_utc"])<dt("2026-11-06T13:46:33.529Z")<dt(g["capture"])
            assert num(r["total_line"])==num(s["quoted_line"])==num("6.5")
            expected = (6.5,None,price,None,None)
        else:
            expected = LATER[m]
            assert dt(g["capture"])<dt("2026-11-07T06:20:36.432Z")<dt(g["nhl_start"])
        fields = ("total_line","over_odds","under_odds","away_ml_odds","home_ml_odds")
        diffs = [k for k,v in zip(fields,expected) if v is not None and num(v)!=num(r[k])]
        rows.append(dict(batch=b,nhl_id=g["nhl_id"],matchup=m,capture=g["capture"],
                         chat_under=expected[2],board_under=r["under_odds"],probability_check="DISPLAY_MATCH" if b==START else "EV_ONLY",
                         ou_match=int(all(k not in diffs for k in fields[:3])),
                         ml_match="" if b==START else int(all(k not in diffs for k in fields[3:])),
                         differing_fields="|".join(diffs),enrollment="BLOCKED"))
    assert len(rows)==27
    return rows


def build(data,root,retry):
    events,quotes,scores,sources = read(data)
    audit(events,quotes,scores,sources)
    games = schedule(root/"NHL_NOVEMBER_LINEAGE_20261229T112650Z",events)
    official = {(r["batch"],r["event_id"]):r for r in games}
    files,sides = [],[]
    for b,path in [(FIRST,root/"NCAABB_Nov07_recovery_20261220/Nov07_recovered.zip"),(RETRY,retry)]:
        f,q = evidence(path,b,events,quotes,scores,sources,official)
        files.extend(f)
        sides.extend(q)
    def contracts(batch):
        return {(q["event_id"],q["market"],q["side"],q["line"],q["odds_american"])
                for q in quotes if q["batch_id"]==batch}
    assert contracts(FIRST)==contracts(RETRY) and len(contracts(RETRY))==72
    chat = compare(official,events,scores)
    return dict(games=table(games),files=table(files),sides=table(sides),chat=table(chat))


if __name__=="__main__":
    for k,v in build(*map(Path,sys.argv[1:])).items():
        write_once("november_receipts_"+k,v)
