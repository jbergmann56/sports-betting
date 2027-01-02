"""Trace original source rows to market choices. No new prices or forecast execution."""
import ast
from collections import Counter, defaultdict
from datetime import date, timedelta
from decimal import Decimal as D, InvalidOperation
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path
import sys
from zipfile import ZipFile

import gap_training_support as gap
import june_revisions as june
import schema_market_support as sm
import workbook_price_conflicts as wc
from slate_composition import HERE, local, records, csv_report, write_once

PLAN = "0954ac89efb93203ea09b8ab3e048af4fc2585548aaf9f422b50fed9086afa2b"
SBR = "878c961c544c1b291c1f0dae1649e876b42452a4bacfc6ed1d16f40d6edb8a1d"
INITIAL = "455aa613d1f9d643b9874f107c63b4784eabff4240c51d6c17f3303cbabacda8"
FIRST = "8e7abeb60db265c9a16225b18237469826c39b1888e83554a0c527a25705cb41"
TRAINING = "d8178e3208e4808af952b2aa1306a44ce2d4a56d004986f52fd896093c08caee"
FIELDS = gap.FIELDS
SOURCE = gap.SOURCE
COLS = {"ML":"RS","PL":"OPQ","OU":"TU"}
MARKETS = tuple(FIELDS)


def number(x):
    if x is None:
        return None
    try:
        v = D(str(x).strip().replace(",","").replace("$","").replace("(","-").replace(")",""))
    except InvalidOperation:
        return None
    return v if v.is_finite() else None


def odds(x):
    s = str(x).strip().replace("(","").replace(")","").replace("\u2212","-")
    if s.upper() in ("EVEN","EV","EVS"):
        return D(100)
    n = number(s)
    return n if n is not None and 100<=abs(n)<=10000 else None


def bounded(x,total=False,special=False):
    v = number(x)
    if v is None:
        return None
    if total:
        return v if special or 2<=v<=12 else None
    return v if abs(v)==D("1.5") else None


def parse(c,special=False):
    prices = str(c.get("U")).strip().split("/")
    a,b = map(odds,prices) if len(prices)==2 else (None,None)
    return {"ML":(odds(c.get("R")),odds(c.get("S"))),
            "PL":(odds(c.get("O")),odds(c.get("P")),bounded(c.get("Q"))),
            "OU":(a,b,bounded(c.get("T"),True,special))}


def oriented(values,reverse):
    if not reverse:
        return values
    a,b,l = values["PL"]
    return {"ML":values["ML"][::-1],"PL":(b,a,None if l is None else -l),"OU":values["OU"]}


def valid(pair):
    # Preserve the original floating-point boundary, including its inclusive limits.
    def implied(x):
        x = float(x)
        return 100/(100+x) if x>0 else -x/(100-x)
    return None not in pair[:2] and .94<=sum(map(implied,pair[:2]))<=1.25


def status(m,v,ambiguous=False):
    if all(x is None for x in v):
        return "ABSENT"
    if ambiguous and m=="PL":
        return "AMBIGUOUS"
    if None in v:
        return "INCOMPLETE"
    if m!="OU" and not valid(v):
        return "INVALID_PAIR"
    return "COMPLETE"


def source_choice(m,group,archive):
    for item in sorted(group,key=lambda r:r["row"]):
        if item["blocked"]:
            continue
        v = item["values"][m]
        if m=="OU":
            if v[2] is None:
                continue
            if v[:2]==(None,None) and archive and archive[m][2] is not None:
                break
        elif status(m,v,item["ambiguous"])!="COMPLETE":
            continue
        return "Workbook",item["row"],v
    if archive:
        v = archive[m]
        if (v[2] is not None if m=="OU" else status(m,v)=="COMPLETE"):
            return gap.SBR,None,v
    return "",None,(None,)*len(FIELDS[m])


