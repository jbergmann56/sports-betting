"""Reproduce the original V14 Grand Salami totals authority for research.

Keep the historical residual-CDF method unchanged, including its push
semantics. It is not a certified settlement distribution for all line
lattices. No automatic replacement of V11 or wagering authorization.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import io
import json
import math
import zipfile
from datetime import date
from pathlib import Path

PACKAGE_SHA = "535487cda369273e0367500c50be8434372782e62b3c01318009b1e2a7d85147"
MEMBERS = {
    "NHL_MODEL_AUTHORITY_V14.json": "4db1e217587d762df9f4c11bf7d26e10f225f0555e3f703c9d3e4a8923eacb24",
    "NHL_GRAND_SALAMI_DAILY_HISTORY_V1.csv": "bbb0a6944bae7c4993079d842c3d28732ff9e9e5ccec6ccfc68c1d67f99eae4e",
    "NHL_GRAND_SALAMI_BUCKET_STATS_V1.csv": "59d7321a37297ea1f4fea27c9acc8fe2979bdd4ad9e84f6d803fab202b126f6a",
}
BUCKETS = ("1-3", "4-6", "7-9", "10-12", "13+")
TOL = 1e-12


def sha(b):
    return hashlib.sha256(b).hexdigest()


def bucket(n):
    if type(n) is not int or n <= 0:
        raise ValueError("positive integer slate size required")
    return BUCKETS[min((n-1)//3, 4)]


def read_csv(raw):
    return list(csv.DictReader(io.StringIO(raw.decode("utf-8-sig"))))


def history(rows):
    """Only regular-season dates in the original frozen ledger are eligible."""
    selected = []
    seen = set()
    for r in rows:
        if r["phase"] != "regular":
            continue
        day = date.fromisoformat(r["date"])
        n = int(r["games"])
        w = float(r["mean_market_weight"])
        residual = float(r["daily_residual"])
        if (day in seen or not math.isfinite(w) or not 0 < w <= 1
                or not math.isfinite(residual) or residual*2 != round(residual*2)
                or residual != float(r["actual_goals"])-float(r["sum_individual_totals"])
                or r["slate_bucket"] != bucket(n)):
            raise ValueError("invalid or duplicate regular-season history")
        seen.add(day)
        selected.append((day,n,w,residual))
    if not selected:
        raise ValueError("no regular-season history")
    return selected


def probabilities(rows, delta):
    total = sum(w for _,_,w,_ in rows)
    if not total:
        raise ValueError("empty probability sample")
    return tuple(sum(w for _,_,w,r in rows if comparison(r,delta))/total
                 for comparison in (lambda r,d:r>d,lambda r,d:r<d,lambda r,d:r==d))


def evaluate(rows, n, sum_lines, grand_line):
    """Exact archived method, NOT a corrected half-line settlement PMF."""
    if not all(math.isfinite(v) and v>0 and v*2==round(v*2) for v in (sum_lines,grand_line)):
        raise ValueError("positive half-integer lines required")
    b = bucket(n)
    subset = [r for r in rows if bucket(r[1])==b]
    if not subset:
        raise ValueError("no frozen bucket evidence")
    delta = grand_line-sum_lines
    alpha = len(subset)/(len(subset)+50)
    pooled = probabilities(rows,delta)
    within = probabilities(subset,delta)
    over,under,push = (alpha*p+(1-alpha)*q for p,q in zip(within,pooled))
    return {
        "authority":"NHL-GS-DAY0-AUTH-V1-2026-10-12",
        "status":"ORIGINAL_METHOD_REPLAY_RESEARCH_ONLY",
        "n_days":len(rows),"bucket":b,"bucket_days":len(subset),
        "alpha":alpha,"delta":delta,"p_over":over,"p_under":under,"p_push":push,
        "half_line_push_inconsistent":grand_line%1!=0 and push>0,
        "settlement_distribution_certified":False,"authorized_stake_usd":0,
        "adjusted_kelly":None,
    }


def verify_bucket(rows, expected):
    for ref in expected:
        s = [r for r in rows if bucket(r[1])==ref["slate_bucket"]]
        w = sum(r[2] for r in s)
        mu = sum(r[2]*r[3] for r in s)/w
        sd = math.sqrt(sum(r[2]*(r[3]-mu)**2 for r in s)/w)
        p = probabilities(s,0)
        if len(s)!=int(ref["days"]):
            raise ValueError("bucket count mismatch")
        for key,v in zip(("effective_days","weighted_mean_residual","weighted_sd_residual",
                          "p_over_sumline","p_under_sumline","p_push_sumline"),(w,mu,sd,*p)):
            if abs(v-float(ref[key]))>TOL:
                raise ValueError("bucket statistic mismatch: "+key)
    if {r["slate_bucket"] for r in expected}!=set(BUCKETS) or len(expected)!=5:
        raise ValueError("bucket coverage mismatch")


def load_verified(package):
    raw=Path(package).read_bytes()
    if sha(raw)!=PACKAGE_SHA:
        raise ValueError("V14 source archive digest mismatch")
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        if len(z.namelist())!=8 or len(set(z.namelist()))!=8:
            raise ValueError("unexpected original package layout")
        contents={k:z.read(k) for k in MEMBERS}
    for k,v in contents.items():
        if sha(v)!=MEMBERS[k]:
            raise ValueError("V14 member digest mismatch: "+k)
    authority=json.loads(contents["NHL_MODEL_AUTHORITY_V14.json"])
    raw_rows=read_csv(contents["NHL_GRAND_SALAMI_DAILY_HISTORY_V1.csv"])
    rows=history(raw_rows)
    if len(raw_rows)!=1077 or len(rows)!=850 or sum(r[1] for r in rows)!=6112:
        raise ValueError("frozen sample coverage mismatch")
    verify_bucket(rows,read_csv(contents["NHL_GRAND_SALAMI_BUCKET_STATS_V1.csv"]))
    ref=authority["oct10_2026_example"]
    actual=evaluate(rows,ref["games"],ref["sum_individual_totals"],ref["grand_salami_line"])
    if any(abs(actual[k]-ref[k])>TOL for k in ("p_over","p_under","p_push")):
        raise ValueError("original October 10 checkpoint mismatch")
    return rows,actual


def main(argv=None):
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--package",type=Path,required=True)
    a=p.parse_args(argv)
    rows,checkpoint=load_verified(a.package)
    print(json.dumps({"source_sha256":PACKAGE_SHA,"daily_history_rows":1077,
                     "regular_season_days":len(rows),"regular_season_games":sum(r[1] for r in rows),
                     "bucket_statistics":"MATCH","checkpoint":checkpoint},indent=2))
    return 0


if __name__=="__main__":
    raise SystemExit(main())
