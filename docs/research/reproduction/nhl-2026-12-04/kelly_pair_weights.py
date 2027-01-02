"""Sensitivity of historical cross-game products to pair counts and playoffs."""
from math import fsum

from kelly_cross_game import HERE, SOURCES, evaluate, local, prepare, table

PLAN = "ec215104c173a49dfc3c54620417f5f92005593f4f7479f2cdb9618febd9ca18"
PRIOR = ("f7db023744810b1d318af648ae1867c9a654472fbc7daa6fb55ef7017547c787",
         "554007a8226d346a17ddcd3e089437692c5732b6859411f2ffc7c02cacc9e467",
         "1afcb6c2ebeb9d506684fea69da49adecf8dde120f0e268cb7d1241f4bdc88ed")


def weigh(games, scope, omitted=""):
    if scope not in ("all", "regular") or any(g["phase"] not in ("R", "P") for g in games):
        raise ValueError("Unknown phase or scope")
    row, days = evaluate([g for g in games if scope == "all" or g["phase"] == "R"], omitted)
    active = [d for d in days if d["pairs"]]
    top = sorted(active, key=lambda d: (-d["pairs"], d["date"]))[:2]
    row.update(scope=scope, busiest="|".join(d["date"] for d in top),
               top_pairs=sum(d["pairs"] for d in top))
    row["top_share"] = row["top_pairs"]/row["pairs"]
    for d in days:
        d.update(scope=scope, date_weight=int(bool(d["pairs"]))/row["dates"],
                 pair_weight=d["pairs"]/row["pairs"])
    for source in SOURCES:
        for kind in ("raw", "centered"):
            z = source+"_"+kind
            row[z+"_pair"] = fsum(d["pair_weight"]*d[z] for d in active)
            for d in days:
                d[z+"_shift"] = (d["pair_weight"]-d["date_weight"])*d[z] if d["pairs"] else 0
            delta = fsum(d[z+"_shift"] for d in days)
            assert abs(row[z+"_pair"]-row[z+"_date"]-delta) < 1e-12
    return row, days


def reconcile(full, regular, days):
    for source in SOURCES:
        z = source+"_raw"
        for mode in ("date", "pair"):
            key = z+"_"+mode
            for d in days:
                d[key+"_playoff"] = (d[z]-regular[key])*d[mode+"_weight"] if (
                    d["phase"] == "P" and d["pairs"]) else 0
            delta = fsum(d[key+"_playoff"] for d in days)
            assert abs(full[key]-regular[key]-delta) < 1e-12


def reports(root):
    if not __debug__:
        raise RuntimeError("Assertions required")
    local(HERE/"../../decisions/2027-01-01-nhl-kelly-cross-game.md", PLAN)
    games = prepare(root)
    prior, ledger, omissions = [], [], []
    totals, dates, cuts = [], [], []
    for season in ("2023-24", "2024-25"):
        cohort = [g for g in games if g["season"] == season]
        row, days = evaluate(cohort)
        prior.append(row)
        ledger.extend(days)
        full, daily = weigh(cohort, "all")
        regular, subset = weigh(cohort, "regular")
        reconcile(full, regular, daily)
        for d in subset:
            d.update({k: "" for k in daily[0] if k.endswith("_playoff")})
        totals.extend([full, regular])
        dates.extend(daily+subset)
        for scope in ("all", "regular"):
            for group in sorted({g["component"] for g in cohort if scope == "all" or g["phase"] == "R"}):
                if scope == "all":
                    omissions.append(evaluate(cohort, group)[0])
                cuts.append(weigh(cohort, scope, group)[0])
    for suffix, rows, digest in zip(("", "_days", "_cuts"), (prior, ledger, omissions), PRIOR):
        assert table(rows).encode() == local(HERE/("kelly_cross_game"+suffix+".csv"), digest)
    assert (len(totals), len(dates), len(cuts)) == (4, 34, 31)
    return {"kelly_pair_weights": table(totals), "kelly_pair_weights_days": table(dates),
            "kelly_pair_weights_cuts": table(cuts)}
