"""Read-only lineage of the October workbook ML population. No model fitting or scoring."""
from bisect import bisect_right
from collections import defaultdict
from datetime import datetime,date,timedelta
from decimal import Decimal as D
from hashlib import sha256
from io import BytesIO
from pathlib import Path
from xml.etree import ElementTree as ET
from zipfile import ZipFile
import json
import re
import sys

import workbook_forecast_evidence as wf
import champion_registry_lineage as reg
import v3_ml_cell_replay as v3
import day0_price_lineage as day
from slate_composition import HERE,local,records,csv_report,write_once,monday

PLAN = "1b22bd6fff155e9098d674b7f4d331da70aa6e5aac242a9f1cf5c40881a6bd80"
PREVIOUS = {"games":"6a47d4fd5e6cd322112822c6c1a0c38237e71f2f6eed2a98d4a6b609a7727ea5",
            "summary":"741bba60aa23954b67cd2c250a55105030ea6e4a1da9ccba8af89551869164a9"}
DIRECT = "508bde322897706e25da16e6ccc4f13c4c863caa06382a3cee9e6be10ac65bd2"
V13 = "ae2b264667e91ea1fc16e2b35ca9f840ff8624750cd6d84bc5f65ee10ae5df12"
NORMAL = "544ae12fca6485420b9a05064eb3a1ea0ffd9a7c48e99f611845fe4a99aecbd6"
OBS = "a09cb6ab0922afb225cb2112595bba50672807638cf215f1699482fed8243278"
DAY = "c6fadc43611f616b348b8e03983606901cca043d66277f045c00da50ba978e91"
MODEL = "e051d1665616c51e038a73cdc8a38f7c37c976bb4b73f3c8ab5d5aea71f90bfa"
EXPANDED = "c55c5b56a9f8578d6af68d08de491c25b2009e9202d9f5307f6a56a88a28da3f"
SERIES = {"AJ":("2022 EOY",36),"AK":("2022-11-13",37),"AL":("2022-11-20",38)}
PIN = wf.sm.eb.pin
ORIGINAL = "original_away_probability"


def lookup(keys,table,q,cached):
    assert keys and all(x<y for x,y in zip(keys,keys[1:]))
    assert q.is_finite() and keys[0]<=q<=keys[-1]
    # Match on the raw XML key. Display precision is used only for the diagnostic.
    idx = bisect_right(keys,q)-1
    assert idx>=0 and keys[idx]<=q and (idx==len(keys)-1 or keys[idx+1]>q)
    nominal, = [i for i,k in enumerate(keys) if wf.nearest(k)==wf.nearest(q)]
    assert D(table["H"+str(idx+2)])==cached and 0<cached<1
    return idx+2,nominal+2


def check_round(home,away,spread):
    exact = D(home)+D(".2")-D(away)
    assert abs(exact-D(spread))<=D(".050000000001")
    return int(abs(abs(exact-D(spread))-D(".05"))<D("1e-12"))


def gf_column(dl):
    with ZipFile(dl/"NHL_ANALYSIS_AND_AUDIT_BUNDLE.zip") as z:
        body = PIN(z.read(wf.sm.wb.WORKBOOK),wf.sm.eb.WB)
    with ZipFile(BytesIO(body)) as z:
        sheet = ET.fromstring(z.read("xl/worksheets/sheet2.xml"))
        strings = ["".join(n.itertext()) for n in ET.fromstring(z.read("xl/sharedStrings.xml"))]
    cells = {r.get("r"):r for r in sheet.findall(".//{*}c") if re.fullmatch("C[0-9]+",r.get("r"))}
    assert strings[int(cells["C1"].findtext("{*}v"))]=="G/F"
    assert all(c.find("{*}f") is None for c in cells.values())
    return {n:cells["C"+str(n)].findtext("{*}v") for n in range(4,37)}


