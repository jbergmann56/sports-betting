"""Read-only NHL registration check for candidate names recovered from the October messages."""
from collections import Counter
from hashlib import sha256
from pathlib import Path
import sqlite3

from day0_forward import HERE, csv_report, local, records
from november_linkage import write_once

MENTIONS = "e81839f2259fbb1104e9bc6725e661459fc41bbc4e723dafe6331b01ee273dc0"
SOURCE_SET = "99104af094e369df9cd3cafc575e60bd5d737f13e983e3ad0b1ec987b3e34d25"
NEW_SET = "715d8df1b6c51c1b57eb2a3fa72a75bc166540806eccf90dc7df896c45899262"
RUN = "NHL_V11_RESEARCH_2026-12-29_6796531045f2"
QUERY = """
SELECT sha256, bytes, chunk_count, sensitivity, registered_utc, original_name FROM md_source_files
WHERE registered_utc <= '2026-12-29T13:13:54.025243+00:00' AND sensitivity IN ('MODEL_INTERNAL','PUBLIC_MARKET') AND
  (sha256 IN (SELECT i.source_sha256 FROM md_run_inputs i JOIN md_model_runs r USING(run_id)
              WHERE upper(r.sport)='NHL' AND r.created_utc <= '2026-12-29T13:13:54.025243+00:00')
   OR (upper(original_name) LIKE '%NHL%' AND upper(original_name) NOT LIKE '%CASH%'))
ORDER BY sha256
"""


def checked(parts,expected,n,size):
    if not parts or len(parts)!=n or [i for i,_ in parts]!=list(range(n)):
        raise ValueError("Missing or unordered source chunks")
    b = b"".join(x for _,x in parts)
    if len(b)!=size or sha256(b).hexdigest()!=expected:
        raise ValueError("Source bytes disagree with catalog")
    return b


def prepare(names):
    return {k:[k.lower().encode(enc) for enc in ("utf8","utf-16le","utf-16be")] for k in names}


def matches(raw,markers):
    low = raw.lower()
    return {name for name,needles in markers.items() if any(needle in low for needle in needles)}


def audit(db):
    if not __debug__:
        raise RuntimeError("Assertions required")
    data = records(local(HERE/"october_version_mentions.csv",MENTIONS))
    names = sorted({r["literal_identifier"].removesuffix("_v0.1") for r in data})
    assert len(names)==9
    markers = prepare(names+["SEGMENT_ROUTER"])
    db.execute("PRAGMA query_only=ON")
    db.execute("BEGIN")
    files = list(db.execute(QUERY))
    before = [r for r in files if r[4][:10] < "2026-12-29"]
    added = [r for r in files if r[4][:10] == "2026-12-29"]
    inputs = {r[0] for r in db.execute("SELECT source_sha256 FROM md_run_inputs WHERE run_id=?",(RUN,))}
    assert len(inputs)==42 and len(inputs.intersection(r[0] for r in added))==40
    assert [r[5] for r in added if r[0] not in inputs]==["nhl-v11-state.json"]
    assert len(files)==452 and sum(r[1] for r in files)==38959211
    results = []
    for cohort,subset,digest,counts in (
            ("prior",before,SOURCE_SET,{"MODEL_INTERNAL":360,"PUBLIC_MARKET":51}),
            ("added",added,NEW_SET,{"MODEL_INTERNAL":41})):
        fingerprint = sha256("".join(f[0].lower()+"\n" for f in subset).encode()).hexdigest()
        assert fingerprint==digest and Counter(f[3] for f in subset)==counts
        hit = Counter()
        for h,size,n,category,_,_ in subset:
            parts = list(db.execute("SELECT chunk_no,data FROM md_source_file_chunks WHERE sha256=? ORDER BY chunk_no",(h,)))
            for k in matches(checked(parts,h,n,size),markers):
                hit[k,category]+=1
        results.extend(dict(cohort=cohort,stem=k,category=category,verified_files=counts[category],
                            files_with_literal=hit[k,category],source_set_sha256=fingerprint)
                       for k in markers for category in sorted(counts))
    return results


if __name__=="__main__":
    path = Path("C:/Github/Sports-Betting/data/gambling.sqlite")
    connection = sqlite3.connect(path.as_uri()+"?mode=ro",uri=True)
    try:
        rows = audit(connection)
        print("matching file and stem pairs",sum(r["files_with_literal"] for r in rows))
        write_once("october_named_sources",csv_report(rows))
    finally:
        connection.close()
