"""Read-only search for seven original NBA ESPN captures. No provider payload reads."""
import hashlib
import io
import json
import re
import sqlite3
from pathlib import Path
from zipfile import ZipFile
DAYS=("20261030","20261031","20261101","20261102","20261103","20261104","20261105")
DB_PIN="0e903234109cf8f44f04fcbdde4b5b7b720ba1483b3c1e18c2a29735e742dc0f"
PINS={"nov06":"09a2c9837121da564771beea093705cbe406bf790ebf6cea07708f44699813ef",
      "nov07":"058914eb28849cedc4a376c1872622fd0b57bcb2864635d66691f76889ea7f2c",
      "base":"41ba946be54fc4b6203df0f799b891ebd3a6164014bf070a713e187ce00193d6"}


def check(ok,message):
    if not ok: raise ValueError(message)


def sha(b):
    return hashlib.sha256(b).hexdigest()


def compact(s):
    return re.sub(r"[-_]","",(s or "").casefold())


def matches(s,day,exact=False):
    name=(s or "").replace("\\","/").split("/")[-1].casefold()
    if exact:
        return name=="nba_espn_"+day+".json"
    text=(s or "").casefold()
    return ("nba" in text and ("espn" in text or "scoreboard" in text)
            and re.search(r"(?<!\d)"+day+r"(?!\d)",compact(text)) is not None)


def count_by_day(records,fields,exact=False):
    return {d:sum(any(matches(r.get(f),d,exact) for f in fields) for r in records) for d in DAYS}


def audit(db,archives):
    check(sha(Path(db).read_bytes())==DB_PIN,"snapshot pin")
    c=sqlite3.connect(Path(db).resolve().as_uri()+"?mode=ro",uri=True)
    c.row_factory=sqlite3.Row
    try:
        c.execute("pragma query_only=on")
        check(c.execute("pragma query_only").fetchone()[0]==1,"query only")
        sources=[dict(r) for r in c.execute("""select sha256,original_name,
        parent_member_path,parent_sha256,bytes,chunk_count from md_source_files where
        lower(coalesce(original_name,'')||' '||coalesce(parent_member_path,'')) like '%nba%'
        or lower(coalesce(original_name,'')||' '||coalesce(parent_member_path,'')) like '%espn%'
        or lower(coalesce(original_name,'')||' '||coalesce(parent_member_path,'')) like '%scoreboard%'
        order by sha256""")]
        legacy=[dict(r) for r in c.execute("""select batch_id,source_name,
        file_sha256,source_library_id from source_files where lower(source_name) like '%nba%'
        or lower(source_name) like '%espn%' or lower(source_name) like '%scoreboard%'
        order by batch_id,source_name,file_sha256""")]
        inputs=[dict(r) for r in c.execute("""select i.stage_path,i.source_sha256
        from md_run_inputs i join md_model_runs r on r.run_id=i.run_id
        where r.sport='NBA' order by i.stage_path,i.source_sha256""")]
        result={}
        for label,records,fields in [
            ("modeldata_sources",sources,["original_name","parent_member_path"]),
            ("legacy_sources",legacy,["source_name"]),("NBA_run_inputs",inputs,["stage_path"])]:
            result[label]=dict(metadata_records_scanned=len(records),
                exact_by_day=count_by_day(records,fields,True),
                nearby_by_day=count_by_day(records,fields))
        selected=[r for r in sources if any(
            matches(r.get(f),d) or matches(r.get(f),d,True)
            for d in DAYS for f in ["original_name","parent_member_path"])]
        storage=[]
        for r in selected:
            n,b=c.execute("select count(*),coalesce(sum(length(data)),0) from md_source_file_chunks where sha256=?",
                          (r["sha256"],)).fetchone()
            storage.append(dict(sha256=r["sha256"],stored_chunks=n,stored_bytes=b))
    finally: c.close()
    archive_results={}
    for label,path in sorted(archives.items()):
        data=Path(path).read_bytes()
        check(sha(data)==PINS[label],"archive pin")
        with ZipFile(io.BytesIO(data)) as z:
            names=z.namelist()
            scopes=[dict(name=n) for n in names]
            manifests={}
            # Read only hash-key indexes, without unrelated manifest bodies.
            selected_manifests={"nov07":["SOURCE_MANIFEST.json"],
                                "base":["nba_previous_production_r4/MANIFEST_SHA256.json"],
                                "nov06":[]}[label]
            for n in selected_manifests:
                check(names.count(n)==1,"manifest")
                obj=json.loads(z.read(n))
                entries=obj["file_sha256"] if label=="nov07" else obj
                check(isinstance(entries,dict),"hash manifest mapping")
                keys=[dict(name=k) for k in entries]
                manifests[n]=dict(exact_by_day=count_by_day(keys,["name"],True),
                                  nearby_by_day=count_by_day(keys,["name"]))
            archive_results[label]=dict(sha256=PINS[label],bytes=len(data),
                exact_by_day=count_by_day(scopes,["name"],True),
                nearby_by_day=count_by_day(scopes,["name"]),
                selected_hash_manifests=manifests)
    return dict(database_sha256=DB_PIN,requested_days=list(DAYS),
                metadata=result,archive_inventory=archive_results,
                selected_source_retention=storage,provider_payload_bytes_read=0,
                receipt_coverage_established=False,new_games_admitted=0,
                new_forecasts_reproduced=0,new_certified_oos_games=0)


def validate(db,archives):
    result=audit(db,archives)
    check(result==audit(db,archives),"replay")
    positive=[matches("nba_espn_20261105.json","20261105",True),
              matches("folder\\NBA_ESPN_20261105.JSON","20261105",True),
              matches("nba/espn/scoreboard_2026-11-05.json","20261105")]
    negative=[matches(None,"20261105"),matches("nfl_espn_20261105.json","20261105"),
              matches("nba_espn_20261106.json","20261105"),
              matches("nba_espn_202611050.json","20261105"),
              matches("nba_history_20261105.csv","20261105"),
              matches("prefix_nba_espn_20261105.json","20261105",True)]
    check(all(positive) and not any(negative),"name fixtures")
    check(sha(Path(db).read_bytes())==DB_PIN and all(sha(Path(p).read_bytes())==PINS[k]
          for k,p in archives.items()),"unchanged inputs")
    result["tests"]=dict(deterministic=True,input_fingerprints_unchanged=True,
                        positive_fixtures=3,negative_fixtures=6)
    return result
