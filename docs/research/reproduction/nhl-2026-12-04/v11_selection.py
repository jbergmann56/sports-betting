"""Bounded source audit through Dec 18 only. Never join prospective outcomes or settlements."""
from collections import Counter,defaultdict
from contextlib import closing
from hashlib import sha256
from pathlib import Path
import json
import re
import sqlite3

import october_named_sources as src
from october_named_sources import HERE,local,records,csv_report,write_once

DB = Path("C:/Github/Sports-Betting/data/gambling.sqlite")
CATALOG = "bd2337eaaae2d05c0ffb0ade04f4e831cf526007d106ac24ba2c51e70f9bdbaa"
SNAPSHOT = "c5f4fc0273920a826e18b1eb3d6f9f36e491ad1c76d9da329daa4d1aba5d8b9d"
OUTPUTS = "a43f3ac1c71641fa1572912c52de525940c68e5e98758344d580c86d16205bd1"
SCORES = "e1718cc795d786af9e64917ca98cc549a93d0b60e59fbe40dc3006d31f7e250c"
FINALS = "f4e7ac8311a12cb28a08e97df3d50a096da5c20914ce3d2bcbcfe07133d390df"
DAY = "NHL-OU-DAY0-V1-2026-10-25"
V15 = "NHL-OU-CONDITIONAL-COUNT-AUTH-V6-2026-10-22"
START,END = "2026-12-14","2026-12-18"
MARKERS = ("earlycomposite","lateoverconsensus","segmentrouter","pldistributionblend","skellampl",
           "week8plus","plcomposite","lateover","poissontotal","structuralplus","segmentregistry",
           "dispatchorder","w8plus","compositepl","net10","consensusover","thresholdregistry",
           "regimeboundary","week8","earlypl")


def rows_key(rows):
    return Counter(tuple(sorted(r.items())) for r in rows)


def selection(original,saved):
    if not saved or rows_key(saved)!=rows_key([r for r in original if r["internal_ev"] and float(r["internal_ev"])>0]):
        raise ValueError("Snapshot differs from positive stored EV subset")
    assert all(r["quote_status"]=="SAVED_INPUT_UNVERIFIED" for r in original)
    groups = defaultdict(list)
    for r in saved:
        if r["market"]=="OU" and r["forecast_version"] in (DAY,V15):
            groups[r["game"],r["line"]].append(r["forecast_version"])
    return groups


def catalog(db):
    db.execute("PRAGMA query_only=ON")
    db.execute("BEGIN")
    files = list(db.execute(src.QUERY))
    assert len(files)==452 and sha256("".join(r[0].lower()+"\n" for r in files).encode()).hexdigest()==CATALOG
    hits,raw,state = defaultdict(list),{},[]
    for h,size,n,_,_,name in files:
        parts = list(db.execute("SELECT chunk_no,data FROM md_source_file_chunks WHERE sha256=? ORDER BY chunk_no",(h,)))
        b = src.checked(parts,h,n,size)
        raw[h] = b
        clean = re.sub(rb"[^a-z0-9]",b"",b.lower())
        for m in MARKERS:
            if m.encode() in clean:
                hits[m].append(h)
        if name.endswith("nhl-v11-state.json"):
            state.append(h)
    assert len(state)==4
    mixed, = hits["w8plus"]
    found = [r for r in records(raw[mixed]) if "w8plus" in str(r).lower()]
    assert len(found)==124 and all(r["sport"]=="NCAAFB" for r in found)
    assert all(b"independent Poisson totals research" in raw[h] for h in hits["poissontotal"])
    assert all(re.search(rb"early[^a-zA-Z0-9]+playoff",raw[h],re.I) for h in hits["earlypl"])
    assert {m:len(hs) for m,hs in hits.items()}=={"week8":136,"earlypl":11,"w8plus":1,"poissontotal":2}
    return raw,state,[dict(marker=m,files=len(hits[m]),catalog_sha256=CATALOG) for m in MARKERS]


def state_history(s,raw,state):
    links,chain = {},[]
    for h in state:
        o = json.loads(raw[h])
        assert o["format"]=="nhl-v11-state/1"
        parent = o["parent_sha256"]
        assert parent not in links
        links[parent] = h
    parent = None
    while parent in links:
        h = links[parent]
        assert h not in {r["sha256"] for r in chain}
        t = json.loads(raw[h])["tables"]
        r = dict(sha256=h,parent=parent)
        for table in ("snapshots","gs_snapshots"):
            official = set(s.execute(f"SELECT * FROM {table} WHERE date<=?",(END,)))
            rows = [tuple(x) for x in t.get(table,[]) if x[0]<=END]
            assert len(set(rows))==len(rows) and set(rows)<=official
            if parent is not None:
                assert set(rows)==official
            r[table]=len(rows)
        chain.append(r)
        parent = h
    assert len(chain)==4
    return chain