def archive_rows(raw,script,teams,w):
    # Reuse the frozen exclusion identifiers. Do not read scores or rebuild exclusions.
    names = {v.split(" ",1)[-1]:k for k,v in teams.items()}
    names.update(ast.literal_eval(script.split("NICK.update(",1)[1].split("})",1)[0]+"}"))
    mapping = {(x["date"],x["away_abbr"],x["home_abbr"]):str(x["game_id"]) for x in w["games"]}
    rejected = {int(x["record_id"][3:]) for x in w["audit"] if x["issue_type"]=="archive_score_conflict"}
    assert len(mapping)==6551 and len(rejected)==3 and len(raw)==2809
    out = {}
    for n,z in enumerate(raw):
        stamp = str(int(z["date"]))
        day = date(int(stamp[:4]),int(stamp[4:6]),int(stamp[6:]))
        if z["season"]==2020 and day.year==2020 and day.month<=3:
            day = day.replace(year=2021)
        gid = mapping.get((day.isoformat(),names.get(z["away_team"]),names.get(z["home_team"])))
        if not gid or n in rejected:
            continue
        out[gid] = {"ML":(odds(z["away_close_ml"]),odds(z["home_close_ml"])),
                    "PL":(odds(z["away_close_spread_odds"]),odds(z["home_close_spread_odds"]),
                          bounded(z["away_close_spread"])),
                    "OU":(None,odds(z["close_over_under_odds"]),bounded(z["close_over_under"],True)),
                    "index":n}
    return out


def origin(c,forms,i,m):
    refs = [k for k in COLS[m] if k+str(i) in forms]
    if not refs:
        return "literal"
    if all(number(forms[k+str(i)][0]) is not None and number(forms[k+str(i)][0])==number(c.get(k)) for k in refs):
        return "constant"
    return "derived"


def sources(w,cells,forms,norm):
    groups = defaultdict(list)
    all_rows = []
    for x in w["source"]:
        i = x["source_row"]
        c,n = cells[i],norm[str(i)]
        gid = str(int(x["game_id"])) if x["game_id"] else ""
        assert n["game_id"]==gid and n["identity_status"]==x["identity_status"]
        if gid:
            assert (x["date"],x["away"],x["home"])==(n["date"],n["away"],n["home"])
        assert (x["source_away"],x["source_home"])==(c.get("K"),c.get("L"))
        serial = c.get("C")
        day = (date(1899,12,30)+timedelta(days=int(serial))).isoformat() if serial else None
        assert day==x["source_date"]
        special = x["source_type"].startswith("SPECIAL")
        prices = parse(c,special)
        for m,keys in FIELDS.items():
            for key,v in zip(keys,prices[m]):
                field = "source_"+("total" if key=="total_line" else key)
                assert v==number(x[field])==number(n[field]),(i,field,c.get("U"),v,x[field])
        ambiguous = x["source_year"]==2025 and x["source_type"]=="SPREAD" and prices["ML"]==(None,None)
        assert int(ambiguous)==x["price_mapping_ambiguous"]
        raw = dict(row=i,gid=gid,day=day,names=(c.get("K"),c.get("L")),identity=x["identity_status"],
                   blocked=bool(x["identity_requires_review"] or x["opponent_repair"]),ambiguous=ambiguous,
                   direction=x["reversed_orientation"],special=special,year=int(x["season_end"]),
                   values=oriented(prices,x["reversed_orientation"]),written=prices,
                   origins={m:origin(c,forms,i,m) for m in MARKETS},raw=c)
        if gid:
            raw["mapped"] = (x["date"],x["away"],x["home"])
            assert not special
            groups[gid].append(raw)
        all_rows.append(raw)
    assert len(norm)==len(all_rows)==len({r["row"] for r in all_rows})==2654
    return groups,all_rows


def load_files(home):
    dl,root = home/"Downloads",home/"Documents/ChatGPT/Gambling/outputs"
    w = sm.eb.source(dl)
    with ZipFile(dl/"NHL_ANALYSIS_AND_AUDIT_BUNDLE.zip") as z:
        def get(k,pin):
            return sm.eb.pin(z.read(k),pin)
        script = get("scripts/rebuild_nhl.py",wc.wl.wf.SCRIPT).decode()
        raw = json.loads(get("data/raw/sbr_historical_odds.json",SBR))
        teams = json.loads(get("data/audit_initial.json",INITIAL))["teams"]
        cells,forms = sm.wb.source_cells(get(sm.wb.WORKBOOK,sm.eb.WB))
        norm = wc.wl.indexed(records(get(sm.wb.SOURCE,wc.wl.NORMAL)),"source_row")
    archive = archive_rows(raw,script,teams,w)
    groups,rows = sources(w,cells,forms,norm)
    _,files = sm.reg.archives(dl/"NHL_SEGMENT_CHAMPION_CHALLENGER_PACKAGE.zip",
            root/"NHL_RESEARCH_20261205_RECOVERED/NHL_MODEL_CURRENT_AUTHORITATIVE.zip")
    return w,files[sm.reg.BASE],groups,rows,archive

