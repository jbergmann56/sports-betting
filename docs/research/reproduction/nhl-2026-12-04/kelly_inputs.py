"""Static NHL source audit. No archive imports, model execution, prices or outcomes."""
from hashlib import sha256
from io import BytesIO
from pathlib import Path
import re
import sqlite3
import sys
from zipfile import BadZipFile, ZipFile

from count_forward import HERE,local,table
from november_linkage import write_once

PLAN = "b843020b0ecfe73285cd636ab8e1975d3fd81336b3cd46ea65e845838febe236"
OUTER = "c3ed7bf45765d96fcec202672df3366e93814d9c41f4f65f915777c204a9f0be"
STAMP = "2026-12-30T06:28:17.358156+00:00"
CATALOG = "a105953be398ef5982772db7c66125a2cfdf60d44f294884c347d2a905d2ec4b"
MISSING = {
    "V15_EXECUTED":"8329a9efeb0eb5eeb705e416f3e688a56d9ac6236d01b877c48b355acede1fb2",
    "optimizer":"f8104117f94cd4f1305ad46783f0b1fffcc32336daa263a695c7a9cd5717fb10",
    "acceptance":"79733d811c9cbd9e8465e5a228be7b372093f8cd58d0f83767ed0d2bb158ffbf",
}
ROLLOUT = "NHL_EXTERNAL_BASELINES_2026-11-17/inputs/nhl_models/NHL_DAY0_PRODUCTION_ROLLOUT_OCT27_2026_10_26.zip"
V13 = "NHL_DAY0_CHAMPION_AUTHORITY_V13_PACKAGE.zip"
SPEC = "NHL_OU_DAY0_MODEL_SPEC_V5.json"
ROOT = "nhl_rebuild/"
PROOF = [
    (ROLLOUT,"c6fadc43611f616b348b8e03983606901cca043d66277f045c00da50ba978e91",""),
    (V13,"956ba6277040d78b9b88247c41db17dc80fed8cd80ce852efb7698c90d521f91",""),
    (SPEC,"20748ba922247eb9328e1fc78f78db6f90dc59dfde467a5ada6e0c8580a09bef","50-53"),
    (ROOT+"day0_recovered/original/NHL_DAY0_THREE_MARKET_2026_10_25/run_day0.py",
     "9e5c5db566f7609a12c35bcfedea211e43e9b4c5bc0811d9cc5d3ab3d7c6d18a","9,40"),
    (ROOT+"NHL_DAY0_PRODUCTION_AUTHORITY_2026_10_26.json",
     "e1190a673ef54a42b1145c83add783ff30bc56bf6f6179c7068b27e795808424","9,46-49"),
    (ROOT+"day0_production.py","ae1f9c5bf3b26deb5b421a235c14bbb28a259429edfa198db422f05265107579","37-38,201-204,212"),
    (ROOT+"v15_recovered/scripts/score_next_slate.py",
     "9068f17e2248aa5d658a8b2fef9beb33bf4645bdccf3aee5665d27908bd8d2ff","15-29,72-78"),
    (ROOT+"merge_day0_v15_oct27.py","d4f3c8fc0d4b536d06c027b84637b0a918626d007cd4843bdd4c1a005ebb3b89","41,45,71"),
]
NAME = re.compile(r"nhl_joint_portfolio|V15_EXECUTED|NHL_UPGRADE_ACCEPTANCE|posterior|kelly|2026[-_]?10[-_]?29",re.I)
CODE = re.compile(rb"nhl_joint_portfolio|joint_kelly|posterior|joint[_ -]?portfolio|return[_ -]?matrix|scenario[_ -]?returns|adjusted[_ -]?kelly|log1p|slsqp",re.I)
EXT = (".py",".ipynb",".r",".js",".ps1",".sh",".pyw",".jl")


def digest(data):
    return sha256(data).hexdigest()


def member(body,path,pin):
    with ZipFile(BytesIO(body)) as z:
        assert z.namelist().count(path)==1
        data = z.read(path)
        assert digest(data)==pin
        return data


def proof(body):
    assert digest(body)==OUTER
    evidence = []
    rollout = member(body,*PROOF[0][:2])
    authority = member(rollout,*PROOF[1][:2])
    for path,pin,lines in PROOF:
        source = body if path==ROLLOUT else authority if path==SPEC else rollout
        data = member(source,path,pin)
        evidence.append(dict(member=path,sha256=pin,lines=lines,bytes=len(data)))
    return evidence


