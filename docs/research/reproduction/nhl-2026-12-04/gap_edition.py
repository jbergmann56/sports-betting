"""Original gaps, alias-corrected archive and later training editions. Read-only."""
import ast
from collections import Counter, defaultdict
from datetime import datetime
import json
from pathlib import Path
import re
import sys
from zipfile import ZipFile, Path as ZipPath

import day0_price_lineage as day
import pre2023_official_result_audit as official
import pre2023_quote_lineage as timed
from count_forward import HERE, records, table
from direct_day0 import saved
from november_linkage import pin, write_once
from price_totals_replay import V3, V3_HASH
from workbook_formula_trace import MASTER, REPAIR, checked
from week_inputs import PHASE

SBR = "878c961c544c1b291c1f0dae1649e876b42452a4bacfc6ed1d16f40d6edb8a1d"
TEAMS = "455aa613d1f9d643b9874f107c63b4784eabff4240c51d6c17f3303cbabacda8"
V13 = "ae2b264667e91ea1fc16e2b35ca9f840ff8624750cd6d84bc5f65ee10ae5df12"
RAW = dict(ml_away="away_close_ml",ml_home="home_close_ml",pl_away="away_close_spread",
           pl_price_away="away_close_spread_odds",pl_price_home="home_close_spread_odds",
           total_line="close_over_under",under_price="close_over_under_odds")
MARKETS = {f:k for k,fields in day.FIELDS.items() for f in fields}
ALIASES = {"SeattleKraken":"SEA","NY Islanders":"NYI","Tampa Bay":"TBL"}


def index(rows):
    return official.index(rows,"game_id")


def archive(z):
    script = checked(z,"scripts/rebuild_nhl.py")
    teams = json.loads(pin(z.read("data/audit_initial.json"),TEAMS))["teams"]
    nick = {name.split(" ",1)[-1]:k for k,name in teams.items()}
    updates, = [n.value.args[0] for n in ast.parse(script).body if isinstance(n,ast.Expr)
                and isinstance(n.value,ast.Call) and ast.unparse(n.value.func)=="NICK.update"]
    nick.update(ast.literal_eval(updates))
    assert not nick.keys() & ALIASES.keys()
    raw = json.loads(pin(z.read("data/raw/sbr_historical_odds.json"),SBR))
    assert len(raw)==2809
    assert all({k for k in r if "over" in k or "under" in k}==
               {"open_over_under","open_over_under_odds","close_over_under","close_over_under_odds"}
               for r in raw)
    result = defaultdict(list)
    for j,r in enumerate(raw):
        d = datetime.strptime(str(r["date"]),"%Y%m%d")
        if r["season"]==2020 and d.year==2020 and d.month<=3:
            d = d.replace(year=2021)  # Recorded rebuild convention.
        names = (r["away_team"],r["home_team"])
        key = (d.date().isoformat(),*((nick | ALIASES).get(t) for t in names))
        result[key].append((j,r,any(t in ALIASES for t in names)))
    return result


def crosswalk(r,archive):
    key = (r["date"],r["away_abbr"],r["home_abbr"])
    if key not in archive:
        assert r["game_id"]=="2020030415"
        j,bad,_ = archive[(r["date"],"MTL",None)][0]
        assert j==1408 and bad["home_team"]==0
        return "",{},"no_team_identity"
    (j,raw,alias), = archive[key]
    if (raw["away_final"],raw["home_final"])!=(r["away_goals"],r["home_goals"]):
        assert r["game_id"] in ("2020020003","2020020371")
        return j,raw,"score_conflict"
    return j,raw,"alias" if alias else "original_name"


def status(field,g,raw,link,value):
    if link in ("no_team_identity","score_conflict"):
        assert not value
        return link
    if field=="over_price":
        assert not value and "close_over_under_odds" in raw
        return "no_separate_over"
    if field.startswith("pl_") and abs(raw["home_close_spread_odds"])<100:
        assert not value
        return "invalid_pair"
    assert value and float(value)==raw[RAW[field]] and link=="alias"
    if field=="under_price" and g["total_line"]:
        if float(g["total_line"])!=raw["close_over_under"]:
            return "different_line"
        if g["over_price"]:
            return "mixed_sources"
        return "same_line_separate_source"
    return "archive_only"