def joined(values):
    return " ".join(str(x) if x is not None else "-" for x in values)


def raw_flags(x,m):
    # Preserve indicators of discarded nonempty cells, separate from missing cells.
    c = x["raw"]
    v = x["written"][m]
    if m=="OU":
        return int(bool(c.get("U")) and None in v[:2] or bool(c.get("T")) and v[2] is None)
    return int(any(c.get(k) and y is None for k,y in zip(COLS[m],v)))


def conflicts(group,m,eligible_only):
    keys = set()
    for x in group:
        values = x["values"][m]
        if None in values:
            continue
        if eligible_only and (x["blocked"] or status(m,values,x["ambiguous"])!="COMPLETE"):
            continue
        keys.add(values)
    return int(len(keys)>1)


def selection(w,base,groups,archive):
    master = {str(r["game_id"]):r for r in w["games"]}
    gaps = gap.index(records(local(HERE/"gap_edition_fields.csv",gap.GAPS)))
    support = records(local(HERE/"gap_training_support.csv",TRAINING))
    assert sum(len(v) for v in gaps.values())==1086
    checked,used,totals = set(),{},defaultdict(Counter)
    output = []
    for r in sorted(base,key=lambda x:x["game_id"]):
        gid,y = r["game_id"],int(r["season_end"])
        g = master[gid]
        assert (r["date"],r["away_abbr"],r["home_abbr"],y)==(g["date"],g["away_abbr"],g["home_abbr"],g["season_end"])
        group = groups.get(gid,[])
        assert len(group)==int(r["source_record_count"])
        assert all(x["mapped"]==(g["date"],g["away_abbr"],g["home_abbr"]) for x in group)
        assert r["start_time_utc"]==g["start_time_utc"]
        out = dict(game_id=gid,year=y,date=r["date"],start=r["start_time_utc"],away=r["away_abbr"],home=r["home_abbr"],
                   rows=joined(x["row"] for x in group),archive_index=archive.get(gid,{}).get("index",""))
        for m,p in SOURCE.items():
            source,i,prices = source_choice(m,group,archive.get(gid))
            assert source==r[p+"_source"]==(g[p+"_source"] or "")
            assert gap.ORIGIN[source]==r[p+"_snapshot"]==(g[p+"_snapshot"] or "")
            assert i==number(r[p+"_source_row"])==number(g[p+"_source_row"])
            assert prices==tuple(number(r[k]) for k in FIELDS[m])==tuple(number(g[k]) for k in FIELDS[m])
            missing = {k for k,v in zip(FIELDS[m],prices) if v is None}
            if y<=2022:
                assert missing==set(gaps.get((gid,m),{}))
                if missing:
                    checked.add((gid,m))
            if m=="OU":
                for key,v in zip(("over_roi_eligible","under_roi_eligible","total_line_eligible"),prices):
                    assert int(r[key])==g[key]==int(v is not None and prices[2] is not None)
            else:
                assert int(r[p+"_eligible"])==g[p+"_eligible"]==int(not missing and valid(prices))
            if i is not None:
                assert (i,m) not in used
                used[i,m] = gid
            out[m+"_source"] = {gap.SBR:"CLOSING","Workbook":"WORKBOOK","":"ABSENT"}[source]
            out[m+"_row"] = i or ""
            out[m+"_values"] = joined(prices)
            out[m+"_complete"] = int(not missing)
            out[m+"_raw_conflict"] = conflicts(group,m,False)
            out[m+"_conflict"] = conflicts(group,m,True)
            summary = totals[y,m,source]
            summary["games"]+=1
            summary["complete"]+=int(not missing)
            summary["missing"]+=len(missing)
            for k in ("raw_conflict","conflict"):
                summary[k]+=out[m+"_"+k]
        output.append(out)
    assert len(master)==len(output)==len({x["game_id"] for x in output})==6551 and checked==set(gaps)
    stats = []
    for (y,m,source),c in sorted(totals.items()):
        ref = [x for x in support if x["year"]==str(y) and x["market"]==m and x["source"]==source]
        if y<=2022:
            for k,field in (("games","outcome_games"),("missing","missing_fields"),("complete","price_games")):
                assert c[k]==sum(int(x[field])+(int(x["pushes"]) if k=="complete" else 0) for x in ref)
        stats.append(dict(year=y,market=m,source=source or "ABSENT",**c))
    return output,stats,used