def inspect_code(data):
    return [(i,sorted({v.decode().lower() for v in CODE.findall(line)}))
            for i,line in enumerate(data.splitlines(),1) if CODE.search(line)]


def scan(entries,code,seen,label,body,depth=0):
    key = digest(body)
    if key in seen:
        return
    seen.add(key)
    row = dict(archive=label,sha256=key,depth=depth,status="OK",members=0,code=0,skipped=0,names="")
    entries.append(row)
    try:
        with ZipFile(BytesIO(body)) as z:
            names = []
            for f in z.infolist():
                if f.is_dir():
                    continue
                row["members"] += 1
                path = f.filename.lower()
                if NAME.search(path):
                    names.append(f.filename)
                if path.endswith(EXT):
                    if f.file_size>5000000:
                        row["skipped"] += 1
                        continue
                    b = z.read(f)
                    code.setdefault(digest(b),(key,f.filename,b))
                    row["code"] += 1
                if path.endswith(".zip"):
                    if f.file_size>120000000 or depth>=5:
                        row["skipped"] += 1
                    else:
                        scan(entries,code,seen,f.filename,z.read(f),depth+1)
            row["names"] = "|".join(sorted(names))
    except BadZipFile:
        row["status"] = "UNREADABLE"


def registry(data,code):
    db = sqlite3.connect((data/"gambling.sqlite").resolve().as_uri()+"?mode=ro",uri=True)
    try:
        db.execute("BEGIN")
        rows = db.execute("""select sha256,original_name from md_source_files where
            sensitivity in ('MODEL_INTERNAL','PUBLIC_MARKET') and registered_utc<=? order by sha256""",(STAMP,)).fetchall()
        ids = [h for h,_ in rows]
        assert len(rows)==2100 and digest("\n".join(ids).encode())==CATALOG
        assert not set(ids).intersection(MISSING.values())
        for h,name in rows:
            if name.lower().endswith(EXT):
                chunks = db.execute("select data from md_source_file_chunks where sha256=? order by chunk_no",(h,))
                b = b"".join(x[0] for x in chunks)
                assert digest(b)==h
                code.setdefault(h,("catalog",Path(name).name,b))
    finally:
        db.close()


def run(gambling,downloads,data):
    local(HERE/"../../decisions/2026-12-30-nhl-kelly-inputs-protocol.md",PLAN)
    out = dict(evidence=proof((downloads/"NHL_FOUR_MODEL_BENCHMARK_PACKAGE_2026-11-17.zip").read_bytes()),
               archives=[],sources=[])
    seen,code = set(),{}
    files = [p for d in (gambling,downloads,data) for p in d.rglob("*.zip") if "nhl" in str(p).lower()]
    saved = HERE/"kelly_inputs_archives.csv"
    if saved.exists():
        import csv
        with saved.open(encoding="utf-8-sig") as f:
            pinned = {r["sha256"] for r in csv.DictReader(f)}
    else:
        pinned = None
    for p in sorted(files,key=lambda p:(p.name.lower(),str(p))):
        data_zip = p.read_bytes()
        if pinned is None or digest(data_zip) in pinned:
            scan(out["archives"],code,seen,p.name,data_zip)
    if pinned is not None:
        assert seen==pinned
    out["archives"].sort(key=lambda r:r["sha256"])
    n = len(code)
    registry(data,code)
    assert not (seen|set(code)).intersection(MISSING.values())
    for h,(owner,path,b) in code.items():
        assert b"nhl_joint_portfolio" not in b.lower(),path
        if owner!="catalog":
            assert not re.search(rb"scenario[_ -]?returns|return[_ -]?matrix|joint_kelly\s*\(",b,re.I),path
    for h,(owner,path,b) in sorted(code.items()):
        hits = inspect_code(b)
        if owner=="catalog":
            continue
        out["sources"].append(dict(sha256=h,owner=owner,path=path,bytes=len(b),
                                   hits="|".join(str(i)+"="+",".join(v) for i,v in hits)))
    print("root copies, unique archives, unique archive code, combined code",len(files),len(seen),n,len(code))
    return out


if __name__=="__main__":
    for k,v in run(*map(Path,sys.argv[1:4])).items():
        print(k,len(v))
        if "--save" in sys.argv:
            write_once("kelly_inputs_"+k,table(v))
