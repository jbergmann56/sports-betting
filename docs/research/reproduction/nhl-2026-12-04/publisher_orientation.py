"""Audit original totals layout, preserving every raw value and missing side. No quote repairs."""
from collections import Counter,defaultdict
from decimal import Decimal,InvalidOperation
from hashlib import sha256
import json
from pathlib import Path
import sys
from xml.etree import ElementTree as ET
from zipfile import ZipFile

from count_forward import HERE, local, records, table
from sbro_publisher_gap import lookup
from workbook_formula_trace import MASTER, SEGMENTS, checked


def official():
    manifest = json.loads(local(HERE/"pre2023_official_schedule_manifest.json",
        "04f977e312b96b2eacb3a87c7de1f3e6b376638502388c2841e65378b11c4a59"))
    teams = defaultdict(dict)
    with ZipFile(HERE/"pre2023_official_club_schedules.zip") as z:
        assert len(z.namelist())==len(manifest)==63
        for meta in manifest:
            raw = z.read(meta["file"])
            assert sha256(raw).hexdigest()==meta["sha256"]
            team = meta["file"].split("_")[0]
            for g in json.loads(raw)["games"]:
                if g["gameType"] not in (2,3):
                    continue
                gid = str(g["id"])
                assert g["gameState"] in ("OFF","FINAL") and team not in teams[gid]
                a,h = g["awayTeam"],g["homeTeam"]
                teams[gid][team] = (g["gameDate"],a["abbrev"],h["abbrev"],str(a["score"]),str(h["score"]))
    return teams


def layout(path,pairs):
    with ZipFile(path) as z:
        assert len(z.namelist())==10 and not any("comment" in n.lower() for n in z.namelist())
        x = ET.fromstring(z.read("xl/worksheets/sheet1.xml"))
        book = ET.fromstring(z.read("xl/workbook.xml"))
        sheet, = list(book.find("{*}sheets"))
        assert sheet.get("state","visible")=="visible" and not book.findall(".//{*}definedName")
        assert not x.findall(".//{*}f") and not x.findall(".//{*}hyperlink")
        assert not any(a.get("hidden") in ("true","1") for a in x.iter())
        assert not ET.fromstring(z.read("xl/styles.xml")).findall(".//{*}numFmt")
        merged = [a.get("ref") for a in x.find("{*}mergeCells")]
        assert set(merged)=={"K1:L1","M1:N1","O1:P1"}
        strings = [t.text for t in ET.fromstring(z.read("xl/sharedStrings.xml")).iterfind(".//{*}t")]
        assert strings[:13]==["Date","Rot","VH","Team","1st","2nd","3rd","Final","Open","Close",
                              "PuckLine","OpenOU","CloseOU"]
        names = {str(t[3]) for f,_,v,h in pairs.values() if f==path.name for t in (v,h)}
        other = set(strings[13:])-names-{"V","H"}
        assert other<=set(("NL","-","F","a100"))
        rows = list(x.find("{*}sheetData"))[1:]
        styles = [c.get("s") for row in rows for c in row if c.get("r").startswith("P")]
        assert len(styles)==len(rows) and set(styles)=={"1"}
        return dict(file=path.name,team_rows=len(rows),headers="|".join(merged),
                    close_price_styles=len(set(styles)),remaining_strings="|".join(sorted(other)),
                    side_definition="ABSENT",book="UNKNOWN",observation_time="UNKNOWN")


def number(s):
    try:
        n = Decimal(str(s))
    except InvalidOperation:
        return None
    return n if n.is_finite() else None


def compare(line,over,under,visitor,home):
    a,b = map(number,(visitor[1],home[1]))
    if not line or not over or not under:
        return "MISSING_ORIGINAL"
    if any(number(q[0])!=number(line) for q in (visitor,home)):
        return "DIFFERENT_LINE"
    o,u = map(number,(over,under))
    if any(n is None or n!=int(n) or abs(n)<100 for n in (a,b,o,u)):
        return "INVALID_PRICE"
    if (a,b)==(o,u):
        return "BOTH" if a==b else "VISITOR_OVER_ONLY"
    return "VISITOR_UNDER_ONLY" if (b,a)==(o,u) else "NEITHER"


