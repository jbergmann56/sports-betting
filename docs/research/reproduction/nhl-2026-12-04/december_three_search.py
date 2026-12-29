"""Exact member digest search for four missing NHL source archives and their supporting files."""
from collections import Counter
from contextlib import closing
from hashlib import sha256
from io import BytesIO
from zipfile import ZipFile
import gzip
import sqlite3
import sys

from december_three import fixtures,s
from market_coverage_registry import INVENTORY


def targets():
    old,exp,inp,end = fixtures()
    rows = []
    for ref in old["source_records"]+[inp]:
        key = ref["archive"]
        members = {key:exp["pins"][key]}
        if ref is inp:
            for name in ("daily_receipt.json","all_scored.csv","pregame_features.csv","v15_all.csv"):
                members[name] = end["pins"][name]
        else:
            members.update(ref["member_sha256"])
        for name,digest in members.items():
            rows.append(dict(date=ref["date"],target=name,sha256=digest))
    assert len(rows)==len({r["sha256"] for r in rows})==17
    return rows


def walk(body,counts):
    counts["objects_checked"] += 1
    yield sha256(body).hexdigest()
    if body.startswith(b"PK\x03\x04"):
        counts["zip"] += 1
        with ZipFile(BytesIO(body)) as z:
            for entry in z.infolist():
                yield from walk(z.read(entry),counts)
    elif body.startswith(b"\x1f\x8b"):
        counts["gzip"] += 1
        yield from walk(gzip.decompress(body),counts)


def audit(db):
    rows = targets()
    catalog = db.execute("select sha256,bytes from md_source_files where sensitivity in "
                         "('MODEL_INTERNAL','PUBLIC_MARKET') order by sha256").fetchall()
    assert sha256("\n".join(h for h,n in catalog).encode()).hexdigest()==INVENTORY
    index = {r[0] for r in db.execute("select file_sha256 from source_files union select sha256 from md_source_files")}
    counts,seen = Counter(),Counter()
    for h,n in catalog:
        parts = list(db.execute("select chunk_no,data from md_source_file_chunks where sha256=? order by chunk_no",(h,)))
        assert [i for i,b in parts]==list(range(len(parts)))
        body = b"".join(b for i,b in parts)
        assert sha256(body).hexdigest()==h and len(body)==n
        seen.update(walk(body,counts))
    return [dict(r,registered=int(r["sha256"] in index),package_hits=seen[r["sha256"]],
                 inventory=INVENTORY,**counts) for r in rows]


if __name__=="__main__":
    if not __debug__:
        raise RuntimeError("Assertions required")
    with closing(sqlite3.connect(s.DB.as_uri()+"?mode=ro",uri=True)) as db:
        db.execute("BEGIN")
        rows = audit(db)
    print(rows[0], [r for r in rows if r["registered"] or r["package_hits"]])
    if "--save" in sys.argv:
        s.write_once("december_three_search",s.csv_report(rows))
