"""Check locally saved companion files for records of NHL quote provenance. No site scripts run."""
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
import csv
import json
from pathlib import Path
import re

ROOT = Path("G:/My Drive/Analytics/Gambling/Data/bovada-lines/Daily_Lines")
CACHE = Path.home()/"Documents/ChatGPT/Gambling/outputs/NHL_COMPANION_SCREEN_20261229T1535Z"
TERMS = ("displaygroups","markettypeid","priceid","outcomeid","selectionid","eventid","marketid",
         "capturedat","capturetime","retrievedat","memento-datetime","sp-coupon","bet-price",
         "american","/services/sports/event","/sports/hockey/nhl","startedDateTime".lower())
NUMBER = re.compile(rb"""["']?(?:priceid|outcomeid|eventid|marketid|selectionid)["']?\s*[:=]\s*["']?\d{4,}""")
ODDS = re.compile(rb"""["']?american["']?\s*[:=]\s*["']?(?:[+-]\d{3,}|even)""")
FREEZE = re.compile(rb"""(?:capturetime|capturedat|retrievedat|memento-datetime|starteddatetime)["']?\s*[:=]\s*["']?(?:20\d{2}|1\d{9})""")
GROUP = re.compile(rb"""["']?displaygroups["']?\s*:\s*\[\s*\{""")


def inspect(raw):
    b = raw.lower()
    if b.startswith((b"\xff\xfe",b"\xfe\xff")):
        b = raw.decode("utf16",errors="replace").lower().encode()
    cleaned = b.replace(b'\\"',b'"').replace(b"&quot;",b'"')
    keys = [k for k in TERMS if k.encode() in cleaned]
    result = "other"
    if raw.lstrip()[:1] in (b"{",b"["):
        try:
            result = type(json.loads(raw)).__name__
        except (ValueError,RecursionError):
            pass
    return dict(bytes=len(raw),sha256=sha256(raw).hexdigest(),kind=result,terms=" ".join(keys),
        id_value=int(bool(NUMBER.search(cleaned)) if "id" in "".join(keys) else False),
        odds_value=int("american" in keys and bool(ODDS.search(cleaned))),
        group_value=int("displaygroups" in keys and bool(GROUP.search(cleaned))),
        time_value=int(bool(FREEZE.search(cleaned)) if set(keys)&set(TERMS[7:11]+TERMS[-1:]) else False))


def paths(base):
    for d in sorted(base.iterdir()):
        if d.name.lower().endswith("_files") and re.search("nhl|hockey",d.name,re.I) and d.is_dir():
            for p in sorted(d.rglob("*")):
                if p.is_file():
                    yield p


def read(p):
    key = sha256(p.relative_to(ROOT).as_posix().encode()).hexdigest()
    path = CACHE/(key+".json")
    if path.exists():
        return json.loads(path.read_bytes())
    raw = p.read_bytes()
    assert len(raw)==p.stat().st_size
    info = dict(path_hash=key,folder=p.relative_to(ROOT).parts[0],**inspect(raw))
    with path.open("x",encoding="utf8") as f:
        json.dump(info,f,sort_keys=True)
    return info


def scan():
    CACHE.mkdir(exist_ok=True)
    entries = list(paths(ROOT))
    print("Entries",len(entries),flush=True)
    with ThreadPoolExecutor(max_workers=8) as pool:
        for n,_ in enumerate(pool.map(read,entries),1):
            if n%500==0:
                print("Checked",n,flush=True)


def may_pages():
    base = ROOT.parents[1]/"bovada_scrape/Bovada_Pages"
    def collect(p):
        path = p.relative_to(base)
        return dict(path_hash=sha256(path.as_posix().encode()).hexdigest(),
                    folder=path.parts[0],**inspect(p.read_bytes()))
    with ThreadPoolExecutor(max_workers=6) as pool:
        rows = list(pool.map(collect,paths(base)))
    assert len(rows)==64
    return rows


def reconcile(rows,may):
    from count_forward import HERE, local, records
    inventory = records(local(HERE/"private_nhl_html_inventory.csv",
        "f55d8def4c72a245f79038592c23b59c161d2b2b60fbbbc7756f2f8abb450243"))
    expected = {Path(q["source_file"]).stem+"_files":int(q["companion_files"])
                for q in inventory if q["collection"]=="bovada-lines/Daily_Lines"}
    selected = [r for r in rows if "Bovada" in r["folder"]]
    counts = Counter(r["folder"] for r in selected)
    assert all(counts[k]==n for k,n in expected.items()) and sum(expected.values())==4660
    assert set(counts)-expected.keys()=={"Bet on NHL Odds, Lines and Props _ Bovada 11.4.22_files"}
    assert len(selected)==4697 and len(rows)==6207
    assert len({r["path_hash"] for r in rows})==len(rows)
    assert len(may)==64
    for name,k,h in (("saved_resources","folder","337098cc78968d94db97a0721ae13736be135c873a446e3d6b9ccee370871d9c"),
                     ("companion_inventory","parent","e88601534a904dcb3a9194ca2260d93a9e510d80835edaa433a6bd7b38ae76cf")):
        source = selected if k=="folder" else may
        available = Counter((r["folder"],r["sha256"],r["bytes"]) for r in source)
        previous = json.loads(local(HERE/("private_nhl_"+name+".json"),h))
        assert Counter((r[k],r["sha256"],r["bytes"]) for r in previous)<=available
    return selected


def stats(rows):
    entries = sorted(rows,key=lambda r:r["path_hash"])
    blob = json.dumps(entries,sort_keys=True,separators=(",",":")).encode()
    return dict(entries=len(entries),distinct=len({r["sha256"] for r in rows}),bytes=sum(r["bytes"] for r in rows),
        json_count=sum(r["kind"]!="other" for r in rows),marked=sum(bool(r["terms"]) for r in rows),
        **{k:sum(r[k] for r in rows) for k in ("id_value","odds_value","group_value","time_value")},
        manifest_sha256=sha256(blob).hexdigest())


def audit():
    from count_forward import table
    from november_linkage import write_once
    if not __debug__:
        raise RuntimeError("Assertions required")
    files = sorted(CACHE.glob("*.json"))
    with ThreadPoolExecutor(max_workers=8) as pool:
        rows = list(pool.map(lambda p:json.loads(p.read_bytes()),files))
    assert all(p.stem==r["path_hash"] for p,r in zip(files,rows,strict=True))
    may = may_pages()
    selected = reconcile(rows,may)
    other = [r for r in rows if "Bovada" not in r["folder"]]
    assert all("Hockey-Reference.com" in r["folder"] for r in other)
    grouped = defaultdict(list)
    for r in selected:
        grouped[r["folder"]].append(r)
    by_folder = [dict(folder=k,**stats(v)) for k,v in sorted(grouped.items())]
    totals = [dict(collection=k,folders=len({r["folder"] for r in v}),**stats(v))
              for k,v in (("Bovada",selected),("Hockey Reference",other),("Bovada May 2022",may))]
    write_once("whole_board_folders",table(by_folder))
    write_once("whole_board_collections",table(totals))


if __name__=="__main__":
    scan()
    audit()