def row_trace(i,r,raw,norm,ctx):
    (vals,forms),(teams,team_forms),(table,lookup_forms),names,keys,gf = ctx
    def val(k):
        return vals.get(k+str(i),"")
    assert str(int(raw["game_id"]))==norm["game_id"]==r["game_id"]
    assert raw["date"]==norm["date"]==r["date"] and raw["source_date"]==norm["source_date"]
    assert raw["identity_status"]==norm["identity_status"] in ("exact","date_shift_unique_match")
    assert (raw["source_date"]!=r["date"])==(raw["identity_status"]!="exact")
    assert not raw["reversed_orientation"] and raw["source_feature_timing"]=="unverified_original"
    assert not val("AL") and not val("AM")
    assert (date(1899,12,30)+timedelta(days=int(val("C")))).isoformat()==raw["source_date"]
    for col,key in wf.FIELDS.items():
        wf.same(val(col),raw[key])
        wf.same(val(col),norm[key])
    series, = [s for s in SERIES if ":$"+s+"$36" in forms["X"+str(i)][0]]
    stamp,pos = SERIES[series]
    if series!="AJ":
        assert (date(1899,12,30)+timedelta(days=int(teams[series+"2"]))).isoformat()==stamp
    for side,k,field in (("away","K","X"),("home","L","Y")):
        assert val(k)==raw["source_"+side] and raw[side]==r[side] and k+str(i) not in forms
        wf.formula(forms,field,i,f"VLOOKUP({k}{{0}},NHL_Model!$A$4:${series}$36,{pos},FALSE)")
        ref = series+str(names[val(k)])
        assert ref not in team_forms
        wf.same(teams[ref],val(field))
    wf.formula(forms,"Z",i,"ROUND(Y{0}+0.2-X{0},1)")
    boundary = check_round(val("Y"),val("X"),val("Z"))
    assert "AB"+str(i) not in forms and D(val("AB"))==D(val("Z"))
    computed_total = "AA"+str(i) in forms
    if computed_total:
        wf.formula(forms,"AA",i,"VLOOKUP(K{0},NHL_Model!A$4:C$36,3,FALSE)+VLOOKUP(L{0},NHL_Model!A$4:C$36,3,FALSE)")
        wf.same(D(gf[names[val("K")]])+D(gf[names[val("L")]]),val("AA"))
    wf.formula(forms,"AC",i,"VLOOKUP(AB{0},"+wf.BOOK+"G:H,2,TRUE)")
    wf.formula(forms,"AD",i,"AC{0}-V{0}")
    wf.same(D(val("AC"))-D(val("V")),val("AD"))
    q,p = D(val("AB")),D(val("AC"))
    actual,nominal = lookup(keys,table,q,p)
    for n in (actual,nominal):
        wf.formula(lookup_forms,"H",n,"-0.0979*G{0} + 0.5014")
        wf.same(D("-.0979")*D(table["G"+str(n)])+D(".5014"),table["H"+str(n)])
    diff = (p-D(table["H"+str(nominal)]))*100
    return dict(row=i,source_date=raw["source_date"],identity=raw["identity_status"],
                rating_column=series,rating_label=stamp,later_label=int(series!="AJ" and stamp>r["date"]),
                same_day_label=int(stamp==r["date"]),non_numeric_slope=int(bool(val("M"))),
                total_formula=int(computed_total),round_boundary=boundary,
                stored_input=val("AB"),shown_tenth=str(wf.nearest(q)),selected_row=actual,
                selected_key=table["G"+str(actual)],display_row=nominal,display_key=table["G"+str(nominal)],
                adjacent=int(actual!=nominal),difference_pp=float(diff),archive_probability=val("AC"))


def workbook(home,cohort,normalized):
    dl = home/"Downloads"
    w = wf.sm.eb.source(dl)
    src = {x["source_row"]:x for x in w["source"]}
    layout = wf.layout(home)
    vals = layout[0][0]
    ctx = (*layout,wf.team_index(layout[1]),wf.grid(layout[2]),gf_column(dl))
    details,grouped = [],[]
    for r in cohort:
        numbers = [int(k) for k in r["rows"].split()]
        assert numbers.count(int(r["ML_row"]))==1
        assert r["week"]==monday(date.fromisoformat(r["date"]))
        head = dict(game_id=r["game_id"],date=r["date"],week=r["week"],away=r["away"],home=r["home"])
        group = [row_trace(i,r,src[i],normalized[str(i)],ctx) for i in numbers]
        details.extend(dict(**head,**x) for x in group)
        pick, = [x for x in group if x["row"]==int(r["ML_row"])]
        # Conflicting price rows are retained and never substituted for the selected pair.
        conflict = [k for k in ("X","Y","Z","AA","AB","AC","AD","R","S")
                    if len({D(vals[k+str(i)]) for i in numbers})>1]
        assert not set(conflict)&{"X","Y","Z","AA","AB","AC"}
        assert len({x["rating_column"] for x in group})==1
        grouped.append(dict(**head,**pick,source_rows=r["rows"],date_shifts=sum(x["identity"]!="exact" for x in group),
                            differing_cells=" ".join(conflict),price_conflict=int(bool(set(conflict)&{"R","S"})),
                            forecast_issuance="UNVERIFIED",replay="BLOCKED"))
    assert len(details)==len({x["row"] for x in details})==601
    return details,grouped

