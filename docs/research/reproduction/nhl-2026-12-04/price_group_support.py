"""Historical sample sizes at recorded price cells. No refits, dispatch or new scores."""
from bisect import bisect_right
from collections import Counter, defaultdict
from decimal import Decimal as D
from hashlib import sha256
from pathlib import Path
import sys
from zipfile import ZipFile

import champion_registry_lineage as reg
from slate_composition import HERE, local, records, csv_report, write_once

PLAN = "de0637e68beeeffc6b13df32e0705be4ff309caf1fb214de00b60e9b84ba8ebe"
PINS = {
    "workbook_duplicate_games":"e8fe011aae289e28ccd074dd5d0fb4b83e6ab1847d729ba9da3497f4ab4afceb",
    "workbook_duplicate_rows":"5e310f878821e769eda24edcab72af13d85742630559e725e48cad39f68f0d6d",
    "workbook_duplicate_pairs":"98c7bdb2b64ebf90731867b530f250ff4ee2aa9246cfd4856b7ce2e3106569df",
    "champion_registry_lineage_summary":"70c07afade329e3f4f94cda9bbcb2ad62b3ab71fe20d2ffe51a88ebb1f37ab83",
}
SCENARIOS = ("conflict","repeated","nonexact","union")
YEARS = (2021,2022,2023,2024)
PREFIX = {"ML":"ml","PL":"pl","OU":"total"}
FIELDS = {"ML":["phase","price_role","odds_band"], "PL":["phase","price_role","forecast_gap_band"],
          "OU":["phase","forecast_gap_band","total_band"]}


def unique(rows,key):
    out = {r[key]:r for r in rows}
    assert len(out)==len(rows)
    return out


def phase(r):
    week = int(r["analysis_week"] or r["season_week"])
    if r["game_type"]=="P" or week>90:
        return "Playoffs"
    return "Weeks 1-7" if week<=7 else "Week 8+ regular"


def home_favorite(home,away):
    # Compare the implied prices directly. The archived ML rule gives ties to home.
    assert min(abs(home),abs(away))>=100
    if home<0 and away<0:
        return home<=away
    if home>0 and away>0:
        return home<=away
    return home<0 or home==-away==100


def ml_band(o):
    assert abs(o)>=100
    if o>=400:
        return "Dog +400+"
    if o>=250:
        return "Dog +250-399"
    if o>=150:
        return "Dog +150-249"
    if o>=100:
        return "Dog +100-149"
    if o<=-250:
        return "Favorite -250 or shorter"
    if o<=-150:
        return "Favorite -150 to -249"
    return "Favorite -100 to -149"


def gap_band(v):
    assert v.is_finite()
    return ("<-1","-1 to <-0.5","-0.5 to <0.5","0.5 to <1",">=1")[bisect_right((-1,D("-.5"),D(".5"),1),v)]


def key_for(r,m):
    if m=="ML":
        h,a = D(r["ml_home"]),D(r["ml_away"])
        fave = home_favorite(h,a)
        assert fave==(D(r["market_home_no_vig"])>=D(".5"))
        band = ml_band(h)
    elif m=="PL":
        away = D(r["pl_away"])
        assert abs(away)==D("1.5")
        fave = away>0
        band = gap_band(D(r["margin_forecast"])-away)
    else:
        assert m=="OU"
        line = D(r["total_line"])
        assert line.is_finite() and line>0
        band = ("<=5.5","6-6.5",">=7")[bisect_right((D("5.75"),D("6.75")),line)]
        return phase(r),gap_band(D(r["total_forecast"])-line),band
    return phase(r),"Home favorite" if fave else "Home underdog",band


def eligible(r,m):
    if m=="OU":
        return r["over_roi_eligible"]==r["under_roi_eligible"]=="1"
    return r[PREFIX[m]+"_eligible"]=="1"


def pushed(r,m):
    return m=="OU" and r["over_result"]=="P"


def both_selected(pairs):
    found = set()
    for r in pairs:
        assert r["a_game"]!=r["b_game"]
        if not (r["a_selected"] and r["b_selected"]):
            continue
        for p in ("a_","b_"):
            assert r[p+"date"]==r["written_date"] and r[p+"identity"]=="exact"
            assert r[p+"price_cohort"]=="ML PL OU"
            found.add(r[p+"game"])
    return found


def flags(m,g,rows,repeated):
    n = g[m+"_row"]
    nonexact = False
    if n:
        r = rows[n]
        assert r["game_id"]==g["game_id"] and r[m+"_selected"]=="1" and g[m+"_source"]=="WORKBOOK"
        nonexact = r["identity"]!="exact"
    else:
        assert g[m+"_source"]=="CLOSING"
    result = dict(conflict=g[m+"_conflict"]=="1",repeated=g["game_id"] in repeated,nonexact=nonexact)
    result["union"] = any(result.values())
    return result


