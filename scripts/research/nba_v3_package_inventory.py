"""Read-only inventory of the original V3 authority package. No extraction or fitting."""
from pathlib import Path, PurePosixPath
import ast
import csv
import hashlib
import io
import json
from zipfile import ZipFile
from xml.etree import ElementTree

ARCHIVE="0ebb3e6d635111d54e412254d4a180766beffe64f89d874c51cac64eb22bd81f"
EXPECTED={
 "NBA_MODEL_AUTHORITY_V3_FULL_MARKET.xlsx",
 "NBA_MODEL_AUTHORITY_V3_FULL_MARKET_CONFIG.json",
 "NBA_MODEL_AUTHORITY_V3_FULL_MARKET_MANIFEST.txt",
 "nba_v3_full_market_scoring.py",
 "NBA_V3_FULL_MARKET_CALIBRATION_LEDGER.csv",
 "NBA_V3_NOV22_2026_FULL_MARKET_BETSHEET_1136CT.xlsx",
}
PINS={
 "nba_v3_full_market_scoring.py":"5816e61209845c11229833eefba5491a2c5336164eb1b21b8f7832507bf517ff",
 "NBA_MODEL_AUTHORITY_V3_FULL_MARKET_CONFIG.json":"02d89a32ae590558549e876af0d2366fd0eea7fdb8c01386217fa62568356887",
}
def verify(data):
    if hashlib.sha256(data).hexdigest()!=ARCHIVE:
        raise ValueError("original archive digest mismatch")
    archive_size=len(data)
    with ZipFile(io.BytesIO(data)) as archive:
        if set(archive.namelist())!=EXPECTED or len(archive.infolist())!=6:
            raise ValueError("archive population differs")
        if any(PurePosixPath(x).is_absolute() or ".." in PurePosixPath(x).parts for x in archive.namelist()):
            raise ValueError("unexpected member path")
        if archive.testzip() is not None:
            raise ValueError("member CRC mismatch")
        members={x:archive.read(x) for x in archive.namelist()}
    for name,digest in PINS.items():
        if hashlib.sha256(members[name]).hexdigest()!=digest:
            raise ValueError("frozen artifact mismatch")
    def git_blob(data):
        return hashlib.sha1(f"blob {len(data)}\0".encode()+data).hexdigest()
    ledger=members["NBA_V3_FULL_MARKET_CALIBRATION_LEDGER.csv"]
    if git_blob(ledger)!="5e87931e1c9f07c9399c30dbb153fc3cdd235489":
        raise ValueError("ledger differs from inspected repository")
    records=list(csv.DictReader(io.StringIO(ledger.decode("utf-8-sig"))))
    columns=list(records[0])
    if len(records)!=8439 or len({(r["Game_Key"],r["Market"]) for r in records})!=8439:
        raise ValueError("ledger identity mismatch")
    tree=ast.parse(members["nba_v3_full_market_scoring.py"].decode())
    definitions=[n.name for n in tree.body if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef))]
    fit_calls=[n.attr for n in ast.walk(tree) if isinstance(n,ast.Attribute) and n.attr in ("fit","fit_transform","partial_fit")]
    imports=[alias.name for n in tree.body if isinstance(n,ast.Import) for alias in n.names]
    cfg=json.loads(members["NBA_MODEL_AUTHORITY_V3_FULL_MARKET_CONFIG.json"])
    nested={m:cfg["broad_scoring"][m]["nested_development_metrics"] for m in ("spread","total")}
    books={}
    for name,data in members.items():
        if name.endswith(".xlsx"):
            with ZipFile(io.BytesIO(data)) as workbook:
                sheet_names=[s.attrib["name"] for s in ElementTree.fromstring(workbook.read("xl/workbook.xml")).findall(".//{*}sheet")]
            books[name]=sheet_names
    result=dict(archive_sha256=ARCHIVE,archive_bytes=archive_size,
        members={k:dict(bytes=len(v),sha256=hashlib.sha256(v).hexdigest()) for k,v in members.items()},
        ledger=dict(rows=len(records),columns=columns,unique_game_markets=8439),
        scoring_functions=definitions,fit_calls=fit_calls,imports=imports,workbooks=books,
        nested_summaries=nested,nested_schema_fields=[c for c in columns if any(k in c.lower() for k in ("fold","train","nested"))],nested_prediction_members=0,new_evaluations=0)
    return result

def controls(data):
    for mutated in (data+b"x",bytes([data[0]^1])+data[1:]):
        try:
            verify(mutated)
        except ValueError:
            continue
        raise AssertionError("altered archive accepted")
    return 2

def run(path):
    data=Path(path).read_bytes()
    result=verify(data)
    result["rejection_controls"]=controls(data)
    return result