def match(day,original,subs,selected,official,score):
    grouped = defaultdict(dict)
    key = lambda r,version:(r["game"],r["selection"],r["line"],r[version])
    ref = {key(r,"forecast_version"):r for r in original if r["market"]=="OU" and r["forecast_version"] in (DAY,V15)}
    assert len(ref)==len(subs)==len({key(r,"model_version") for r in subs})==4*len(selected)
    for r in subs:
        q = ref[key(r,"model_version")]
        assert r["date"]==day and r["game_id"]=="NHL:"+day+":"+r["game"].replace(" ","")
        for a,b in (("model_p_win","p_win"),("model_p_push","p_push"),("american_odds","american_odds"),
                    ("model_ev","internal_ev")):
            assert r[a]==q[b]
        grouped[r["game"],r["line"]][r["model_version"],r["selection"]]=r
    assert grouped.keys()==selected.keys()
    labels = Counter()
    matched = []
    for (game,line),entries in sorted(grouped.items()):
        gid,goals = official[day,game]
        result = score[gid]
        assert (result["league_date"],result["total_line"],int(result["final_goals"]))==(day,line,goals)
        for version,k in ((DAY,"day0_rps"),(V15,"v15_rps")):
            a,b = [entries[version,side] for side in ("Over","Under")]
            assert a["model_p_push"]==b["model_p_push"]
            p,q,push = float(a["model_p_win"]),float(b["model_p_win"]),float(a["model_p_push"])
            assert min(p,q,push)>=0 and abs(p+q+push-1)<1e-9
            rps = ((p-int(goals>float(line)))**2+(q-int(goals<float(line)))**2)/2
            assert abs(rps-float(result[k]))<1e-12
        choice, = selected[game,line]
        labels[choice]+=1
        matched.append(dict(date=day,game_id=gid,total=line,selected_release=choice,both_sides_verified=1,
                            complete_file_pair=1,snapshot_pair=0,issuance="UNVERIFIED"))
    return matched,labels


def run(db,s,home):
    if not __debug__:
        raise RuntimeError("Assertions required")
    raw,state,markers = catalog(db)
    s.deserialize(raw[SNAPSHOT])
    s.execute("PRAGMA trusted_schema=OFF")
    s.execute("PRAGMA query_only=ON")
    chain = state_history(s,raw,state)
    results = HERE.parents[1]/"results"
    ids = records(local(results/"2026-12-26-nhl-v11-output-identities.csv",OUTPUTS))
    outcomes = records(local(results/"2026-12-26-nhl-v11-retrospective-totals.csv",SCORES))
    score = {r["game_id"]:r for r in outcomes}
    assert len(score)==len(outcomes)==35
    b = (home/"Documents/ChatGPT/Gambling/outputs/NHL_V11_FINALS_20261226T061008Z/schedule.json").read_bytes()
    assert sha256(b).hexdigest()==FINALS
    official = {}
    for block in json.loads(b)["gameWeek"]:
        if START<=block["date"]<=END:
            for game in block["games"]:
                assert game["gameState"] in ("OFF","FINAL")
                a,h = game["awayTeam"],game["homeTeam"]
                k = block["date"],a["abbrev"]+" @ "+h["abbrev"]
                assert k not in official
                official[k] = str(game["id"]),a["score"]+h["score"]
    summary,matched = [],[]
    query = "SELECT date,sha,observed_utc,forecast_json FROM snapshots WHERE date BETWEEN ? AND ? ORDER BY date"
    for day,digest,ts,data in s.execute(query,(START,END)):
        run, = {r["run_id"] for r in outcomes if r["league_date"]==day}
        paths = dict(db.execute("SELECT stage_path,source_sha256 FROM md_run_inputs WHERE run_id=?",(run,)))
        (a,b), = {(r["day0_csv_sha256"],r["v15_csv_sha256"]) for r in ids if r["run_id"]==run}
        gs = set()
        attempts = [r for r in ids if r["run_id"]==run]
        assert attempts
        for entry in attempts:
            assert (a,b)==(entry["day0_csv_sha256"],entry["v15_csv_sha256"])
            prefix = entry["receipt_path"].removesuffix("daily_receipt.json")+"run/scored/"
            assert (paths[prefix+"day0_all.csv"],paths[prefix+"v15_all.csv"])==(a,b)
            assert paths[prefix+("all_scored.csv" if day==END else "individual_scored.csv")]==digest
            if prefix+"grand_salami.csv" in paths:
                gs.add(paths[prefix+"grand_salami.csv"])
        original,saved = records(raw[digest]),json.loads(data)
        selected = selection(original,saved)
        subs = [r for x in (a,b) for r in records(raw[x]) if r["market"]=="OU" and r["model_version"] in (DAY,V15)]
        games,labels = match(day,original,subs,selected,official,score)
        matched.extend(games)
        assert len(original)==len(games)*18
        archived = list(s.execute("SELECT sha,spec_json,rows_json,observed_utc FROM gs_snapshots WHERE date=?",(day,)))
        source,gs_id = "",""
        if archived:
            source, = gs
            (gs_id,spec,lines,seen), = archived
            board = json.loads(spec)
            assert board["date"]==day and board["quote_status"]=="USER_PASTED_UNAUTHENTICATED"
            assert seen==ts and len(board["game_ids"])==len(games)
            assert len(json.loads(lines))==6 and rows_key(json.loads(lines))==rows_key(records(raw[source]))
        else:
            assert day==END
        summary.append(dict(date=day,run_id=run,board_ingestion_bound=ts,individual_sha256=digest,all_rows=len(original),
                            stored_rows=len(saved),selected_ml=sum(r["market"]=="ML" for r in saved),
                            selected_pl=sum(r["market"]=="PL" for r in saved),selected_ou=sum(r["market"]=="OU" for r in saved),
                            complete_pairs=len(games),only_day0=labels[DAY],only_v15=labels[V15],
                            gs_snapshot_id=gs_id,gs_file_sha256=source,gs_rows_verified=6*len(archived)))
    assert len(matched)==len({r["game_id"] for r in matched})==35
    return markers,chain,summary,matched


if __name__=="__main__":
    with closing(sqlite3.connect(DB.as_uri()+"?mode=ro",uri=True)) as db,closing(sqlite3.connect(":memory:")) as s:
        for name,rows in zip(("markers","chain","coverage","pairs"),run(db,s,Path.home()),strict=True):
            write_once("v11_selection_"+name,csv_report(rows))
