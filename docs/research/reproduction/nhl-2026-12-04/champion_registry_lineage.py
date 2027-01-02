"""Identify the archived six-track champion registry by its hierarchy and training provenance.

Metadata only. Never execute a scorer, infer absent v0.1 rules, or evaluate outcomes by cell.
"""
from collections import Counter,defaultdict
from hashlib import sha256
import json
from pathlib import Path
import sys
from zipfile import ZipFile

from count_forward import HERE,records,table
from edition_24h import read
from workbook_formula_trace import BASE,PRED,SEGMENTS,PINS

AUTHORITY = "4e0861ff5003608f8373d7b1ae8f3c26dbea2ef587dfb3f0814733dca4735255"
FOLDER = "outputs/nhl_segments_2025/"
PACKAGE = FOLDER+"NHL_SEGMENT_PACKAGE_MANIFEST.json"
MODEL = FOLDER+"NHL_SEGMENT_MODEL_MANIFEST.json"
REGISTRY = FOLDER+"NHL_SEGMENT_CHAMPION_REGISTRY.csv"
SELECTION = FOLDER+"NHL_SEGMENT_SCHEMA_SELECTION_2023.csv"
SCRIPT = "nhl_validation/segment_nhl.py"
MEMBERS = {
    PACKAGE:"9ca0652f170fefed1bceda62a83140e11df2109994571bb78b2d95037aa706df",
    REGISTRY:"828b7fb6b7cbf8af5f93e0e1fdb222cbe569ba3275dcbcb698ab6767f9d47ae3",
    SELECTION:"1dd1d93e062027fd04345c806612aada5f29add35427b7b3956fb66a9fb20894",
    MODEL:"b9b6a16b8efdfe9fa2d38fe9eef8308b38966adb3cf8786e4f67eef8308065b0",
    FOLDER+"NHL_PROSPECTIVE_CHALLENGER_REGISTRY.csv":"51a7152c44982ed2119e8e457994821b9c2b9c3c5950382f68cefe316c65d9c1",
    PRED:PINS[PRED],BASE:PINS[BASE],SCRIPT:PINS[SCRIPT],
}
LIMIT = 50
WEIGHT = 100


def archives(segment,authority):
    data = {}
    for path,digest in ((segment,SEGMENTS),(authority,AUTHORITY)):
        assert sha256(path.read_bytes()).hexdigest()==digest
        with ZipFile(path) as z:
            for name,expected in MEMBERS.items():
                assert z.namelist().count(name)==1
                body = z.read(name)
                assert sha256(body).hexdigest()==expected
                assert data.setdefault(name,body)==body
    manifest = json.loads(data[PACKAGE])["files"]
    for name,body in data.items():
        if name!=PACKAGE:
            entry, = [m for m in manifest if m["path"]==name]
            assert entry["sha256"]==MEMBERS[name] and entry["bytes"]==len(body)
    model = json.loads(data[MODEL])
    assert model["script_sha256"]==MEMBERS[SCRIPT]
    config = model["configuration"]
    assert (config["selection_season"],config["forward_validation_season"],config["test_season"])==(2023,2024,2025)
    assert (config["minimum_leaf_games"],config["shrinkage_games"])==(LIMIT,WEIGHT)
    assert model["market_2024_independent_validation_games"]==0
    assert len(records(data[FOLDER+"NHL_PROSPECTIVE_CHALLENGER_REGISTRY.csv"]))==12
    return model,{k:records(data[k]) for k in (SELECTION,BASE,PRED,REGISTRY)}