def indexed(rows,key="game_id"):
    out = {r[key]:r for r in rows}
    assert len(out)==len(rows)
    return out


def snapshots(home,wanted):
    dl = home/"Downloads"
    rec = home/"Documents/ChatGPT/Gambling/outputs/NHL_RESEARCH_20261205_RECOVERED"
    folder = rec.parent/"NHL_RESEARCH_20261204/NHL_UNIFIED_MODEL_AUTHORITY_V9_PACKAGE/nested_NHL_ML_MODEL_CURRENT_AUTHORITATIVE_V3"
    audit = []
    def table(name,data,digest,key="game_id"):
        rows = records(PIN(data,digest))
        assert (ORIGINAL in rows[0])==(name=="normalized_source")
        audit.append(dict(source=name,sha256=digest,rows=len(rows),columns=len(rows[0]),
                          workbook_probability_field=int(ORIGINAL in rows[0])))
        return indexed(rows,key)
    with ZipFile(dl/"NHL_ANALYSIS_AND_AUDIT_BUNDLE.zip") as z:
        original = table("normalized_source",z.read(wf.sm.wb.SOURCE),NORMAL,"source_row")
        script = PIN(z.read("scripts/rebuild_nhl.py"),wf.SCRIPT).decode()
        assert script.count(ORIGINAL)==1 and ORIGINAL+"=number(v[28])" in script
        cleaned = PIN(z.read(day.MASTER),"9eeb84d9a7a201380aa6118c14bfa03b59330172ee6ddbc351041274c2cb341f")
    segment = dl/"NHL_SEGMENT_CHAMPION_CHALLENGER_PACKAGE.zip"
    assert sha256(segment.read_bytes()).hexdigest()==reg.SEGMENTS
    with ZipFile(segment) as z:
        assert z.read(day.MASTER)==cleaned
        clean = table("clean_master",cleaned,sha256(cleaned).hexdigest())
        base = table("six_track_base",z.read(reg.BASE),reg.MEMBERS[reg.BASE])
        model = PIN(z.read("nhl_validation/model_nhl.py"),MODEL).decode()
        track = PIN(z.read(reg.SCRIPT),reg.MEMBERS[reg.SCRIPT]).decode()
        assert "d[s+'_prior_season_srs']" in model and "d[s+'_pregame_srs']" in model
        assert "x=features(d,prior_stats(raw))" in track and "h['anchor']=hh/(hh+aa)" in track
    direct = rec/"NHL_ML_DIRECT_RECONSTRUCTION_PACKAGE_V3.zip"
    assert sha256(direct.read_bytes()).hexdigest()==DIRECT
    with ZipFile(direct) as z:
        master = table("v3_direct",z.read(v3.V3),v3.V3_HASH)
        integrate = PIN(z.read("reconstruction_scripts/integrate_sbr_direct_moneylines.py"),
                     "1d1e79a121a0607c5643cf8a17d785bf79ce12e5a370df815feb1139996559c9").decode()
        raw = PIN(z.read("NHL_ML_DIRECT_BOOK_OBSERVATION_LEDGER.csv"),OBS)
    ids = {master[gid]["ml_direct_observation_id"] for gid in wanted}
    obs = indexed([r for r in records(raw) if r["model_observation_id"] in ids],"model_observation_id")
    assert len(ids)==len(wanted)==len(obs)
    manifest = json.loads(PIN((folder/v3.MANIFEST).read_bytes(),v3.PINS[v3.MANIFEST]))
    assert manifest["master_sha256"]==v3.V3_HASH
    pop = table("v3_population",(folder/v3.POP).read_bytes(),v3.PINS[v3.POP])
    annual = records(local(HERE/"v3_full_replay.csv","36b8b942d399f4870f811527481fcb561ed48ab6eef062eef9d8951e810ba880"))
    reproduced = [r for r in annual if r["season_end"]=="2023"]
    assert len({r["model"] for r in reproduced})==8 and all(r["games"]=="1399" and r["failures"]=="0" for r in reproduced)
    v13 = table("v13_day0",(dl/"NHL_DB_DAY0_MARKET_COMPLETE_AUTH_V13.csv").read_bytes(),V13)
    with ZipFile(dl/"NHL_FOUR_MODEL_BENCHMARK_PACKAGE_2026-11-17.zip") as z:
        blob = PIN(z.read("NHL_EXTERNAL_BASELINES_2026-11-17/inputs/nhl_models/"
                          "NHL_DAY0_PRODUCTION_ROLLOUT_OCT27_2026_10_26.zip"),DAY)
    with ZipFile(BytesIO(blob)) as z:
        prefix = "nhl_rebuild/day0_recovered/expanded/"
        expanded = PIN(z.read(prefix+"run_day0_expanded.py"),EXPANDED).decode()
        assert "NHL_DB_DAY0_MARKET_COMPLETE_AUTH_V13.csv" in expanded
        assert "ml={'away':pa/(pa+pb),'home':pb/(pa+pb)}" in expanded
        assert "p=ml[side]" in expanded and "odds=odds,p_market=p" in expanded
        control = PIN(z.read(prefix+"OBSERVED_PRICE_ALL_CONTROLS.csv"),day.CONTROL)
    for name,body in (("build_source",script),("model",model),("segment",track),
                      ("v3_integration",integrate),("day0_expanded",expanded)):
        if name!="build_source":
            assert ORIGINAL not in body
        audit.append(dict(source=name,sha256=sha256(body.encode()).hexdigest(),rows="",columns="",
                          workbook_probability_field=body.count(ORIGINAL)))
    assert ORIGINAL not in control.splitlines()[0].decode()
    assert control==(day.REPO/"tests/golden/fixtures/NHL_DAY0_20261112/inputs/OBSERVED_PRICE_ALL_CONTROLS.csv").read_bytes()
    audit.append(dict(source="day0_controls",sha256=day.CONTROL,rows=len(control.splitlines())-1,
                      columns=len(control.splitlines()[0].split(b",")),workbook_probability_field=0))
    return original,audit,(clean,base,master,pop,v13,obs,day.controls(control))


