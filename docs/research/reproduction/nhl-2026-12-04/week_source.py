"""Trace week conflicts to original spreadsheet cells. No replacement scores or edits."""
from collections import Counter, defaultdict
from io import BytesIO
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile
import re
import sys
import xml.etree.ElementTree as ET

import adaptive_earlier as earlier
import november_day0 as day0
import workbook_market_origins as wb
from count_forward import records, table
from day0_totals_attribution import WORKBOOK, MAP
from direct_day0 import saved
from november_linkage import pin, write_once
from structural_totals_replay import training_frame

CONFLICTS = "bb9e0e9f1d746d9e70414cdb24a27bdb909c61be3f29ca41e77913b2f3c2b64f"
BASE = "efbe22cf54d97d5c88ae32f216ab5df22988371716290c650eb4f64d9b22289b"
SCRIPTS = {
    "apply_dataset_conventions": "537c8ce497874d60f224844dd099b9f9625c5f0b01dac54637fe7802f72f9cbd",
    "model_nhl": "e051d1665616c51e038a73cdc8a38f7c37c976bb4b73f3c8ab5d5aea71f90bfa",
    "segment_nhl": "daff0ce38266d27d0567b1f452c1cda53743c6739acc18e4bf21470206e28657",
}


def workbook(raw):
    with ZipFile(BytesIO(raw)) as z:
        sheet = ET.fromstring(z.read("xl/worksheets/sheet1.xml"))
        strings = ["".join(e.itertext()) for e in ET.fromstring(z.read("xl/sharedStrings.xml"))]
    value, formula, shared = {}, {}, {}
    for cell in sheet.findall(".//{*}c"):
        ref = cell.get("r")
        if not re.fullmatch("[BC][0-9]+",ref):
            continue
        v = cell.findtext("{*}v")
        value[ref] = strings[int(v)] if cell.get("t")=="s" else v
        f = cell.find("{*}f")
        if ref.startswith("B") and f is not None:
            formula[ref] = f
            if f.text and f.get("si"):
                assert f.get("si") not in shared
                shared[f.get("si")] = ref
    assert value["C496"]=="44479" and value["B731"]=="#REF!"
    return value,formula,shared


def trace(n,week,cells):
    value,formula,shared = cells
    ref = f"B{n}"
    assert value[ref]==week
    if ref not in formula:
        assert week in ("92","93")
        return "literal","",""
    f = formula[ref]
    origin = ref if f.text else shared[f.get("si")]
    text = formula[origin].text
    m = re.fullmatch(r"TRUNC\(1\+\(C(\d+)-\$C\$496\)/7,0\)-1",text)
    assert m, text
    row = int(m.group(1))+n-int(origin[1:])
    assert row==n or (n,row)==(1460,1459)
    serial = int(value[f"C{row}"])
    assert serial>=44479 and (serial-44479)//7==int(week)
    return origin,f"C{row}",text


def fallback(g):
    return 90+int(g["playoff_round"]) if g["game_type"]=="P" else int(g["season_week"])


def compare(games,schedule,ids):
    weeks = {int(i):int(r["analysis_week"]) for i,r in games.items()}
    alternate = {int(i):fallback(r) for i,r in games.items()}
    narrow = weeks | {int(i):alternate[int(i)] for i in ids}
    assert sum(weeks[i]!=narrow[i] for i in weeks)==149
    original = training_frame(schedule,weeks)
    assert original==training_frame(schedule,narrow)
    full = training_frame(schedule,alternate)
    assert len(full)==len(original)
    changed = []
    for a,b in zip(original,full):
        y,i,phase,v,_ = a
        assert (y,i,a[-1])==(b[0],b[1],b[-1])
        if a!=b:
            assert v[3]!=b[3][3] and not v[4] and str(i) not in ids
            changed.append(dict(game_id=i,season_end=y,original=weeks[i],elapsed=alternate[i],
                                original_phase=phase,elapsed_phase=b[2],
                                rates_changed=int(v[:2]!=b[3][:2])))
    assert {str(a[1]) for a in original if a[0]>=2021}==games.keys()
    assert Counter(r["season_end"] for r in changed)=={2021:339,2022:10,2023:21}
    return changed