def receipts(root,dl):
    manifest = json.loads(pin((HERE/"pre2023_official_schedule_manifest.json").read_bytes().replace(
        b"\r\n",b"\n"),"04f977e312b96b2eacb3a87c7de1f3e6b376638502388c2841e65378b11c4a59"))
    with ZipFile(HERE/"pre2023_official_club_schedules.zip") as z:
        assert len(manifest)==len(z.namelist())==63
        for r in manifest:
            pin(z.read(r["file"]),r["sha256"])
        matches = list(official.audit(dl/"NHL_PRE2023_MARKET_GAP_AUDIT.csv",
                       dl/"NHL_ANALYSIS_AND_AUDIT_BUNDLE.zip",ZipPath(z)))
        assert len(matches)==1009 and all(r[6]=="match" for r in matches)
    sides = saved("wayback_pre2023_multisport_side_observations.csv",
        "e9f3cb2f4f914d1dd9e6f454c42b6085878aa9a0797dab42d4935e7914d24542")
    timed.audit(root/"NHL_WAYBACK_COUPON_RECOVERY")
    selected = [s for s in sides if s["game_id"] in {r[0] for r in matches}]
    assert len(selected)==6 and {s["game_id"] for s in selected}=={"2021020191"}
    totals = {r["side"]:r for r in selected if r["market"]=="Total"}
    assert (totals["O"]["american"],totals["U"]["american"])==("EVEN","-120")
    assert all(r["handicap"]=="5.5" and r["market_id"]=="173693065" for r in totals.values())
    return set(r[0] for r in matches)