def source_ledger(rows,used):
    ledger = []
    for x in rows:
        i = x["row"]
        r = dict(row=i,year=x["year"],game_id=x["gid"],written_date=x["day"] or "",
                 identity=x["identity"],special=int(x["special"]),reversed=x["direction"],
                 excluded_identity=int(x["blocked"]),ambiguous_PL=int(x["ambiguous"]))
        for m in MARKETS:
            r[m+"_written"] = joined(x["written"][m])
            r[m+"_state"] = "SPECIAL" if x["special"] else status(m,x["written"][m],x["ambiguous"])
            r[m+"_rejected_cell"] = raw_flags(x,m)
            r[m+"_origin"] = x["origins"][m]
            r[m+"_selected"] = int((i,m) in used)
            if r[m+"_selected"]:
                assert used[i,m]==x["gid"] and not x["blocked"]
        ledger.append(r)
    return ledger


def repeated(rows):
    buckets = defaultdict(lambda:defaultdict(list))
    for x in rows:
        if not x["gid"] or not x["day"] or x["special"]:
            continue
        key = tuple(x["written"][m] for m in MARKETS)
        if all(None not in pair for pair in key):
            buckets[x["day"],key][x["gid"]].append(x)
    for (day,key),games in sorted(buckets.items()):
        for a,b in combinations(sorted(games),2):
            yield day,key,games[a],games[b]

def full_versions(root):
    # The June and October exports include the previous seasons. The November exports start at 1981.
    out = {}
    for folder,meta in (("1644",june.VERIFIED),("1609",sm.oct23.REVISIONS),("1526",sm.old.REVISIONS)):
        for rev,info in meta.items():
            raw = (root/("NHL_WORKBOOK_FIELDS_20261229T"+folder+"Z")/(rev+".json")).read_bytes()
            obj = json.loads(sm.eb.pin(raw,info[-1]))
            assert obj["fileId"]==sm.SHEET and obj["revision"]==rev and obj["columns"]=="C K L O P Q R S T U"
            stamp = dict(june.LISTED)[rev] if folder=="1644" else info[0]
            assert obj["modified"]==stamp
            out[rev]=(stamp,obj["rows"])
    return out


def earlier_index(full,days):
    # Require explicit calendar years. No date inference from adjacent rows.
    out = {}
    for rev,(stamp,rows) in full.items():
        index = defaultdict(list)
        for n,row in enumerate(rows,1):
            if row[0] not in days:
                continue
            index[days[row[0]],*row[1:3]].append((n,{m:sm.revision_key(row,m) for m in MARKETS}))
        out[rev]=(stamp,index)
    return out


