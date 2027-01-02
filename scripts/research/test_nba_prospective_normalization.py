"""Synthetic tests of exact raw-schema mapping; no observed games or source certification."""
from copy import deepcopy
import csv,hashlib,io,math
import nba_prospective_admission as a
import nba_prospective_evaluation as e
import nba_prospective_normalization as n
from test_nba_prospective_admission import fixture as base_fixture

def encode(rows,headers):
    s=io.StringIO(newline="")
    w=csv.DictWriter(s,fieldnames=headers);w.writeheader();w.writerows(rows)
    return s.getvalue().encode()

def fixture():
    candidate=base_fixture()
    blobs={}
    for label,p in (("R3",dict(margin=2,total=205,p_home=.6)),("R4",dict(margin=0,total=204,p_home=.5))):
        common=dict(Date=candidate["slate_date"],Game=candidate["away"]+" @ "+candidate["home"],
            Away=candidate["away"],Home=candidate["home"],Release=a.RELEASES[label],
            **{column:str(p[name]) for name,column in n.COLUMNS.items()})
        f={k:"0" if k.startswith("f_") else "" for k in n.FEATURE_HEADERS}
        f.update(common,f_home_b2b="0",f_away_b2b="1",f_season_stage="20")
        blobs["features_"+label]=encode([f],n.FEATURE_HEADERS)
        rows=[]
        for market in ("Moneyline","Spread","Total"):
            r={k:"" for k in n.FORECAST_HEADERS};r.update(common,Market=market,Frozen_UTC=candidate["freeze_"+label],
                Home_B2B="0",Away_B2B="1",Model_P="0.99",Selected_NoVig_ML_P="0.01")
            rows.append(r)
        blobs["forecasts_"+label]=encode(rows,n.FORECAST_HEADERS)
    return repin(candidate,blobs),blobs

def repin(candidate,blobs):
    c=deepcopy(candidate)
    for name,blob in blobs.items():c["evidence"][name]=hashlib.sha256(blob).hexdigest()
    return c

def edit(blobs,name,field,value,index=0):
    b=deepcopy(blobs);rows=list(csv.DictReader(io.StringIO(b[name].decode())))
    rows[index][field]=value
    b[name]=encode(rows,n.FEATURE_HEADERS if name.startswith("features") else n.FORECAST_HEADERS)
    return b