def controls(games,ids):
    release,path,*_ = day0.inputs()
    rows = records(path.read_bytes())
    hits = Counter()
    for r in rows:
        i = r["game_id"]
        g = games[i]
        assert (r["date"],r["away"],r["home"])==(g["date"],g["away_abbr"],g["home_abbr"])
        assert r["week"]==g["analysis_week"] and r["early"]==str(int(r["week"])<=7)
        if i in ids:
            assert g["game_type"]=="R" and fallback(g)>7
            hits[i]+=1
            r["week"] = str(fallback(g))
    assert len(hits)==139 and sum(hits.values())==832
    _,original = day0.frozen(release,path,"native")
    with TemporaryDirectory() as tmp:
        copy = Path(tmp)/"diagnostic.csv"
        copy.write_bytes(table(rows).encode())
        _,changed = day0.frozen(release,copy,"native")
    assert original==changed
    return hits


def run(root,dl):
    if not __debug__:
        raise RuntimeError("Assertions required")
    master,schedule,_,_ = earlier.shadow.original.archive(root,dl)
    earlier.validate(master,schedule)
    games = {r["game_id"]:r for r in master}
    with ZipFile(dl/"NHL_SEGMENT_CHAMPION_CHALLENGER_PACKAGE.zip") as z:
        for name,digest in SCRIPTS.items():
            pin(z.read("nhl_validation/"+name+".py"),digest)
        base = records(pin(z.read("outputs/nhl_segments_2025/NHL_BASE_OOS_PSEUDO_HISTORY_2021_2025.csv"),BASE))
    assert len(base)==len(games) and {x["game_id"] for x in base}==games.keys()
    for r in base:
        g = games[r["game_id"]]
        assert r["analysis_week"]==g["analysis_week"]
        assert int(r["early"])==(int(g["analysis_week"])<=7)
    with ZipFile(dl/"NHL_ANALYSIS_AND_AUDIT_BUNDLE.zip") as z:
        pin(z.read("scripts/rebuild_nhl.py"),"761bd9e1a345672f79edd2f150dc1aeca5b06b8c7ffcf633e29f0005ee337b3b")
        cells = workbook(pin(z.read(wb.WORKBOOK),WORKBOOK))
        source = records(pin(z.read(wb.SOURCE),MAP))
    conflict = saved("adaptive_earlier_conflicts.csv",CONFLICTS)
    affected = {r["conflicting_game"]:r for r in conflict if r["season"]=="2022"}
    assert len(affected)==149 and len(conflict)==150
    hits = controls(games,affected)
    changed = compare(games,schedule,affected)
    rows,linked = [],defaultdict(set)
    for r in source:
        n,i,w = int(r["source_row"]),r["game_id"],r["source_week"]
        assert cells[0]["B"+str(n)]==(w or "#REF!")
        if i:
            linked[i].add(w)
        if i not in affected:
            continue
        g,c = games[i],affected[i]
        assert g["date"]==r["date"]==c["league_date"]>=c["start"]
        assert w==g["analysis_week"]==c["input_block"] and int(w)+1==fallback(g)
        origin,date_cell,text = trace(n,w,cells)
        assert (origin=="literal")==(g["game_type"]=="P")
        rows.append(dict(game_id=i,league_date=g["date"],game_type=g["game_type"],
                         source_row=n,identity=r["identity_status"],week=w,alternative=fallback(g),
                         formula_origin=origin,date_cell=date_cell,formula_at_origin=text,
                         conflict_block=c["affected_block"],block_start=c["start"],
                         day0_controls_per_game=hits[i]))
    assert len(source)==2654 and len(linked)==2131 and len(rows)==151
    assert {r["game_id"] for r in rows}==affected.keys()
    assert all(linked.get(i,{""})=={g["source_week"]} for i,g in games.items())
    assert not linked.keys()-games.keys()
    write_once("week_source_cells",table(rows))
    write_once("week_source_phase",table(changed))


if __name__=="__main__":
    run(*map(Path,sys.argv[1:]))