def no_vig(away,home):
    def implied(x):
        assert x.is_finite() and abs(x)>=100
        return (100 if x>0 else -x)/(100+abs(x))
    a,h = implied(away),implied(home)
    return h/(h+a)


def selected_pair(r,o):
    assert r["game_id"]==o["game_id"] and r["ml_direct_observation_id"]==o["model_observation_id"]
    assert o["book"]==r["ml_direct_selected_book"] and o["sbr_game_id"]==r["ml_source_row"]
    assert o["identity_match_status"]=="exact_date_away_home" and o["observation_eligible"]=="1"
    assert o["outcome_used_for_selection"]=="0" and o["source_snapshot"]=="historical_latest_on_final_page"
    assert re.fullmatch("[a-f0-9]{64}",o["source_page_sha256"]) and o["source_url"]
    assert (o["game_date_eastern"],o["away_abbr"],o["home_abbr"])==(r["date"],r["away_abbr"],r["home_abbr"])
    assert datetime.fromisoformat(o["start_time_utc"])==datetime.fromisoformat(r["start_time_utc"])
    field = {"historical_latest_pregame_consistent":"latest","opening_fallback":"open"}[r["ml_snapshot"]]
    assert o["latest_pregame_consistent"]==str(int(field=="latest"))
    return tuple(D(o["ml_"+s+"_"+field]) for s in ("away","home"))