def run(root,dl):
    if not __debug__:
        raise RuntimeError("Assertions required")
    ids = receipts(root,dl)
    gaps = index(records(pin((dl/"NHL_PRE2023_MARKET_GAP_AUDIT.csv").read_bytes(),official.GAP_SHA)))
    assert gaps.keys()==ids
    with ZipFile(dl/"NHL_ANALYSIS_AND_AUDIT_BUNDLE.zip") as z:
        master = index(records(checked(z,MASTER)))
        lookup = archive(z)
        payload = json.loads(checked(z,"data/workbook_payload.json"))
        cells = {int(r["source_row"]):r for r in payload["raw"]}
        assert cells[707]["c21_OU Odds"]=="EVEN/-1"
        assert cells[491]["c20_Over Under"]==5.5 and cells[491]["c21_OU Odds"] is None
        unresolved, = [r for r in payload["source"] if r["identity_status"]=="unresolved"]
        assert int(unresolved["source_row"])==1265 and unresolved["source_home"]=="New York Rangers"
        assert not unresolved["game_id"] and master["2021020777"]["home_abbr"]=="NYI"
    path = root/"NHL_RESEARCH_20261205_RECOVERED/NHL_ML_DIRECT_RECONSTRUCTION_PACKAGE_V3.zip"
    pin(path.read_bytes(),REPAIR)
    with ZipFile(path) as z:
        v3 = index(records(pin(z.read(V3),V3_HASH)))
    v13 = index(records(pin((dl/"NHL_DB_DAY0_MARKET_COMPLETE_AUTH_V13.csv").read_bytes(),V13)))
    path = day.REPO/"tests/golden/fixtures/NHL_DAY0_20261112/inputs/OBSERVED_PRICE_ALL_CONTROLS.csv"
    controls = day.controls(pin(path.read_bytes(),day.CONTROL))
    count = index(saved("count_v6_fit_membership.csv",
        "08954589653d7414a358795cf9f2d0552289aae981506017a08cd447aaac640b"))
    initial = {r["game_id"] for r in saved("week_source_phase.csv",PHASE) if r["season_end"]=="2021"}
    pub = index(saved("publisher_orientation_games.csv",
        "2103c35e912679b83e99a80df6c4cd691d55a6272f75bcda29b5fd11d8ebab77"))
    fields = saved("pre2023_original_field_disposition.csv",
        "dc38e3994705f0bcf0df6fde6531d9c69e8933c720768be9daae9a595c0b6974")
    old = {(r["game_id"],r["original_missing_field"]):r for r in fields}
    assert len(old)==len(fields)==1086
    assert len(master)==len(v3)==len(v13)==6551 and len(controls)==10235 and len(count)==5599
    hybrid = {i for i in ids if v13[i]["day0_market_class"]=="hybrid"}
    assert len(hybrid)==1002
    assert hybrid & count.keys()=={i for i,r in count.items() if r["day0_market_class"]=="hybrid"}
    for i in hybrid:
        d = v13[i]
        assert d["day0_price_class"]=="one_side_observed_other_inferred"
        assert not d["over_price"] and d["day0_over_price"]
        assert float(d["under_price"])==float(d["day0_under_price"])
        assert float(d["total_line"])==float(d["day0_total_line"])
        assert (i,"OU") not in controls
    rows = []
    for i in sorted(ids):
        g,v,d,p = master[i],v3[i],v13[i],pub[i]
        assert all(g[k]==v[k]==d[k]==gaps[i][k] for k in ("date","away_abbr","home_abbr","season_end"))
        assert (p["date"],p["away"],p["home"])==(g["date"],g["away_abbr"],g["home_abbr"])
        assert (i in count)==(g["season_end"]=="2022")
        if i in count:
            assert count[i]["v15_count_fit_replay"]=="1" and count[i]["day0_market_class"]==d["day0_market_class"]
        j,raw,link = crosswalk(g,lookup)
        if g["total_source"].startswith("SportsbookReview"):
            assert link=="original_name" and not g["over_price"]
            assert float(p["close_h_line"])==float(g["total_line"])==raw["close_over_under"]
            assert float(p["close_h_price"])==float(g["under_price"])==raw["close_over_under_odds"]
        missing = gaps[i]["missing_fields"].split(";")
        assert len(missing)==int(gaps[i]["missing_count"])
        assert set(missing)=={k for k in MARKETS if not g[k]}
        for k in missing:
            prior = old[i,k]
            assert prior["original_after_audit"]=="MISSING"
            assert prior["publisher_workbook"]==p["file"] and prior["visitor_excel_row"]==p["visitor_row"]
            if k in ("over_price","under_price"):
                assert p["over" if k=="over_price" else "under"]==""
                assert prior["publisher_raw_value"]==p["close_v_price" if k=="over_price" else "close_h_price"]
            m = MARKETS[k]
            state = status(k,g,raw,link,v[k])
            annotation = v[k+"_audit_status"]
            assert bool(v[k])==(annotation=="directly_recovered")
            assert v[k]==d[k] and v[k+"_audit_provenance"]==d[k+"_audit_provenance"]
            label = ""
            if v[k]:
                label, = re.findall(r"SBR-(\d+)",v[k+"_audit_provenance"])
                assert int(label)-j==10869 and k in v["market_repaired_fields"].split(";")
            if v[k] and m=="PL":
                assert raw["away_close_spread"]==-raw["home_close_spread"]
                assert abs(raw["away_close_spread"])==1.5
            if v[k] and m in ("ML","PL"):
                assert all(100<=abs(float(v[f]))<=10000 for f in day.FIELDS[m][:2])
            if (i,m) in controls:
                assert v[k]
                pair = controls[i,m]
                for side,price in zip(day.sides(m),day.FIELDS[m][:2]):
                    assert float(pair[side]["odds"])==float(d[price])
            rows.append(dict(game_id=i,date=g["date"],away=g["away_abbr"],home=g["home_abbr"],
                market=m,field=k,original="MISSING",original_source=prior["original_source"],
                prior_339=int(i in initial and k=="over_price"),raw_index=j,
                raw_away=raw.get("away_team",""),raw_home=raw.get("home_team",""),link=link,
                raw_total=raw.get("close_over_under",""),original_total=g["total_line"],
                raw_field=RAW.get(k,"") if raw else "",v3_source_id="SBR-"+label if label else "",
                v3_status=annotation,v3_and_v13_raw_value=v[k],review=state,
                day0_control_market=int((i,m) in controls),v15_count_game=int(i in count),
                v13_total_class=d["day0_market_class"],separate_timed_game=int(i=="2021020191")))
    assert len(rows)==1086 and {(r["game_id"],r["field"]) for r in rows}==old.keys()
    assert sum(bool(r["v3_and_v13_raw_value"]) for r in rows)==57
    print(Counter(r["review"] for r in rows))
    write_once("gap_edition_fields",table(rows))


if __name__=="__main__":
    run(*map(Path,sys.argv[1:]))
