"""Read-only, dated NHL release metadata and artifact check. Never read account or forecast outcomes."""
from collections import Counter
from contextlib import closing
from hashlib import sha256
import json
from pathlib import Path
import sqlite3
import sys

from count_forward import HERE,table

ROOT = HERE.parents[3]
AUTH = "legacy_models/nhl_day0/NHL_DAY0_PRODUCTION_AUTHORITY_2026_10_26.json"
CODE = "legacy_models/nhl_day0/day0_production.py"
PINS = {AUTH:"e1190a673ef54a42b1145c83add783ff30bc56bf6f6179c7068b27e795808424",
        CODE:"ae1f9c5bf3b26deb5b421a235c14bbb28a259429edfa198db422f05265107579"}
MARKERS = ("pl_early_composite","ou_late_over_consensus","segment_router","v0.1")
CATALOG = """select sha256,bytes,sensitivity from md_source_files where
sensitivity in ('MODEL_INTERNAL','PUBLIC_MARKET') and
((upper(original_name) like '%NHL%' and upper(original_name) not like '%CASH%')
or sha256 in (select i.source_sha256 from md_run_inputs i join md_model_runs r
using(run_id) where upper(r.sport)='NHL')) order by sha256"""


def digest(sources):
    hashes = sorted(r[0].lower() for r in sources)
    return sha256("".join(h+"\n" for h in hashes).encode()).hexdigest()


def artifact(root,entry):
    path = entry["location"]
    assert path in PINS and entry["sha256"]==PINS[path]
    raw = (root/path).read_bytes()
    assert len(raw)==entry["bytes"] and sha256(raw).hexdigest()==PINS[path]
    assert entry["artifact_role"]==("CODE" if path==CODE else "AUTHORITY")
    return raw


def check(db,root):
    releases = list(db.execute("select * from model_releases where upper(sport)='NHL' order by release_id"))
    catalog = list(db.execute(CATALOG))
    rows = []
    for release in releases:
        rid = release["release_id"]
        meta = [release]
        def entries(name,order):
            values = list(db.execute(f"select * from {name} where release_id=? order by {order}",(rid,)))
            meta.extend(values)
            return values
        statuses = entries("model_release_status","effective_from_utc,status_id")
        assert len(statuses)==1
        status = statuses[0]
        aliases = entries("model_release_aliases","model_version,market")
        history = entries("model_release_artifact_status","effective_from_utc,status_id")
        artifacts = entries("model_release_artifacts","location")
        runs = Counter(r[0] for r in db.execute("""select r.run_kind from md_model_runs r join
            md_run_releases m using(run_id) where r.sport='NHL' and m.release_id=?""",(rid,)))
        for a in artifacts:
            assert artifact(root,a)==artifact(ROOT,a)
        text = json.dumps([dict(r) for r in meta],sort_keys=True).lower()
        rows.append(dict(release=rid,release_date=release["release_local_date"],registered=release["registered_utc"],
            markets="|".join(json.loads(release["markets_json"])),training=release["training_cutoff"],
            role=status["role"],scoring=status["scoring_authority"],wagering=status["wagering_authorized"],
            effective=status["effective_from_utc"],evidence=status["evidence_level"],
            aliases="|".join(a["model_version"] for a in aliases),artifact_status=release["artifact_status"],
            artifact_updates=len(history),verified_files=len(artifacts),golden_links=runs["GOLDEN_FIXTURE"],
            research_links=runs["RESEARCH"],all_run_links=sum(runs.values()),
            marker_hits="|".join(k for k in MARKERS if k in text)))
    counts = Counter(r[2] for r in catalog)
    source = dict(selected=len(catalog),model_files=counts["MODEL_INTERNAL"],public_market=counts["PUBLIC_MARKET"],
                  total_bytes=sum(r[1] for r in catalog),sorted_source_digest=digest(catalog))
    return rows,[source]


def verify(rows,inventory):
    auth = json.loads((ROOT/AUTH).read_bytes())
    assert not auth["wagering_authorized"]
    champions = {m["champion"] for m in auth["champion_and_challenger"].values()}
    assert {r["aliases"] for r in rows if int(r["scoring"])}==champions and len(champions)==3
    assert all(int(r["wagering"])==0 and not r["marker_hits"] and int(r["artifact_updates"])==0 for r in rows)
    assert len(rows)==8 and all(int(r["verified_files"])==2*int(r["scoring"]) for r in rows)
    assert inventory[0]["sorted_source_digest"]=="99104af094e369df9cd3cafc575e60bd5d737f13e983e3ad0b1ec987b3e34d25"


if __name__=="__main__":
    if not __debug__:
        raise RuntimeError("Assertions required")
    root = Path(sys.argv[1]).resolve()
    with closing(sqlite3.connect((root/"data/gambling.sqlite").as_uri()+"?mode=ro",uri=True)) as db:
        db.row_factory = sqlite3.Row
        db.execute("BEGIN")
        rows,inventory = check(db,root)
    verify(rows,inventory)
    for suffix,data in (("releases",rows),("sources",inventory)):
        path = HERE/f"release_snapshot_20261229_{suffix}.csv"
        body = table(data)
        if path.exists():
            assert path.read_text(encoding="utf8")==body,path
        else:
            with path.open("x",encoding="utf8",newline="") as f:
                f.write(body)
        print(path.name,sha256(body.encode()).hexdigest())
