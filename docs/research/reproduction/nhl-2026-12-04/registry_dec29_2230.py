"""Recover the exact previous registry inventory and scan the intervening objects separately."""
from collections import Counter
from hashlib import sha256
from pathlib import Path
import sqlite3
import sys

import market_coverage_registry as old

CUTOFF = "2026-12-29T22:30:35.420761+00:00"
PIN = "91e3f64a8b0f748fb1244d361018ca5845504216caabe6417df9276759820ef8"


def inventory(rows):
    return sha256("\n".join(sorted(x[0] for x in rows)).encode()).hexdigest()


def check(db):
    rows = db.execute("""select sha256,bytes,registered_by,registered_utc from md_source_files
        where sensitivity in ('MODEL_INTERNAL','PUBLIC_MARKET') and registered_utc<=?
        order by registered_utc,sha256""",(CUTOFF,)).fetchall()
    assert len(rows)==2080 and inventory(rows)==PIN and inventory(rows[:2043])==old.INVENTORY
    assert all(r[2]=="nba-data-gate" for r in rows[2043:])
    counts,hits = Counter(),{t:[] for t in old.TERMS}
    for i,(digest,size,_,_) in enumerate(rows,1):
        data = b"".join(x[0] for x in db.execute(
            "select data from md_source_file_chunks where sha256=? order by chunk_no",(digest,)))
        assert len(data)==size and sha256(data).hexdigest()==digest
        old.scan(data,counts,hits)
        if i==2043:
            assert counts==dict(payloads=3901,zip=165,gzip=1)
            assert [h for items in hits.values() for h in items]==[old.GENERATOR]
            counts.clear()
            hits = {t:[] for t in old.TERMS}
    assert not any(hits.values())
    return dict(through=CUTOFF,previous=old.INVENTORY,additional=inventory(rows[2043:]),
                combined=PIN,additional_objects=len(rows)-2043,additional_hits=0,**counts)


if __name__=="__main__":
    if not __debug__:
        raise RuntimeError("Assertions required")
    db = sqlite3.connect(Path(sys.argv[1]).resolve().as_uri()+"?mode=ro",uri=True)
    try:
        db.execute("BEGIN")
        print(check(db))
    finally:
        db.close()