def chronology(base,track):
    # Reconcile counts only. Source eligibility flags do not authenticate a historical price.
    ids = defaultdict(set)
    seen = set()
    for r in base:
        year = int(r["season_end"])
        if year>=2025:
            continue
        if track=="ML_price" and r["ml_eligible"]!="1":
            continue
        if track=="PL_price" and r["pl_eligible"]!="1":
            continue
        if track=="OU_price":
            if not (r["over_roi_eligible"]==r["under_roi_eligible"]=="1"):
                continue
            if float(r["total_line"])==int(r["total_goals"]):
                continue
        assert int(r["base_fit_through_season"])==year-1 and r["game_id"] not in seen
        seen.add(r["game_id"])
        w = int(r["analysis_week"] or r["season_week"])
        phase = "Playoffs" if r["game_type"]=="P" or w>90 else ("Weeks 1-7" if w<=7 else "Week 8+ regular")
        ids[phase,year].add(r["game_id"])
    return {k:len(v) for k,v in ids.items()}


def hierarchy(entries,fields,counts):
    nodes,children = {},defaultdict(list)
    for r in entries:
        key = tuple(r["segment"].split(" | "))
        depth = int(r["level"])
        assert depth==len(key) and 1<=depth<=len(fields) and key not in nodes
        assert r["fields"]=="+".join(fields[:depth])
        assert int(r["backoff_if_n_below"])==LIMIT and r["production_status"]=="Research champion; no Tier A/B promotion"
        nodes[key] = int(r["oos_training_games"]),int(r["oos_training_seasons"]),float(r["probability_residual_shift"])
        children[key[:-1]].append(key)
    assert set(children[()])=={(phase,) for phase,year in counts}
    for key in children[()]:
        cohort = [v for (phase,year),v in counts.items() if phase==key[0]]
        assert nodes[key][:2]==(sum(cohort),len(cohort))
    top = [nodes[k] for k in children[()]]
    # From the original shrinkage identity. This checks internal consistency, not model accuracy.
    root = sum((n+WEIGHT)*a for n,_,a in top)/(sum(n for n,_,_ in top)+WEIGHT*(len(top)+1))
    deviations = []
    for key,(n,years,shift) in nodes.items():
        assert n>=years>=1 and (len(key)==1 or key[:-1] in nodes)
        if len(key)==len(fields):
            continue
        parent = root if len(key)==1 else nodes[key[:-1]][2]
        sub = [nodes[c] for c in children[key]]
        assert sum(v[0] for v in sub)==n and max(v[1] for v in sub)<=years<=sum(v[1] for v in sub)
        total = sum((m+WEIGHT)*a-WEIGHT*shift for m,_,a in sub)
        expected = (n+WEIGHT)*shift-WEIGHT*parent
        error = abs(total-expected)/n
        assert error<1e-8,(key,error)
        deviations.append(error)
    return nodes,max(deviations)


def verify_path(row,fields,nodes):
    assert row["champion_fields"]=="+".join(fields) and row["champion_schema_selected_in"]=="2023"
    assert row["prediction_fit_through_season"]=="2024" and row["season_end"]=="2025"
    full = tuple(row[f] for f in fields)
    # Verify recorded metadata. Do not produce a probability, rule or new tier.
    keys = [full[:j] for j in range(1,len(fields)+1) if full[:j] in nodes and nodes[full[:j]][0]>=LIMIT]
    chosen = keys[-1]
    assert row["champion_backoff_level"]=="+".join(fields[:len(chosen)])
    assert int(row["champion_evidence_n"])==nodes[chosen][0]
    assert row["champion_cell"]==" | ".join(f+"="+v for f,v in zip(fields,chosen))
    if full==chosen:
        return "full"
    return "small" if full in nodes else "absent"


