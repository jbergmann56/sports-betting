"""Search registered model/market objects for registry signatures, without scoring."""
from collections import Counter
from hashlib import sha256
from io import BytesIO
from pathlib import Path
import gzip
import sqlite3
import sys
from zipfile import ZipFile

from slate_composition import csv_report,write_once

TERMS = (b"segment_router",b"early puck line",b"late over consensus",b"early_pl",
         b"nhl_segment_champion_registry",b"prospective v0.1",b"frozen v0.1",b"segment_v0.1",b"segment_v0_1")
INVENTORY = "8d4caf851bb55c078ab42839cb850a87411ce655f2396ab462a49eafbc50ece5"
GENERATOR = "daff0ce38266d27d0567b1f452c1cda53743c6739acc18e4bf21470206e28657"


def scan(body,forms,hits):
    if body.startswith(b"\x1f\x8b"):
        forms["gzip"]+=1
        scan(gzip.decompress(body),forms,hits)
    elif body.startswith(b"PK\x03\x04"):
        forms["zip"]+=1
        with ZipFile(BytesIO(body)) as z:
            for f in z.infolist():
                scan(z.read(f),forms,hits)
    else:
        forms["payloads"]+=1
        lower = body.lower()
        for t in TERMS:
            if t in lower:
                hits[t].append(sha256(body).hexdigest())


def screen(db):
    rows = db.execute("select sha256, bytes from md_source_files where sensitivity in "
                      "('MODEL_INTERNAL','PUBLIC_MARKET') order by sha256").fetchall()
    # A changed database requires a new report, never a silent rewrite.
    assert sha256("\n".join(x[0] for x in rows).encode()).hexdigest()==INVENTORY
    counts,hits = Counter(),{t:[] for t in TERMS}
    for digest,size in rows:
        data = b"".join(x[0] for x in db.execute(
            "select data from md_source_file_chunks where sha256=? order by chunk_no",(digest,)))
        assert len(data)==size and sha256(data).hexdigest()==digest
        scan(data,counts,hits)
    assert [h for items in hits.values() for h in items]==[GENERATOR]
    return [dict(signature=t.decode(),matching_payloads=len(h),member_sha256=" ".join(h),
                 inventory=INVENTORY,objects=len(rows),**counts) for t,h in hits.items()]


if __name__=="__main__":
    if not __debug__:
        raise RuntimeError("Assertions required")
    db = sqlite3.connect(Path(sys.argv[1]).resolve().as_uri()+"?mode=ro",uri=True)
    try:
        db.execute("BEGIN")
        write_once("market_coverage_registry",csv_report(screen(db)))
    finally:
        db.close()
