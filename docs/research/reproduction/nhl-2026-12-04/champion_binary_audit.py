"""Read pinned metadata as inert records. Never import archived classes or execute their methods."""
from dataclasses import dataclass
import json
from pathlib import Path
import pickletools
import sys
from zipfile import ZipFile

from november_linkage import pin, write_once
import champion_registry_lineage as source
from october_cohort import render, read_csv, digest

NAME = source.FOLDER+"nhl_segment_champion_challengers.pkl"
MODEL = "88002c603be3a74feb3b0f3e3d5b1fa891a0a45b7c369ee72a8ddb347c19f3e0"


@dataclass
class Record:
    kind: object
    state: object = None
    args: object = None


def inspect(blob):
    """Support only opcodes present in this artifact. Treat all calls and objects as data."""
    stack,memo,marks = [],[],[]
    strings = []
    for n,(op,arg,pos) in enumerate(pickletools.genops(blob),1):
        tag = op.name
        if tag in ("PROTO","FRAME"):
            continue
        if tag=="MARK":
            marks.append(len(stack))
        elif tag=="MEMOIZE":
            memo.append(stack[-1])
        elif tag in ("BINGET","LONG_BINGET"):
            stack.append(memo[arg])
        elif tag in ("BININT1","BININT2","BININT","LONG1","BINFLOAT","BINBYTES","SHORT_BINBYTES","SHORT_BINUNICODE"):
            stack.append(arg)
            if tag=="SHORT_BINUNICODE":
                strings.append(arg)
        elif tag in ("EMPTY_DICT","EMPTY_LIST","EMPTY_TUPLE","NONE","NEWFALSE","NEWTRUE"):
            stack.append(dict(EMPTY_DICT={},EMPTY_LIST=[],EMPTY_TUPLE=(),NONE=None,NEWFALSE=False,NEWTRUE=True)[tag])
        elif tag in ("SETITEMS","APPENDS","TUPLE"):
            i = marks.pop()
            block = stack[i:]
            del stack[i:]
            if tag=="TUPLE":
                stack.append(tuple(block))
            elif tag=="APPENDS":
                stack[-1].extend(block)
            else:
                for k,v in zip(block[::2],block[1::2],strict=True):
                    if k in stack[-1]:
                        raise ValueError("duplicate key")
                    stack[-1][k]=v
        elif tag in ("TUPLE1","TUPLE2","TUPLE3"):
            i = int(tag[-1])
            stack[-i:] = [tuple(stack[-i:])]
        elif tag in ("STACK_GLOBAL","NEWOBJ","REDUCE"):
            right,left = stack.pop(),stack.pop()
            if tag=="STACK_GLOBAL":
                stack.append((left,right))
            else:
                stack.append(Record(left,args=right))
        elif tag=="BUILD":
            state = stack.pop()
            obj = stack[-1]
            if not isinstance(obj,Record) or obj.state is not None:
                raise ValueError("unexpected state")
            obj.state=state
        elif tag=="APPEND":
            val = stack.pop()
            stack[-1].append(val)
        elif tag=="SETITEM":
            val,k = stack.pop(),stack.pop()
            if k in stack[-1]:
                raise ValueError("duplicate key")
            stack[-1][k]=val
        elif tag=="STOP":
            if len(stack)!=1 or marks or pos+1!=len(blob):
                raise ValueError("incomplete structure")
            return stack[0],strings,n
        else:
            raise ValueError("unsupported opcode "+tag)
    raise ValueError("missing stop")


