"""Reproduce the private first-sheet projection from provider CSV exports. Never emit unrelated columns."""
import csv
from hashlib import sha256
import json
from pathlib import Path
import sys
from schema_market_support import SHEET, DRIVE
from slate_composition import HERE, local, records

PIN = "9e69bc2a2e58fbb3b20f1cdb148ef0fcb7ade9c3bb166f1bb697c1063b24d0e9"


def project(rows):
    out = []
    for n,row in enumerate(rows,1):
        if n==1:
            assert row[:3]==["Year","WEEK","Date"]
        if n>=1981:
            out.append([row[i] if i<len(row) else "" for i in (2,10,11,14,15,16,17,18,19,20)])
    return out


def pack(entries):
    unique,versions,lookup = [],[],{}
    for rev,stamp,rows in entries:
        indices = []
        for row in rows:
            assert len(row)==10
            key = tuple(row)
            if key not in lookup:
                lookup[key] = len(unique)
                unique.append(row)
            indices.append(lookup[key])
        versions.append(dict(revision=rev,modified=stamp,fileId=SHEET,columns="C K L O P Q R S T U",
                             first_row=1981,indices=indices))
    return json.dumps(dict(unique=unique,versions=versions),separators=(",",":")).encode()


def verify(folder=None):
    if not __debug__:
        raise RuntimeError("Require assertions")
    meta = records(local(HERE/"schema_market_revisions.csv",PIN))[5:]
    assert len(meta)==17
    if folder is None:
        path = Path.home()/"Documents/ChatGPT/Gambling/outputs/NHL_WORKBOOK_FIELDS_20261229T2130Z/fields.json"
        original = json.loads(path.read_bytes())
    entries = []
    for i,m in enumerate(meta):
        rev = m["revision"]
        if folder is None:
            spec = original["versions"][i]
            assert spec["revision"]==rev and spec["modified"]==m["modified"]
            rows = [original["unique"][j] for j in spec["indices"]]
        else:
            with (folder/(rev+".csv")).open(encoding="utf-8-sig",newline="") as f:
                rows = project(csv.reader(f))
        assert len(rows)==int(m["rows"])
        assert sha256(json.dumps(rows,separators=(",",":")).encode()).hexdigest()==m["projection_sha256"]
        entries.append((rev,m["modified"],rows))
    digest = sha256(pack(entries)).hexdigest()
    assert digest==DRIVE
    print("Matched 17 projected versions",digest)


if __name__=="__main__":
    verify(Path(sys.argv[1]) if len(sys.argv)>1 else None)