def audit(package,cache):
    manifest = json.loads(local(HERE/"sbro_publisher_manifest.json",
        "65c602495e10ffa56e983aede58dc7705c7c5f98e4f1fd2dd2de31d1478b63ec"))
    pairs = lookup(cache)
    layouts = [layout(cache/m["file"],pairs) for m in manifest if m["file"].endswith(".xlsx")]
    assert sha256(package.read_bytes()).hexdigest()==SEGMENTS
    with ZipFile(package) as z:
        master = records(checked(z,MASTER))
    clubs = official()
    data = []
    for r in master:
        if r["season_end"] not in ("2021","2022"):
            continue
        gid = r["game_id"]
        key = r["date"],r["away_abbr"],r["home_abbr"]
        final = key+(r["away_goals"],r["home_goals"])
        assert clubs[gid]=={key[1]:final,key[2]:final},gid
        name,row,v,h = pairs[key]
        score_ok = (str(v[7]),str(h[7]))==final[-2:]
        line,o,u = r["total_line"],r["over_price"],r["under_price"]
        if o and u:
            assert r["total_source"]=="Workbook" and r["total_snapshot"]=="capture_time_unknown"
            cohort = "PAIRED_WORKBOOK"
        elif "flancast90" in r["total_source"]:
            assert not o and u and r["total_snapshot"]=="closing"
            assert number(line)==number(v[14])==number(h[14]) and number(u)==number(h[15])
            cohort = "ARCHIVE_MISSING_OVER"
        else:
            cohort = "OTHER_INCOMPLETE"
        item = dict(game_id=gid,date=key[0],away=key[1],home=key[2],cohort=cohort,source_row=r["total_source_row"],
            line=line,over=o,under=u,file=name,visitor_row=row,home_row=row+1,
            official_away=final[3],official_home=final[4],visitor_final=v[7],home_final=h[7],
            scores_agree=int(score_ok))
        for label,i in (("open",12),("close",14)):
            for prefix,source in (("v",v),("h",h)):
                item[label+"_"+prefix+"_line"] = source[i]
                item[label+"_"+prefix+"_price"] = source[i+1]
            item[label+"_comparison"] = compare(line,o,u,v[i:i+2],h[i:i+2])
        data.append(item)
    assert len(data)==len(pairs)==len(clubs)==len({r["game_id"] for r in data})==2353
    assert len({(r["file"],r["visitor_row"]) for r in data})==2353
    assert Counter(r["cohort"] for r in data)==dict(PAIRED_WORKBOOK=1347,ARCHIVE_MISSING_OVER=990,
                                                   OTHER_INCOMPLETE=16)
    summary = []
    for snapshot in ("open","close"):
        for flag in (1,0):
            group = [r for r in data if r["cohort"]=="PAIRED_WORKBOOK" and r["scores_agree"]==flag]
            counts = Counter(r[snapshot+"_comparison"] for r in group)
            summary.append(dict(snapshot=snapshot,scores_agree=flag,games=len(group),
                **{k:counts[k] for k in ("DIFFERENT_LINE","INVALID_PRICE","VISITOR_OVER_ONLY",
                                          "VISITOR_UNDER_ONLY","BOTH","NEITHER")}))
    return dict(layout=table(layouts),games=table(data),summary=table(summary))


if __name__=="__main__":
    if not __debug__:
        raise RuntimeError("Assertions required")
    for suffix,body in audit(*map(Path,sys.argv[1:])).items():
        path = HERE/f"publisher_orientation_{suffix}.csv"
        if path.exists():
            assert path.read_text(encoding="utf8")==body,path
        else:
            with path.open("x",encoding="utf8",newline="") as f:
                f.write(body)
        print(path.name,sha256(body.encode()).hexdigest())