def recorded_key(r,m):
    fields = FIELDS[m]
    used = r["champion_backoff_level"].split("+")
    assert used and fields[:len(used)]==used
    assert r["champion_fields"]=="+".join(fields) and r["champion_schema"]=="0"
    assert r["champion_cell"]==" | ".join(k+"="+r[k] for k in used)
    return tuple(r[k] for k in used)


def load(home):
    local(HERE/"../../decisions/2026-12-29-nhl-price-support-protocol.md",PLAN)
    files = {n:records(local(HERE/(n+".csv"),h)) for n,h in PINS.items()}
    seg = home/"Downloads/NHL_SEGMENT_CHAMPION_CHALLENGER_PACKAGE.zip"
    auth = home/"Documents/ChatGPT/Gambling/outputs/NHL_RESEARCH_20261205_RECOVERED/NHL_MODEL_CURRENT_AUTHORITATIVE.zip"
    model,data = reg.archives(seg,auth)
    with ZipFile(seg) as z:
        raw = z.read(reg.SCRIPT)
        assert sha256(raw).hexdigest()==reg.MEMBERS[reg.SCRIPT]
        script = raw.decode()
        assert "include_lowest=True,right=False" in script and "h.target.notna()" in script
    games = unique(files["workbook_duplicate_games"],"game_id")
    rows = unique(files["workbook_duplicate_rows"],"row")
    reps = both_selected(files["workbook_duplicate_pairs"])
    summary = unique(files["champion_registry_lineage_summary"],"track")
    base = unique(data[reg.BASE],"game_id")
    assert set(base)==set(games) and len(base)==6551 and len(rows)==2654 and len(reps)==10
    dates = defaultdict(list)
    for gid,r in base.items():
        y = int(r["season_end"])
        dates[y].append(r["date"])
        assert int(r["base_fit_through_season"])==y-1
        assert r["base_calibration_through_season"]==(str(y-1) if y>2021 else "")
        g = games[gid]
        assert (g["date"],g["away"],g["home"],g["year"])==(r["date"],r["away_abbr"],r["home_abbr"],r["season_end"])
        for m,p in PREFIX.items():
            assert g[m+"_row"]==r[p+"_source_row"] and int(g[m+"_complete"])==int(eligible(r,m))
    assert all(max(dates[y])<min(dates[y+1]) for y in YEARS)
    assert reg.LIMIT==50
    return model,data,games,rows,reps,summary


def verify_track(m,context):
    model,data,games,rows,reps,summary = context
    track = m+"_price"
    ref = summary[track]
    fields = FIELDS[m]
    assert model["selected_schemas"][track]==0 and model["schemas"][track][0]==fields
    cells = [s for s in data[reg.REGISTRY] if s["track"]==track]
    assert len(cells)==int(ref["cells"]) and all(s["schema"]=="0" for s in cells)
    nodes = {tuple(s["segment"].split(" | ")):s for s in cells}
    assert len(nodes)==len(cells)
    preds = unique([r for r in data[reg.PRED] if r["track"]==track],"game_id")
    ids,tests,observed = {},[],set()
    members = defaultdict(set)
    for r in data[reg.BASE]:
        if not eligible(r,m):
            continue
        gid,y = r["game_id"],int(r["season_end"])
        key = key_for(r,m)
        if y>=2023:
            p = preds[gid]
            observed.add(gid)
            assert (p["date"],p["away_abbr"],p["home_abbr"],p["season_end"])==(
                    r["date"],r["away_abbr"],r["home_abbr"],r["season_end"])
            assert int(p["prediction_fit_through_season"])==y-1 and p["champion_schema_selected_in"]=="2023"
            assert key==tuple(p[f] for f in fields),(gid,key,m)
            tests.append((y,gid,recorded_key(p,m),int(p["champion_evidence_n"])))
        if y>2024 or pushed(r,m):
            continue
        assert gid not in ids and key in nodes,(m,gid,key)
        ids[gid]=(y,key,flags(m,games[gid],rows,reps))
        for depth in range(1,len(fields)+1):
            members[key[:depth]].add(gid)
    assert observed==set(preds) and set(members)==set(nodes)
    assert sum(y==2025 for y,*_ in tests)==int(ref["historical_test"])
    assert len(ids)==int(ref["training_games"])
    for y in YEARS:
        assert sum(v[0]==y for v in ids.values())==int(ref["games_"+str(y)])
    for key,s in nodes.items():
        group = members[key]
        assert s["fields"]=="+".join(fields[:len(key)]) and int(s["level"])==len(key)
        assert int(s["backoff_if_n_below"])==reg.LIMIT
        assert len(group)==int(s["oos_training_games"]),(m,key,len(group),s["oos_training_games"])
        assert len({ids[i][0] for i in group})==int(s["oos_training_seasons"])
    for y,gid,key,count in tests:
        assert key in nodes and count>=reg.LIMIT
        assert sum(ids[i][0]<y for i in members[key])==count,(m,gid,key,count)
    return ids,members,tests

