"""Read-only recovery screen across pinned histories. Do not execute archive contents."""
import gzip
import subprocess
import sys
from collections import Counter
from hashlib import sha256
from io import BytesIO
from zipfile import ZipFile
from december_three_search import targets,s

ROOTS = (
    "3777f4eb0fed94afb39c88e6476ad06fc26578f5",  # PR 80
    "d8243977939c8a58c8b875f738c90d4968343882",  # PR 99
    "c4466282bbf282f8948bbfb1caddbe78f5fbe345",  # PR 94
    "a49a4a255f3df1a775e8b55cc466081980d8decd",  # main
    "d08aaba9ac5d26d8a324e8686e457e6aae0b58a7",  # archived Plan A
    "37ee287a572febb3b890a98fd0bdd31b05a9f76b",  # earlier Plan A
    "66d9f2d40e5091ab741f5073bf648354b32c074e",  # fixture source
)
MARKERS = (b"earlyplcomposite",b"earlypucklinecomposite",b"lateoverconsensus",b"segmentrouterv01",
           b"prospectivev01",b"segmentv01",b"prospectivechallengerregistry",b"frozenv01")
OLDER = "51a7152c44982ed2119e8e457994821b9c2b9c3c5950382f68cefe316c65d9c1"


def examine(data,name,wanted,counts):
    counts["nodes"] += 1
    h = sha256(data).hexdigest()
    if h in wanted:
        yield name,h,wanted[h]
    if data.startswith(b"PK\x03\x04"):
        counts["zip"] += 1
        with ZipFile(BytesIO(data)) as z:
            for e in z.infolist():
                yield from examine(z.read(e),name+"!"+e.filename,wanted,counts)
    elif data.startswith(b"\x1f\x8b"):
        counts["gzip"] += 1
        yield from examine(gzip.decompress(data),name+"!gzip",wanted,counts)
    else:
        counts["leaf"] += 1
        if data.startswith(b"version https://git-lfs.github.com/spec"):
            counts["pointers"] += 1
        raw = name.encode()+b" "+data
        compact = raw.lower().translate(None,DELETE)
        match = [m.decode() for m in MARKERS if m in compact]
        if match:
            yield name,h,"|".join(match)


DELETE = bytes(x for x in range(256) if not (97<=x<=122 or 48<=x<=57))


def screen():
    raw = subprocess.check_output(["git","rev-list","--objects",*ROOTS])
    inventory = subprocess.check_output(["git","cat-file","--batch-check=%(objecttype) %(objectname) %(rest)"],input=raw)
    files = sorted(line.split(" ",2)[1:] for line in inventory.decode().splitlines() if line.startswith("blob "))
    assert len(files)==len({p[0] for p in files})==6720
    wanted = {r["sha256"]:r["date"]+"/"+r["target"] for r in targets()}
    wanted[OLDER] = "Oct 6 registry digest"
    counts = Counter(blobs=len(files))
    matches = []
    with subprocess.Popen(["git","cat-file","--batch"],stdin=subprocess.PIPE,stdout=subprocess.PIPE) as git:
        for oid,path in files:
            git.stdin.write((oid+"\n").encode())
            git.stdin.flush()
            i,kind,length = git.stdout.readline().decode().split()
            assert (i,kind)==(oid,"blob")
            b = git.stdout.read(int(length))
            assert len(b)==int(length) and git.stdout.read(1)==b"\n"
            for name,h,hit in examine(b,path,wanted,counts):
                matches.append(dict(blob=oid,path=name,sha256=h,match=hit))
        git.stdin.close()
        assert git.wait()==0
    counts["hits"] = len(matches)
    return dict(inventory=sha256("\n".join(i for i,p in files).encode()).hexdigest(),**counts),matches


if __name__=="__main__":
    if not __debug__:
        raise RuntimeError("Assertions required")
    counts,rows = screen()
    print(counts)
    print(Counter(r["path"].split(".")[-1] for r in rows))
    print(Counter(r["match"] for r in rows))
    if "--save" in sys.argv:
        s.write_once("december_history_inventory",s.csv_report([counts]))
        s.write_once("december_history_matches",s.csv_report(rows))
