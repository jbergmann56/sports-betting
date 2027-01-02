"""Read-only bounded frozen coefficient metadata audit. No fitting or scoring."""
import hashlib
import io
import json
import re
from pathlib import Path
from zipfile import ZipFile
ARCHIVE="41ba946be54fc4b6203df0f799b891ebd3a6164014bf070a713e187ce00193d6"
COEF="df214c5ce427f4d39a86afd2fa301f3498e5eef77617a55e9b9e7b37f8d04771"
DATA="f55989eca558908e6eb7d9075921a17a2fdc9853e0298a14c4b3c36353270485"
CORES={"r3":"d416e0652cab1f25d3ff2b5cee2a4b52268f72b814d80d66a49eeb47343f376e",
       "r4":"774d6be233793179e86b8c818108ef0d2bdeb155d96eea0a2b0acde1d1c08864"}
FIELDS=("training_cutoff","training_end","trained_through","fit_started_utc","fit_completed_utc",
        "fit_timestamp","fit_record","final_fit","selection_record","selection_timestamp",
        "selected_utc","training_game_ids","holdout_game_ids","split_membership")
SKIP={"production_rules","kelly","market_benchmarks","features","oos","holdout",
      "calibration_oos","calibration_holdout","fold_metrics"}


def check(ok,msg):
    if not ok:raise ValueError(msg)


def sha(b):return hashlib.sha256(b).hexdigest()


def paths(obj,prefix=""):
    result=[]
    if isinstance(obj,dict):
        for key,value in obj.items():
            if key in SKIP:continue
            name=prefix+"."+key if prefix else key
            result.append(name)
            result.extend(paths(value,name))
    elif isinstance(obj,list):
        for i,value in enumerate(obj):result.extend(paths(value,prefix+f"[{i}]"))
    return result


def field_audit(metadata):
    pp=paths(metadata)
    found={f:[p for p in pp if p.split(".")[-1].casefold()==f] for f in FIELDS}
    related=[p for p in pp if re.search(r"train|fit|select|cutoff",p,re.I)]
    return dict(exact_field_paths=found,other_training_fit_selection_key_paths=related)


def member(z,name):
    check(z.namelist().count(name)==1,"member")
    return z.read(name)


def inspect_lane(z,root,model):
    pins={}
    def read(n):
        b=member(z,root+n);pins[n]=sha(b);return b
    c=json.loads(read("data/v27_coefficients.json"))
    check(pins["data/v27_coefficients.json"]==COEF,"coefficient pin")
    core=read("scoring_core.py");check(sha(core)==CORES[model],"core pin")
    a=c["authority"];check(a["data_sha256"]==DATA,"declared dataset")
    release=json.loads(read("ACTIVE_RELEASE.json"))
    release_hashes=json.loads(read("RELEASE_HASHES.json"))
    check(release_hashes["scoring_core.py"]==CORES[model] and
          release_hashes["data/v27_coefficients.json"]==COEF,"release hash linkage")
    feature_counts={k:len(v["features"]) for k,v in c["models"].items()}
    unique=len({f["Feature"] for v in c["models"].values() for f in v["features"]})
    # Top-level metadata only; no performance aggregates, production rules or sizing.
    meta={"authority":a,"models":{k:{key:value for key,value in m.items() if key not in SKIP}
                                 for k,m in c["models"].items()},
          "release":{k:release[k] for k in ["revision","effective_date","history_last_date"]}}
    read("README.md") if root+"README.md" in z.namelist() else None
    if root+"MANIFEST_SHA256.json" in z.namelist():
        json.loads(read("MANIFEST_SHA256.json"))
    candidates=[n for n in z.namelist() if n.startswith(root) and
                re.search(r"fit|train|select",Path(n).name,re.I) and
                not re.search(r"decision|portfolio|kelly|qualifier",n,re.I)]
    return dict(model=model,file_sha256=pins,revision=release["revision"],
                release_effective_date=release["effective_date"],
                history_last_date=release["history_last_date"],
                authority_effective_date=a["effective_date"],
                authority_model_version=a["model_version"],declared_dataset_name=a["data_authority"],
                declared_dataset_sha256=a["data_sha256"],
                declared_development_games=a["development_games"],
                declared_chronological_oos_games=a["chronological_oos_games"],
                declared_holdout_games=a["holdout_games"],
                model_feature_counts=feature_counts,unique_feature_names=unique,
                field_audit=field_audit(meta),fit_train_select_named_members=candidates,
                final_fit_chronology_established=False)


def audit(path):
    raw=Path(path).read_bytes();check(sha(raw)==ARCHIVE,"archive pin")
    with ZipFile(io.BytesIO(raw)) as z:
        root="nba_previous_production_r4/"
        r4=inspect_lane(z,root+"production/","r4")
        outer=json.loads(member(z,root+"MANIFEST_SHA256.json"))
        previous=member(z,root+"production/data/previous_historical_master.csv")
        check(sha(previous)==DATA==outer["production/data/previous_historical_master.csv"],"original dataset hash")
        nested=member(z,root+"R3_CHALLENGER_ARCHIVE.zip")
        with ZipFile(io.BytesIO(nested)) as r:
            r3=inspect_lane(r,"nba_authoritative_r3/","r3")
        # Outer README and restoration QA are hash-pinned only; operational sections
        # and decision-register contents are not used for fit evidence.
        supplementary={n:sha(member(z,root+n)) for n in ["README.md","RESTORATION_QA.json","MANIFEST_SHA256.json"]}
    return dict(evidence_class="frozen artifact identity and declared metadata; fit chronology unresolved",
                archive_sha256=ARCHIVE,coefficient_sha256=COEF,declared_training_dataset_sha256=DATA,
                packaged_previous_master_matches_declared_dataset=True,
                lanes=[r3,r4],supplementary_file_sha256=supplementary,
                declared_development_plus_holdout=7588+1321,shared_coefficients=True,
                explicit_original_fit_or_selection_record_recovered=False,
                new_fits=0,new_evaluation_games=0,new_certified_oos_games=0)


def validate(path):
    result=audit(path);check(result==audit(path),"repeat")
    fixture={"fit_completed_utc":"2026-01-01T00:00:00Z","nested":{"selection_record":"record"}}
    a=field_audit(fixture)
    check(a["exact_field_paths"]["fit_completed_utc"]==["fit_completed_utc"],"fit recognition")
    check(a["exact_field_paths"]["selection_record"]==["nested.selection_record"],"nested recognition")
    nonfit=field_audit({"effective_date":"2026-10-07","history_last_date":"2026-10-29","data_sha256":DATA})
    check(not any(nonfit["exact_field_paths"].values()),"dates not fits")
    excluded=field_audit({"production_rules":{"fit_completed_utc":"not in scope"}})
    check(not any(excluded["exact_field_paths"].values()),"excluded section")
    check(sha(Path(path).read_bytes())==ARCHIVE,"unchanged")
    result["tests"]=dict(deterministic=True,source_unchanged=True,
                        positive_field_fixtures=2,negative_field_fixtures=2)
    return result
