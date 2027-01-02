"""Independent ledger checks for the matched Bovada price comparison."""
import csv
import math
from pathlib import Path
import alternate_bovada_editions as alt
from count_forward import HERE


def read(name):
    with (HERE/("postseason_market_"+name+".csv")).open(encoding="utf8") as f:
        return list(csv.DictReader(f))


def rate(x):
    a = 100 if x=="EVEN" else int(x)
    return 1/(1+(a/100 if a>0 else 100/-a))


def verify(root):
    if not __debug__:
        raise RuntimeError("Assertions required")
    for name,body in alt.ledgers(root):
        assert (HERE/name).read_text(encoding="utf8")==body
    coverage = read("coverage")
    ref = {(r["game_id"],r["market"]):r for r in coverage if r["reason"]=="RESEARCH_ONLY"}
    assert len(coverage)==654 and len(ref)==298
    rows = read("matched")
    assert len(rows)==298 and set(ref)=={(r["game_id"],r["market"]) for r in rows}
    for r in rows:
        q = ref[r["game_id"],r["market"]]
        a,b = rate(q["american"]),rate(q["other_american"])
        assert abs(float(r["market_probability"])-a/(a+b))<1e-12
        assert r["group"]==q["group"] and r["issuance"]=="UNVERIFIED"
    fields = dict(all="all_training",regular="regular_training",market="market_probability")
    tests = read("tests")
    assert len(tests)==18
    for t in tests:
        vals = []
        for r in rows:
            if (r["year"],r["market"])!=(t["year"],t["market"]):
                continue
            def bs(key):
                return (float(r[fields[key]])-int(r["event_observed"]))**2
            vals.append((r["group"],bs(t["left"])-bs(t["right"])))
        groups = {v[0] for v in vals}
        assert len(vals)==int(t["n"]) and len(groups)==int(t["groups"])<12
        assert not any(t[k] for k in ("low","high","p_raw","holm"))
        assert abs(math.fsum(v for _,v in vals)/len(vals)-float(t["brier_change"]))<2e-12
        omit = []
        for k in groups:
            d = [x for j,x in vals if j!=k]
            omit.append(math.fsum(d)/len(d))
        assert abs(min(omit)-float(t["omit_min"]))<2e-12
        assert abs(max(omit)-float(t["omit_max"]))<2e-12
    print("matched",len(ref),"sensitivity",len(tests))
    print("dates/responses",len({r["date"] for r in ref.values()}),len({r["response_sha256"] for r in ref.values()}))


if __name__=="__main__":
    verify(Path.home()/"Documents/ChatGPT/Gambling/outputs")
