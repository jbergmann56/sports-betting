"""Historical V13 Grand Salami log score split. No price or settlement inference."""
from math import fsum, log
from pathlib import Path
import sys

import gs_v13_margin as v
from gs_v13_crosscheck import check
from november_linkage import write_once
from ml_rank_coverage import table

PLAN = "a467d3722ac27cd01569ba59ea5a6616f2f6d7e99251f2e4cb5cd23444f944f2"
PINS = {
    "games": "d5632cf9cdcc2064a538053446f5610ae91d8b6d24e93917c83d62636d12a3f7",
    "dates": "d9f9a85386de54bf7a6cf03b546e897fbcce63e005ec6ad73eb3ad6d4039a321",
    "tests": "cb70c8ec1de09f9009e8e4444b67619ab19e4d1ff7af86520b0dc9a6ccfa002f",
}
SOURCES = ("v13", "pooled")
METRICS = ("tie_probability", "tie_brier", "tie_log", "conditional_log", "winner_term", "three_log")


def split(home, tie, away, margin, games):
    assert games >= 1 and all(0 <= x <= 1 for x in (home, tie, away))
    assert abs(fsum((home, tie, away))-1) < 1e-12
    if games == 1:
        assert tie == 0
    observed = tie if margin == 0 else home if margin > 0 else away
    if not observed:
        raise ValueError("ZERO_OBSERVED_PROBABILITY")
    binary = -log(tie if margin == 0 else home+away)
    conditional = None if margin == 0 else -log(observed/(home+away))
    contribution = 0.0 if conditional is None else conditional
    assert abs(-log(observed)-binary-contribution) < 1e-12
    return dict(tie_probability=tie, tie_brier=(tie-int(margin == 0))**2, tie_log=binary,
                conditional_log=conditional, winner_term=contribution, three_log=-log(observed))


def detail(r):
    row = {k: r[k] for k in ("date", "week", "games", "margin")}
    for source in SOURCES:
        prefix = source+"_"
        try:
            terms = split(*(float(r[prefix+k]) for k in ("home", "tie", "away")), r["margin"], r["games"])
        except ValueError as err:
            raise ValueError(f"{r['date']} {source} {err}") from err
        if r["margin"]:
            assert abs(terms["conditional_log"]-r[prefix+"decisive_log"]) < 1e-12
        else:
            assert r[prefix+"decisive_log"] is None
        row.update({prefix+k: val for k, val in terms.items()})
    return row


def summarize(rows, omit=""):
    keep = [r for r in rows if r["week"] != omit]
    n = len(keep)
    assert n == len({r["date"] for r in keep}) and n > 0
    ties = sum(r["margin"] == 0 for r in keep)
    assert n > ties
    out = dict(omitted=omit, dates=n, games=sum(r["games"] for r in keep),
               weeks=len({r["week"] for r in keep}), singles=sum(r["games"] == 1 for r in keep),
               ties=ties, decisive=n-ties, observed_tie=ties/n)
    for k in METRICS:
        for source in SOURCES:
            name = source+"_"+k
            vals = [r[name] for r in keep if r[name] is not None]
            assert len(vals) == (n-ties if k == "conditional_log" else n)
            out[name] = fsum(vals)/len(vals)
        out[k+"_gap"] = out["v13_"+k]-out["pooled_"+k]
    assert abs(out["three_log_gap"]-out["tie_log_gap"]-out["winner_term_gap"]) < 1e-12
    assert abs(out["winner_term_gap"]-out["conditional_log_gap"]*(n-ties)/n) < 1e-12
    return out


def reports(root):
    v.local(v.HERE/"../../decisions/2026-12-31-nhl-ml-slate-size-results.md", PLAN)
    ledger = v.load(Path.home()/"Downloads", root/"NHL_RESEARCH_20261205_RECOVERED")
    dates, tests = v.evaluate(ledger)
    check(ledger, dates, tests)
    for name, rows in (("games", ledger), ("dates", dates), ("tests", tests)):
        assert v.csv_report(rows).encode() == v.local(v.HERE/("gs_v13_"+name+".csv"), PINS[name])
    days = [detail(r) for r in dates]
    summary = summarize(days)
    assert tuple(summary[k] for k in ("dates", "games", "weeks", "singles", "ties")) == (178,1312,28,9,9)
    saved, = [r for r in tests if r["metric"] == "decisive_log"]
    assert saved["n"] == summary["decisive"]
    for source in SOURCES:
        assert abs(saved[source]-summary[source+"_conditional_log"]) < 1e-12
    cuts = [summarize(days, w) for w in sorted({r["week"] for r in days})]
    for k in ("dates", "games", "ties", "singles", "decisive"):
        assert sum(summary[k]-r[k] for r in cuts) == summary[k]
    for k in ("observed_tie", *(m+"_gap" for m in METRICS), "v13_tie_probability", "pooled_tie_probability"):
        values = [r[k] for r in cuts]
        summary[k+"_min"], summary[k+"_max"] = min(values), max(values)
    return {"gs_v13_tie": table([summary]), "gs_v13_tie_weeks": table(cuts),
            "gs_v13_tie_days": table(days)}


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Assertions required")
    assert len(sys.argv) == 2 or (len(sys.argv) == 3 and sys.argv[2] == "--save")
    for name, body in reports(Path(sys.argv[1])).items():
        print(name, len(body.splitlines())-1)
        if len(sys.argv) == 3:
            write_once(name, body)