def lineage(g,tables,original):
    clean,base,master,pop,v13,obs,control = tables
    gid = g["game_id"]
    a,b,m,p,d = [x[gid] for x in (clean,base,master,pop,v13)]
    assert all((x["date"],x["away_abbr"],x["home_abbr"],x["season_end"])==(
        g["date"],g["away"],g["home"],"2023") for x in (a,b,m,p,d))
    assert a["ml_source"]==b["ml_source"]==m["ml_previous_source"]=="Workbook"
    assert a["ml_source_row"]==b["ml_source_row"]==str(g["row"])
    assert b["base_fit_through_season"]=="2022" and a["feature_cutoff_exclusive"]==g["date"]
    week = int(a["analysis_week"])
    prior = week<=7
    old = tuple(D(original[str(g["row"])]["source_ml_"+s]) for s in ("away","home"))
    for j,s in enumerate(("away","home")):
        assert old[j]==D(a["ml_"+s])==D(b["ml_"+s])==D(m["ml_previous_"+s])
        for record in (a,b,m,d):
            assert int(record["analysis_week"])==week
            assert record[s+"_srs_source_season"]==("2022" if prior else "2023")
            wf.same(record[s+"_model_srs"],record[s+("_prior_season_srs" if prior else "_pregame_srs")])
    assert abs(no_vig(*old)-D(b["market_home_no_vig"]))<D("1e-9")
    o = obs[m["ml_direct_observation_id"]]
    pair = selected_pair(m,o)
    assert p["outcome_used_for_market_selection"]=="0"
    for r in (m,p,d):
        assert (D(r["ml_away"]),D(r["ml_home"]))==pair
        assert r["ml_direct_observation_id"]==o["model_observation_id"]
        assert r["ml_direct_selected_book"]==o["book"] and r["ml_snapshot"]==m["ml_snapshot"]
    ref = no_vig(*pair)
    for prob in (p["anchor"],m["market_home_no_vig"],d["market_home_no_vig"]):
        wf.same(prob,ref)
    for j,s in enumerate(("away","home")):
        c = control[gid,"ML"][s]
        assert (c["away"],c["home"],c["date"])==(g["away"],g["home"],g["date"])
        assert D(c["odds"])==pair[j] and c["book_source"]==m["ml_source"]
        wf.same(c["p_market"],ref if j else 1-ref)
    return dict(game_id=gid,week=g["week"],analysis_week=week,adjacent=g["adjacent"],
                workbook_price_conflict=g["price_conflict"],same_price_pair=int(pair==old),
                source=o["book"],snapshot=m["ml_snapshot"],observation=o["model_observation_id"],
                page_sha256=o["source_page_sha256"],day0_controls=2,verified_issuance=0)


def run(home):
    if not __debug__:
        raise RuntimeError("Assertions required")
    local(HERE/"../../decisions/2026-12-29-nhl-workbook-lookup-protocol.md",PLAN)
    prior = wf.run(home)
    for key,digest in PREVIOUS.items():
        assert csv_report(prior[key]).encode()==local(HERE/("workbook_forecast_"+key+".csv"),digest)
    cohort = [r for r in records(local(HERE/"schema_market_games.csv",wf.pre.INPUTS["games"])) if r["ML_state"]=="USED"]
    assert len(cohort)==len(indexed(cohort))==301 and all(r["game_id"].startswith("2022") for r in cohort)
    normalized,audit,tables = snapshots(home,set(indexed(cohort)))
    rows,games = workbook(home,cohort,normalized)
    by_id = indexed(games)
    for r in prior["games"]:
        g = by_id[r["game_id"]]
        assert (g["selected_row"],g["display_row"],g["archive_probability"])==(
            r["lookup_row"],r["nominal_row"],r["archived_away_probability"])
    links = [lineage(r,tables,normalized) for r in games]
    groups = []
    for field in ("week","shown_tenth","rating_column"):
        values = defaultdict(list)
        for r in games:
            values[r[field]].append(r)
        for key,group in sorted(values.items()):
            groups.append(dict(field=field,value=key,games=len(group),first=min(r["date"] for r in group),
                         last=max(r["date"] for r in group),adjacent=sum(r["adjacent"] for r in group),
                         price_conflicts=sum(r["price_conflict"] for r in group),later=sum(r["later_label"] for r in group),
                         same_day=sum(r["same_day_label"] for r in group)))
    return dict(rows=rows,games=games,groups=groups,lineage=links,sources=audit)


if __name__=="__main__":
    for name,rows in run(Path.home()).items():
        out = csv_report(rows)
        print(name,len(rows),sha256(out.encode()).hexdigest())
        if "--save" in sys.argv:
            write_once("workbook_lookup_"+name,out)