def evidence(home,rows,games,used):
    root = home/"Documents/ChatGPT/Gambling/outputs"
    meta = records(local(HERE/"schema_market_revisions.csv",wc.projection.PIN))
    later = {rev:(stamp,index) for rev,stamp,index in wc.versions(root,{"schema_market_revisions":meta})}
    matches = list(repeated(rows))
    days = {}
    for day,*_ in matches:
        d = date.fromisoformat(day)
        for text in (d.strftime("%m/%d/%Y"),f"{d.month}/{d.day}/{d.year}"):
            days[text] = day
    earlier = earlier_index(full_versions(root),days)
    assert len(earlier)==8 and len(later)==22 and len(set(earlier)|set(later))==25
    pricing = wc.wl.indexed(records(local(HERE/"day0_totals_training.csv",
            "e2c0b282303aa3416d9e057cc7e4826b2cf9dc96b3b567f994cfb9294de7d753")))
    first = {(x["game_id"],x["market"]):x for x in records(local(HERE/"schema_market_first.csv",FIRST))}
    books = set()
    for file,pin in (("early_boards_pairs.csv",sm.old.EARLIER),("edition_market_pairs.csv",
                     "c01d044e0fd7a91fc0f2ea065faea65f1b85bf35bd840b3ddb80929848b227fb")):
        books.update(x["game_id"] for x in records(local(HERE/file,pin)))
    pairs,checks = [],[]
    for j,(day,key,left,right) in enumerate(matches,1):
        parts = [left,right]
        item = dict(pair=j,written_date=day,ML=joined(key[0]),PL=joined(key[1]),OU=joined(key[2]))
        for prefix,group in zip(("a_","b_"),parts):
            x = group[0]
            gid = x["gid"]
            g = games[gid]
            assert len({(k["names"],k["identity"]) for k in group})==1
            assert all(k["origins"][m]!="derived" and status(m,k["written"][m],k["ambiguous"])=="COMPLETE"
                       for k in group for m in MARKETS)
            ids = [k["row"] for k in group]
            picked,training = [],[]
            for m in MARKETS:
                selected = [i for i in ids if (i,m) in used]
                if not selected:
                    continue
                n, = selected
                picked.append(n)
                assert int(g[m+"_row"])==n and g[m+"_complete"]==1
                if g["year"]==2022:
                    if m=="OU":
                        flag = pricing[gid]
                        # Use only the archived price push-exclusion flag on the identical original row and line.
                        assert (flag["date"],flag["away"],flag["home"],flag["source"])==(
                            g["date"],g["away"],g["home"],"workbook")
                        assert flag["workbook_row"]==str(n) and number(flag["line"])==key[2][-1]
                        if flag["push"]=="1":
                            continue
                        assert flag["push"]=="0"
                    training.append(m)
                else:
                    assert g["year"]==2023
                    ref = first[gid,m]
                    assert ref["source_row"]==str(n)
                    if ref["status"]=="USED":
                        training.append(m)
            assert len(set(picked))<=1 and len(picked) in (0,3)
            item.update({prefix+"game":gid,prefix+"teams":g["away"]+"-"+g["home"],prefix+"date":g["date"],
                         prefix+"rows":joined(ids),prefix+"identity":x["identity"],prefix+"selected":picked[0] if picked else "",
                         prefix+"price_cohort":joined(training),prefix+"book_overlap":int(gid in books),
                         prefix+"dated_overlap":sum(int(first.get((gid,m),{}).get("pregame_editions",0))>0 for m in MARKETS)})
        versions = earlier if day<"2022-10-01" else later
        seen = []
        for rev,(stamp,index) in sorted(versions.items(),key=lambda kv:kv[1][0]):
            mapped = []
            for group in parts:
                entries = index.get((day,*group[0]["names"]),[])
                mapped.append([n for n,k in entries if tuple(k[m] for m in MARKETS)==key])
            common = all(mapped)
            if common:
                seen.append(rev)
                assert all(wc.before(games[item[p+"game"]]["start"],stamp) for p in ("a_","b_"))
            checks.append(dict(pair=j,revision=rev,modified=stamp,first_rows=joined(mapped[0]),
                               second_rows=joined(mapped[1]),both=int(common)))
        item.update(scanned=len(versions),both=len(seen),versions=joined(seen),verified_issuance=0,replay="BLOCKED")
        pairs.append(item)
    return pairs,checks


def run(home):
    if not __debug__:
        raise RuntimeError("Assertions required")
    local(HERE/"../../decisions/2026-12-29-nhl-workbook-duplicate-protocol.md",PLAN)
    w,base,groups,rows,archive = load_files(home)
    games,summary,used = selection(w,base,groups,archive)
    ledger = source_ledger(rows,used)
    pairs,checks = evidence(home,rows,wc.wl.indexed(games),used)
    return dict(rows=ledger,games=games,summary=summary,pairs=pairs,versions=checks)


if __name__=="__main__":
    for name,rows in run(Path.home()).items():
        data = csv_report(rows)
        print(name,len(rows),sha256(data.encode()).hexdigest())
        if "--save" in sys.argv:
            write_once("workbook_duplicate_"+name,data)