def groups(track,node,manifest,records):
    schema = node["selected_schema"]
    assert schema==manifest["selected_schemas"][track]
    assert set(node)=={"selected_schema","champion","offset_linear","gradient_residual"}
    for label,kind in (("champion","SegmentChampion"),("offset_linear","OffsetLinear"),("gradient_residual","GradientResidual")):
        assert node[label].kind==("__main__",kind)
    state = node["champion"].state
    assert set(state)=={"fields","levels","groups","base_n","root"}
    fields = manifest["schemas"][track][schema]
    assert fields==state["fields"] and state["levels"]==[fields[:j+1] for j in range(len(fields))]
    weight = manifest["configuration"]["shrinkage_games"]
    cutoff = manifest["configuration"]["minimum_leaf_games"]
    assert weight==100 and cutoff==50
    stock = state["groups"]
    assert set(stock)==set(range(1,len(fields)+1))
    index = {(int(r["level"]),r["segment"]):r for r in records}
    if len(index)!=len(records):
        raise ValueError("duplicate registry entry")
    maximum = 0.
    ledger = []
    for level,items in sorted(stock.items()):
        assert sum(d["n"] for d in items.values())==state["base_n"]
        for key,x in sorted(items.items()):
            assert len(key)==level and 0<=x["wins"]<=x["n"] and 1<=x["years"]<=4
            r = index.pop((level," | ".join(key)))
            assert (r["track"],int(r["schema"]),r["fields"])==(track,schema,"+".join(fields[:level]))
            assert (int(r["oos_training_games"]),int(r["oos_training_seasons"]))==(x["n"],x["years"])
            assert int(r["backoff_if_n_below"])==cutoff and "no Tier A/B promotion" in r["production_status"]
            gap = abs(float(r["probability_residual_shift"])-x["shift"])
            assert float(r["probability_residual_shift"])==float(format(x["shift"],".10g"))
            maximum = max(maximum,gap)
            parent = state["root"] if level==1 else stock[level-1][key[:-1]]["shift"]
            check = (x["n"]*x["raw_residual"]+weight*parent)/(x["n"]+weight)
            assert abs(check-x["shift"])<1e-14
            if level<len(fields):
                children = [c for k,c in stock[level+1].items() if k[:-1]==key]
                for field in ("n","wins"):
                    assert sum(c[field] for c in children)==x[field]
                assert abs(sum(c["n"]*c["raw_residual"] for c in children)/x["n"]-x["raw_residual"])<1e-13
            ledger.append(dict(track=track,schema=schema,level=level,segment=r["segment"],n=x["n"],years=x["years"],
                               below_threshold=int(x["n"]<cutoff),csv_shift_abs_error=gap,
                               shrinkage_abs_error=abs(check-x["shift"])))
    assert not index
    total = sum(v["n"]*v["raw_residual"] for v in stock[1].values())
    assert abs(total/(state["base_n"]+weight)-state["root"])<1e-13
    return dict(track=track,schema=schema,fields="+".join(fields),fit_games=state["base_n"],
                entries=len(ledger),below_threshold=sum(r["below_threshold"] for r in ledger),
                max_csv_abs_error=maximum,role="HISTORICAL_RESEARCH_ONLY"),ledger


def audit(downloads):
    if not __debug__:
        raise RuntimeError("assertions required")
    blobs = []
    for name,expected in (("NHL_MODEL_CURRENT_AUTHORITATIVE.zip",source.AUTHORITY),
                          ("NHL_SEGMENT_CHAMPION_CHALLENGER_PACKAGE.zip",source.SEGMENTS)):
        path = downloads/name
        pin(path.read_bytes(),expected)
        with ZipFile(path) as z:
            inventory = json.loads(pin(z.read(source.PACKAGE),source.MEMBERS[source.PACKAGE]))["files"]
            blob = pin(z.read(NAME),MODEL)
            entry, = [r for r in inventory if r["path"]==NAME]
            assert entry["bytes"]==len(blob)==604960 and entry["sha256"]==MODEL
            blobs.append(blob)
            model = json.loads(pin(z.read(source.MODEL),source.MEMBERS[source.MODEL]))
            rows = read_csv(pin(z.read(source.REGISTRY),source.MEMBERS[source.REGISTRY]))
            for attr,member in (("master_sha256","outputs/nhl_rebuild_2025/NHL_DB_CLEAN_REBUILT_2025.csv"),
                                ("raw_sha256","nhl_validation/data/raw/modern_nhl_schedule.json"),
                                ("script_sha256",source.SCRIPT)):
                assert model[attr]==digest(z.read(member))
    assert blobs[0]==blobs[1]
    obj,strings,ops = inspect(blobs[0])
    assert (len(strings),ops)==(336,50618)
    assert set(obj)=={"manifest","base_models","track_models"} and obj["manifest"]==model
    assert set(obj["base_models"])==set(range(2021,2026))
    assert model["market_2024_independent_validation_games"]==0
    assert model["all_recommended_kelly_zero"] and model["no_2025_adaptive_selection"]
    assert len(rows)==156 and len(obj["track_models"])==6
    assert set(obj["track_models"])==set(model["selected_schemas"])=={r["track"] for r in rows}
    summaries,details = [],[]
    for track,item in sorted(obj["track_models"].items()):
        summary,entries = groups(track,item,model,[r for r in rows if r["track"]==track])
        summaries.append(summary)
        details.extend(entries)
    marks = []
    for tag in ("pl_early_composite","ou_late_over_consensus","segment_router","v0.1","v0_1","net10"):
        marks.append(dict(tag=tag,text_literals=len(strings),matching_literals=sum(tag in s.lower() for s in strings),
                          byte_occurrences=blobs[0].lower().count(tag.encode())))
    return dict(tracks=render(summaries),groups=render(details),markers=render(marks))


if __name__=="__main__":
    for name,data in audit(Path(sys.argv[1])).items():
        if "--save" in sys.argv:
            write_once("champion_binary_"+name,data)
        else:
            print(name,digest(data.encode()))