def crossed(n,remaining):
    assert 0<=remaining<=n
    return remaining<reg.LIMIT<=n


def summarize(m,ids,members,tests):
    by_choice = Counter(k for y,gid,k,count in tests if y==2025)
    test_count = sum(by_choice.values())
    groups,summary,affected,yearly = [],[],[],[]
    for scenario in SCENARIOS:
        omitted = {i for i,(year,key,flags) in ids.items() if flags[scenario]}
        for year in YEARS:
            whole = {i for i,(y,_,_) in ids.items() if y==year}
            yearly.append(dict(market=m,scenario=scenario,year=year,before=len(whole),
                               excluded=len(whole&omitted),remaining=len(whole-omitted)))
        detail = []
        for key,original in sorted(members.items()):
            kept = original-omitted
            before = Counter(ids[i][0] for i in original)
            after = Counter(ids[i][0] for i in kept)
            row = dict(market=m,scenario=scenario,level=len(key),group=" | ".join(key),
                       before=len(original),excluded=len(original)-len(kept),remaining=len(kept),
                       seasons_before=len(before),seasons_after=len(after),
                       below_before=int(len(original)<reg.LIMIT),below_after=int(len(kept)<reg.LIMIT),
                       crossed=int(crossed(len(original),len(kept))),test_records=by_choice[key])
            for year in YEARS:
                row["n_"+str(year)] = before[year]
                row["remaining_"+str(year)] = after[year]
            detail.append(row)
        groups.extend(detail)
        for depth in (1,2,3):
            level = [r for r in detail if r["level"]==depth]
            assert sum(r["before"] for r in level)==len(ids)
            assert sum(r["excluded"] for r in level)==len(omitted)
        assert sum(r["test_records"] for r in detail)==test_count
        for year,gid,key,n in tests:
            if year!=2025:
                continue
            assert n==len(members[key])
            new = len(members[key]-omitted)
            affected.append(dict(market=m,scenario=scenario,game_id=gid,group=" | ".join(key),
                                 archived=n,remaining=new,below50=int(crossed(n,new))))
        assigned = [r for r in detail if r["test_records"]]
        summary.append(dict(market=m,scenario=scenario,training=len(ids),excluded=len(omitted),
                remaining=len(ids)-len(omitted),groups=len(detail),
                changed=sum(r["excluded"]>0 for r in detail),
                lost_season=sum(r["seasons_before"]>r["seasons_after"] for r in detail),
                empty=sum(r["remaining"]==0 for r in detail),
                below_before=sum(r["below_before"] for r in detail),
                below_after=sum(r["below_after"] for r in detail),
                crossed=sum(r["crossed"] for r in detail),
                smallest_originally_supported=min(r["remaining"] for r in detail if not r["below_before"]),
                test_records=test_count,changed_test=sum(r["test_records"] for r in assigned if r["excluded"]),
                below50_test=sum(r["test_records"] for r in assigned if r["crossed"]),
                min_test_support=min(r["remaining"] for r in assigned)))
    flags = [dict(market=m,game_id=i,year=y,group=" | ".join(key),
                  **{k:int(v) for k,v in f.items()}) for i,(y,key,f) in sorted(ids.items()) if f["union"]]
    return dict(summary=summary,groups=groups,years=yearly,records=affected,flags=flags)


def run(home):
    if not __debug__:
        raise RuntimeError("Assertions required")
    context = load(home)
    result = defaultdict(list)
    for m in PREFIX:
        checked = verify_track(m,context)
        report = summarize(m,*checked)
        for name,rows in report.items():
            result[name].extend(rows)
    assert len(result["records"])==4*108 and len(result["groups"])==4*94
    return dict(result)


if __name__=="__main__":
    for name,rows in run(Path.home()).items():
        data = csv_report(rows)
        print(name,len(rows),sha256(data.encode()).hexdigest())
        if "--save" in sys.argv:
            write_once("price_group_support_"+name,data)
