"""Additional descriptive checks after DEC-OU-03. No fitting or new selection."""
import json
import math
import subprocess
import sys
from statistics import mean
from december_three import study,s,summarize,SHORT,sha256

REF = "d8243977939c8a58c8b875f738c90d4968343882"
FILE = "docs/research/results/2026-12-29-nhl-plan-a-individual-06ct-week8-exact-six-push-resolution-1233ct.json"


def conditional(over,push,under,y):
    assert abs(over+under+push-1)<1e-9 and min(over,push,under)>=0 and y in ("Push","Over","Under")
    if y=="Push":
        return None
    assert push<1
    p = over/(over+under)
    obs = int(y=="Over")
    prob = (p if obs else 1-p)
    return (p-obs)**2,-math.log(prob) if prob else math.inf


def diagnostic(rows):
    raw = subprocess.check_output(["git","show",REF+":"+FILE])
    assert sha256(raw).hexdigest()=="d1c541a39453529c8ddbfd401a12c693c5706e9cb356fb758a6cbe6671872890"
    previous = json.loads(raw)["findings"]["per_game"]
    sample = [r for r in rows if r["line"]==6 and r["evidence"]=="SQLite native"]
    assert len(sample)==len(previous)==13
    output = []
    for m,ref in zip(SHORT,("d0","w8","v15")):
        errors,losses = [],[]
        for r in sample:
            prior, = [p for p in previous if p["id"]==r["game_id"]]
            assert prior["date"]==r["date"] and prior["push"]==(r["outcome"]=="Push")
            errors.append(abs(prior[ref]-r[m+"_push_sq"]))
            v = conditional(*(r[m+"_"+k] for k in ("over","push","under")),r["outcome"])
            if v is not None:
                losses.append(v)
        assert max(errors)<1e-8 and len(losses)==12
        output.append(dict(model=m,contracts=13,decisions=12,push_brier=mean(r[m+"_push_sq"] for r in sample),
                           max_abs_difference=max(errors),direction_brier=mean(x for x,y in losses),
                           direction_log=mean(y for x,y in losses)))
    return output


def influence(rows):
    for key in [r["game_id"] for r in rows]+["all sevens"]:
        sample = [r for r in rows if (r["line"]!=7 if key=="all sevens" else r["game_id"]!=key)]
        for row in summarize(key,sample):
            yield {k:row[k] for k in ("group","n","model","ranked_delta","full_delta","log_delta")}


if __name__=="__main__":
    if not __debug__:
        raise RuntimeError("Assertions required")
    rows,_ = study()
    resolution = diagnostic(rows)
    print(resolution)
    omitted = list(influence(rows))
    print([r for r in omitted if r["group"] in ("2026020529","all sevens")])
    if "--save" in sys.argv:
        s.write_once("december_three_six",s.csv_report(resolution))
        s.write_once("december_three_omit",s.csv_report(omitted))
