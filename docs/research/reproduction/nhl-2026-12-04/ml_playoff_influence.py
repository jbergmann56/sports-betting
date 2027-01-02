"""Playoff influence on historical matched-date home moneyline score gaps."""
from ml_matched_starts import HERE, METRICS, local, reports as replay, summarize, table
from ml_start_groups import records

PLAN = "9a9c062073b3f62d523aff6389a8879a11c9e3b27a4536d4a4135fe715fa487c"
PINS = {
    "ml_matched_starts": "0bed8e55a88dbc0ad011e20479883e22a3aa154738f8e82bcdb6baf56e3e18e6",
    "ml_matched_starts_days": "4d1064475e05149e459c0336446a698c625cb20e0b6d0f03257fec30b2be5d83",
    "ml_matched_starts_cuts": "ab35bdd68f27cd662af335d372039cb1889818bbf9361630388b68af66d0ac25",
}


def numeric(row):
    if row["status"] != "MATCHED" or row["phase"] not in ("R", "P"):
        raise ValueError("Expected a matched regular or playoff date")
    out = dict(row)
    for group in ("first", "later"):
        key = group+"_n"
        out[key] = int(row[key])
        if out[key] <= 0:
            raise ValueError("Both groups must have verified prices")
    for metric in METRICS:
        for group in ("first", "later", "gap"):
            key = group+"_"+metric
            out[key] = float(row[key])
        assert abs(out["first_"+metric]-out["later_"+metric]-out["gap_"+metric]) < 1e-12
    return out


def decompose(days):
    if {r["phase"] for r in days} != {"R", "P"}:
        raise ValueError("Require both phases")
    regular = [r for r in days if r["phase"] == "R"]
    playoffs = [r for r in days if r["phase"] == "P"]
    all_dates = summarize(days)
    reg, post = summarize(regular), summarize(playoffs)
    for field in ("dates", "first_n", "later_n", "playoffs"):
        assert reg[field]+post[field] == all_dates[field]
    for m in METRICS:
        for r in (reg, post):
            r["contribution_"+m] = r["gap_"+m]*r["dates"]/len(days)
        total = reg["contribution_"+m]+post["contribution_"+m]
        assert abs(total-all_dates["gap_"+m]) < 1e-12
        reg["full_gap_"+m] = post["full_gap_"+m] = total
    cuts = [summarize(regular, "week", w) for w in sorted({r["week"] for r in regular})]
    assert all(r["playoffs"] == 0 and r["dates"] < reg["dates"] for r in cuts)
    return all_dates, [dict(phase="R", **reg), dict(phase="P", **post)], cuts


def reports(root):
    if not __debug__:
        raise RuntimeError("Assertions required")
    local(HERE/"../../decisions/2027-01-01-nhl-ml-matched-starts.md", PLAN)
    previous = replay(root)
    frozen = {}
    for name, digest in PINS.items():
        data = local(HERE/(name+".csv"), digest)
        assert data == previous[name].encode()
        frozen[name] = records(data)
    daily = [numeric(r) for r in frozen["ml_matched_starts_days"] if r["status"] == "MATCHED"]
    assert len(daily) == 57
    phases, weeks = [], []
    for ref in frozen["ml_matched_starts"]:
        days = [r for r in daily if (r["season"], r["model"]) == (ref["season"], ref["model"])]
        full, parts, cuts = decompose(days)
        assert {k: str(v) for k, v in full.items()} == ref
        assert parts[1]["dates"] == 2
        phases.extend(parts)
        weeks.extend(cuts)
    assert len(phases) == 12 and len(weeks) == 33
    return {"ml_playoff_influence": table(phases), "ml_playoff_influence_weeks": table(weeks)}
