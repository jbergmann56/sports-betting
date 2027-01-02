"""Trace exact historical totals to literal workbook cells. Never infer the O/P price market."""
from collections import defaultdict
from datetime import date,timedelta
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
import sys
from xml.etree import ElementTree as ET
from zipfile import ZipFile

from edition_24h import HERE, local, read, records, table

BOOK = "4a3373161a80740f350b020ad3bf970b63025d9fa4e7e05452a94da161696159"
PAYLOAD = "d636be8a99598493515b1a760ceef6d1628061828ed575dd4bcafc3f3a8e721b"
CLOCK = "ebc490c9f1ace248e5dedb006e215edcba49a9b60f42f3ac75e02cce79e77ad6"
COLS = dict(C="c03_Date",K="c11_Away",L="c12_Home",O="c15_Away Puck Line",P="c16_Home Puck Line Odds",
            Q="c17_Away Puck Line",R="c18_Away Odds",S="c19_Home Odds",T="c20_Over Under",U="c21_OU Odds",
            AL="c38_Date2",AM="c39_Time")


def price(s):
    return 100 if s=="EVEN" else int(s)


def candidates():
    groups = defaultdict(dict)
    for q in read("edition_market_pairs"):
        k = tuple(q[f] for f in ("game_id","capture_utc","event_id","response_sha256"))
        assert q["market"] not in groups[k]
        groups[k][q["market"]]=q
    assert len(groups)==264
    for r in records(local(HERE/"edition_24h_boards.csv",CLOCK)):
        k = tuple(r[f] for f in ("game_id","capture_utc","event_id","response_sha256"))
        markets = groups.pop(k)
        assert set(markets)=={"ML","PL","OU"}
        assert r["changed"]=="0" and r["replay"]=="BLOCKED"
        if r["price_candidate"]:
            assert r["price_candidate"]=="OU" and markets["OU"]["price_candidate"]=="1"
            yield markets
    assert not groups


def compare(o,p,markets):
    matches = []
    for name,r in sorted(markets.items()):
        a,b = price(r["american"]),price(r["other_american"])
        if (o,p)==(a,b):
            matches.append(name+"_as_quoted")
        if (o,p)==(b,a) and a!=b:
            matches.append(name+"_reversed")
    return " ".join(matches)


def audit(bundle):
    with ZipFile(bundle) as z:
        raw = z.read("upload/NHL_DB_Gamble91.xlsx")
        doc = z.read("data/workbook_payload.json")
    assert sha256(raw).hexdigest()==BOOK and sha256(doc).hexdigest()==PAYLOAD
    data = json.loads(doc)
    with ZipFile(BytesIO(raw)) as z:
        assert not any(k.startswith("xl/revisions/") for k in z.namelist())
        sheet = ET.fromstring(z.read("xl/worksheets/sheet1.xml"))
        strings = ["".join(t.itertext()) for t in ET.fromstring(z.read("xl/sharedStrings.xml"))]
    anchor = sheet.find(".//{*}c[@r='Q2597']/{*}f")
    assert anchor.attrib=={"t":"shared","ref":"Q2597:Q2618","si":"1057"}
    assert anchor.text=="IF(R2597>=-110,1.5,-1.5)"
    cells = {c.get("r"):c for c in sheet.findall(".//{*}c")}
    def cell(col,n):
        c = cells.get(col+str(n))
        if c is None:
            return None
        f = c.find("{*}f")
        if col=="Q" and n!=1:
            assert 2597<n<=2618 and f is not None and f.attrib=={"t":"shared","si":"1057"}
            assert not f.text and c.findtext("{*}v")=="1.5"
        else:
            assert f is None
        assert c.get("t") in (None,"n","s")
        v = c.findtext("{*}v")
        return strings[int(v)] if c.get("t")=="s" else v
    assert all(cell(c,1)==k.split("_",1)[1] for c,k in COLS.items())
    results = []
    for markets in candidates():
        q = markets["OU"]
        n = int(q["price_source_row"])
        original,source = (data[k][n-2] for k in ("raw","source"))
        assert n==original["source_row"]==source["source_row"]
        assert source["identity_status"]=="exact" and source["game_id"]==int(q["game_id"])
        assert source["price_mapping_ambiguous"]==1 and source["source_feature_timing"]=="unverified_original"
        assert (source["away"],source["home"])==(q["away"],q["home"])
        v = {col:cell(col,n) for col in COLS}
        for col,k in COLS.items():
            x = v[col]
            if col=="C":
                day = (date(1899,12,30)+timedelta(days=int(x))).isoformat()
                assert day==q["date"]==source["date"]==original[k][:10]
            elif col in ("R","S","AL","AM"):
                assert x is None and original[k] is None
            elif col in ("O","P","Q","T"):
                assert float(x)==original[k]
            else:
                assert x==original[k]
        assert q["side"]=="O" and q["other"]=="U" and float(q["handicap"])==float(v["T"])
        assert v["U"].strip().split("/")==[q["american"],q["other_american"]]
        assert q["price_source_clock"]=="capture_time_unknown"
        row = {k:q[k] for k in ("game_id","date","away","home","edition","capture_utc","event_id",
                                "response_sha256","price_source_row","price_source_clock","forecast_issuance","replay")}
        cached = v.pop("Q")
        results.append(dict(**row,**v,q_cached=cached,q_anchor="Q2597",q_source="R"+str(n),
                            q_status="FORMULA_BLANK_INPUT",ambiguous=1,
                            op_equal=compare(int(v["O"]),int(v["P"]),markets)))
    assert len(results)==20 and len({r["game_id"] for r in results})==12
    return results


if __name__=="__main__":
    if not __debug__:
        raise RuntimeError("Assertions required")
    body = table(audit(Path(sys.argv[1])))
    path = HERE/"edition_workbook_cells.csv"
    if path.exists():
        assert path.read_text(encoding="utf8")==body
    else:
        with path.open("x",encoding="utf8",newline="") as f:
            f.write(body)
    print(path.name,sha256(body.encode()).hexdigest())