def run_tests():
    passed=0;c,b=fixture()
    def rejects(cc,bb,counts=None):
        try:n.normalize(cc,bb,counts)
        except (ValueError,KeyError,TypeError):return True
        return False
    r=n.normalize(c,b)
    assert r["predictions"]=={"R3":{"margin":2.,"total":205.,"p_home":.6},"R4":{"margin":0.,"total":204.,"p_home":.5}}
    assert r["segments"]==dict(home_b2b=False,away_b2b=True,games_home=None,games_away=None)
    assert r["normalization"]["stage_average_not_used"] and e.segments(r)==("UNAVAILABLE","UNEQUAL_B2B");passed+=1
    assert a.assemble([r])["summary"]["admitted"]==1;passed+=1
    saved=deepcopy((c,b));n.normalize(c,b)
    assert (c,b)==saved;passed+=1
    assert n.normalize(c,dict(reversed(list(b.items()))))==r;passed+=1
    bb=edit(b,"forecasts_R3","Model_P","0.00001")
    bb=edit(bb,"forecasts_R3","Selected_NoVig_ML_P","0.99999")
    assert n.normalize(repin(c,bb),bb)["predictions"]==r["predictions"];passed+=1
    counts=dict(identity=(c["slate_date"],c["away"],c["home"]),history_sha256=c["evidence"]["history"],games_home=20,games_away=20,audit_sha256="f"*64)
    established=n.normalize(c,b,counts)
    mixed=n.normalize(c,b,{**counts,"games_home":19,"games_away":21})
    assert e.segments(established)[0]=="BOTH_AT_LEAST_20" and e.segments(mixed)[0]=="MIXED"
    assert a.canonical(established)!=a.canonical(mixed);passed+=1
    for field,value in (("history_sha256","e"*64),("audit_sha256","MISSING"),("identity",("2026-12-29","Wrong","Club")),
                        ("games_home",True),("games_home",-1),("games_home",19.5),("games_home",10)):
        count=deepcopy(counts);count[field]=value
        assert rejects(c,b,count),(field,value);passed+=1
    for field,value in (("releases",{}),("fingerprints",{}),("live",True),("physical",False),
                        ("physical_id",""),("outcome","WIN"),("predictions",{}),("locked_at","2026-12-29T17:00:00Z"),
                        ("slate_date","2026-12-28"),("slate_date","2026-12-30")):
        cc=deepcopy(c);cc[field]=value
        assert rejects(cc,b),(field,value);passed+=1
    broken=deepcopy(b);broken["features_R3"]+=b" "
    assert rejects(c,broken);passed+=1
    broken=deepcopy(b);del broken["forecasts_R4"]
    assert rejects(c,broken);passed+=1
    for name,field,value,index in (
        ("features_R3","Release","WRONG",0),("forecasts_R4","Release",a.RELEASES["R3"],0),
        ("forecasts_R3","Market","Alternate",0),("forecasts_R3","Market","Total",0),
        ("forecasts_R3","Result","W",0),("features_R3","Home","Other Home",0),
        ("features_R3","Game","Wrong Label",0),("features_R4","f_home_b2b","2",0),
        ("features_R4","f_away_b2b","0",0),("forecasts_R4","Home_B2B","1",0),
        ("features_R3","f_home_pf5","NaN",0),("features_R4","f_elo_diff_home","inf",0),
        ("forecasts_R3","Structural_Home_Win_P","0.7",0),
        ("forecasts_R4","Model_Home_Margin","5",2),
        ("forecasts_R3","Frozen_UTC","2026-12-29T11:00:00Z",0),
        ("forecasts_R4","Frozen_UTC","2026-12-29T17:00:00Z",0),
        ("forecasts_R3","Frozen_UTC","2026-12-29T13:00:00",0)):
        bb=edit(b,name,field,value,index);assert rejects(repin(c,bb),bb),(name,field,value);passed+=1
    for name,mode in (("features_R3","duplicate"),("forecasts_R4","missing")):
        bb=deepcopy(b);rows=list(csv.DictReader(io.StringIO(bb[name].decode())))
        if mode=="duplicate":rows.append(deepcopy(rows[0]))
        else:rows.pop()
        bb[name]=encode(rows,n.FEATURE_HEADERS if name.startswith("features") else n.FORECAST_HEADERS)
        assert rejects(repin(c,bb),bb);passed+=1
    for mode in ("duplicate_header","missing_header","unknown_header","row_width"):
        bb=deepcopy(b);lines=list(csv.reader(io.StringIO(bb["features_R3"].decode())))
        if mode=="duplicate_header":lines[0][0]=lines[0][1]
        if mode=="missing_header":
            for row in lines:row.pop()
        if mode=="unknown_header":lines[0][0]="Account"
        if mode=="row_width":lines[1].pop()
        stream=io.StringIO();csv.writer(stream).writerows(lines);bb["features_R3"]=stream.getvalue().encode()
        assert rejects(repin(c,bb),bb);passed+=1
    for probability in ("-0.1","1.1","NaN"):
        bb=edit(b,"features_R3","Structural_Home_Win_P",probability)
        for i in range(3):bb=edit(bb,"forecasts_R3","Structural_Home_Win_P",probability,i)
        assert rejects(repin(c,bb),bb);passed+=1
    for probability in ("0","1"):
        bb=edit(b,"features_R3","Structural_Home_Win_P",probability)
        for i in range(3):bb=edit(bb,"forecasts_R3","Structural_Home_Win_P",probability,i)
        assert n.normalize(repin(c,bb),bb)["predictions"]["R3"]["p_home"]==float(probability);passed+=1
    # Numeric equality uses the already established absolute1e-8 tolerance.
    bb=edit(b,"forecasts_R3","Model_Home_Margin","2.000000001")
    assert n.normalize(repin(c,bb),bb)["predictions"]["R3"]["margin"]==2.;passed+=1
    reversed_blobs=deepcopy(bb)
    for name in ("forecasts_R3","forecasts_R4"):
        rows=list(csv.DictReader(io.StringIO(reversed_blobs[name].decode())))
        reversed_blobs[name]=encode(list(reversed(rows)),n.FORECAST_HEADERS)
    assert n.normalize(repin(c,reversed_blobs),reversed_blobs)["predictions"]==n.normalize(repin(c,bb),bb)["predictions"];passed+=1
    assert a.assemble([r])["private_decisions"][0]["source_record_sha256"]!=a.assemble([established])["private_decisions"][0]["source_record_sha256"];passed+=1
    try:n.normalize(r,b)
    except ValueError:passed+=1
    else:raise AssertionError("post-normalization overwrite")
    return dict(check_groups_passed=passed,base_synthetic_games=1,real_games=0,target_outcomes_read=0,
        source_file_schemas=4,feature_columns=len(n.FEATURE_HEADERS),forecast_columns=len(n.FORECAST_HEADERS),
        unavailable_stage_without_counts=e.segments(r)[0],same_average_with_counts=[e.segments(established)[0],e.segments(mixed)[0]],
        normalization_before_selection_hash="PASS",upstream_authentication="EXTERNAL_REQUIRED")