def audit(segment,authority):
    model,data = archives(segment,authority)
    quotes = read("edition_market_pairs")
    assert all(r["registry_v01"]=="MISSING" and r["forecast_issuance"]=="UNVERIFIED" and
               r["replay"]=="BLOCKED" for r in quotes)
    summary,support,paths,exceptions = [],[],[],[]
    assert len(data[REGISTRY])==156 and len(data[SELECTION])==18
    for track,choice in sorted(model["selected_schemas"].items()):
        options = [r for r in data[SELECTION] if r["track"]==track]
        assert {int(r["schema"]) for r in options}=={0,1,2}
        assert all(r["selection_season"]=="2023" and r["training_oos_seasons"]=="2021-2022" for r in options)
        assert int(min(options,key=lambda r:float(r["log_loss"]))["schema"])==choice
        fields = model["schemas"][track][choice]
        cells = [r for r in data[REGISTRY] if r["track"]==track]
        assert all(int(r["schema"])==choice for r in cells)
        counts = chronology(data[BASE],track)
        nodes,error = hierarchy(cells,fields,counts)
        test = [r for r in data[PRED] if r["track"]==track and r["season_end"]=="2025"]
        verified = {r["game_id"]:verify_path(r,fields,nodes) for r in test}
        assert len(verified)==len(test)==model["holdout_rows_by_track"][track]
        paths_count = Counter(verified.values())
        year_counts = Counter()
        for (phase,year),n in counts.items():
            year_counts[year]+=n
        assert all(int(r["games"])==year_counts[2023] for r in options)
        if track.endswith("_price"):
            assert year_counts[2024]==0
        summary.append(dict(track=track,schema=choice,fields="+".join(fields),cells=len(nodes),
            below50=sum(n<LIMIT for n,_,_ in nodes.values()),max_balance_error=error,
            **{"games_"+str(y):year_counts[y] for y in range(2021,2025)},training_games=sum(counts.values()),
            historical_test=len(test),full=paths_count["full"],small=paths_count["small"],absent=paths_count["absent"]))
        for depth in range(1,len(fields)+1):
            layer = [(n,s) for key,(n,s,a) in nodes.items() if len(key)==depth]
            support.append(dict(track=track,level=depth,fields="+".join(fields[:depth]),cells=len(layer),
                minimum=min(n for n,s in layer),maximum=max(n for n,s in layer),
                below50=sum(n<LIMIT for n,s in layer),one_season=sum(s==1 for n,s in layer),
                training_games=sum(n for n,s in layer)))
        flag = "price_candidate" if track.endswith("_price") else "structural_candidate"
        subset = [r for r in quotes if r["market"]==track[:2] and r["season"]=="2024-25" and r[flag]=="1"]
        by_game = {r["game_id"]:r for r in test}
        for q in subset:
            gid = q["game_id"]
            record = by_game[gid]
            assert (q["date"],q["away"],q["home"])==(record["date"],record["away_abbr"],record["home_abbr"])
            if verified[gid]=="full":
                continue
            key = tuple(record[f] for f in fields)
            exceptions.append(dict(track=track,game_id=gid,date=q["date"],away=q["away"],home=q["home"],
                capture_utc=q["capture_utc"],edition=q["edition"],response_sha256=q["response_sha256"],
                reason=verified[gid],full_count=nodes[key][0] if key in nodes else None,
                used_fields=record["champion_backoff_level"],used_count=record["champion_evidence_n"],
                issuance=q["forecast_issuance"],replay=q["replay"]))
        for scope,part in (("selected",[r for r in subset if r["edition"]=="selected"]),("all_editions",subset)):
            unique = {r["game_id"] for r in part}
            count = Counter(verified[gid] for gid in unique)
            paths.append(dict(track=track,scope=scope,observations=len(part),games=len(unique),
                full=count["full"],small=count["small"],absent=count["absent"],verified_issuance=0,replay="BLOCKED"))
    assert sum(r["cells"] for r in summary)==156 and sum(r["historical_test"] for r in summary)==4302
    return dict(summary=table(summary),levels=table(support),matches=table(paths),exceptions=table(exceptions))


if __name__=="__main__":
    if not __debug__:
        raise RuntimeError("Assertions required")
    for suffix,body in audit(*map(Path,sys.argv[1:])).items():
        path = HERE/f"champion_registry_lineage_{suffix}.csv"
        if path.exists():
            assert path.read_text(encoding="utf8")==body,path
        else:
            with path.open("x",encoding="utf8",newline="") as f:
                f.write(body)
        print(path.name,sha256(body.encode()).hexdigest())
