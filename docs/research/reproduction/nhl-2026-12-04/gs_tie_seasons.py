"""Season-forward grouped and pooled Grand Salami three-way log scores."""
from pathlib import Path

import gs_window as w
import gs_v13_tie as tie
from gs_v13_margin import HERE, local, records
from gs_v13_tie import table, write_once

PLAN = "fa8bf1372c39bae74f23b0d208a6a3ea2a0b1195c65923f96d8a3dcb731e77b1"
DATES = "18bcec5e7bdece3a1303b0fa33472e87761b214d9053273fc03d78cc12b7aff5"
FITS = "488631290186e45db0dcf2905400a58e806d8d9c31b9587cdd5018879c9541c7"
REFERENCE = {
    "": "d20358f2bf0d5b6f74bf60ba1397241632eb8c3daf6d72ac4e4e2d77d7902d7d",
    "_weeks": "3adf27b7372db3e0e87516470d0d162f4995b18159078569b79a65416ceb5cc6",
    "_days": "57a0b6ac919d0413c19b2e467a180671d7f7259691f8c75b19def11e9e4a454c",
}


def score_day(group, model, ref):
    day, = {r["date"] for r in group}
    assert day == ref["date"] and len(group) == int(ref["games"])
    assert ref["training_end"] < day and ref["mode"] == "stored"
    assert all(r["role"] == ref["source_role"] for r in group)
    actual = sum(r["margin"] for r in group)
    assert actual == int(ref["margin"])
    d = w.date.fromisoformat(day)
    assert str(d-w.timedelta(days=d.weekday())) == ref["week"]
    row = dict(date=day, week=ref["week"], games=len(group), margin=actual)
    for src in tie.SOURCES:
        scores, tails = w.yr.predict(group, actual, *model[:3], src == "v13")
        if src == "v13":
            for k in w.yr.METRICS:
                value = "" if scores[k] is None else format(scores[k], ".10g")
                assert ref["two_"+k] == value
            for h, p in zip(w.yr.h.LINES, tails, strict=True):
                assert ref["two_"+str(h)] == format(p, ".10g")
        row.update({src+"_"+k: scores[k] for k in ("home", "tie", "away", "decisive_log")})
    return tie.detail(row)


def aggregate(days):
    summary = tie.summarize(days)
    cuts = [tie.summarize(days, week) for week in sorted({r["week"] for r in days})]
    for k in ("dates", "games", "ties", "singles", "decisive"):
        assert sum(summary[k]-r[k] for r in cuts) == summary[k]
    for k in ("observed_tie", *(m+"_gap" for m in tie.METRICS), "v13_tie_probability", "pooled_tie_probability"):
        values = [r[k] for r in cuts]
        summary[k+"_min"], summary[k+"_max"] = min(values), max(values)
    return [summary], cuts, days


def run_season(data, target, fit, refs):
    year = str(target)
    train, slates = w.partition(data, target, "stored")
    cutoff = max(r["date"] for r in train)
    assert fit["target"] == year and fit["long"] == w.VERSION and fit["mode"] == "stored"
    assert len(train) == int(fit["two_games"]) and cutoff == fit["cutoff"]
    model = w.two_year(train, target)
    assert tuple(map(int, fit["two_bins"].split())) == model[3]
    if target == 2025:
        for a, b in zip(model[:2], w.v.fit(train), strict=True):
            w.np.testing.assert_array_equal(a, b)
    days, skip = [], set()
    for day, group in sorted(slates.items()):
        if w.yr.verify_day(group, year, cutoff):
            skip.add(day)
            continue
        ref = refs.pop((year, day))
        assert ref["training_end"] == cutoff
        days.append(score_day(group, model, ref))
    assert skip == w.EXCLUSIONS[year] == set(fit["excluded"].split())
    results = aggregate(days)
    row = results[0][0]
    assert (row["dates"], row["games"]) == w.TARGETS[target]
    assert row["weeks"] == 28 and row["ties"] == int(fit["ties"])
    return results


def label(rows, fit):
    return [dict(year=fit["target"], model=w.VERSION, cutoff=fit["cutoff"],
                 **{k.replace("v13_", "grouped_"): val
                    for k, val in r.items()}) for r in rows]


def reports(home):
    local(HERE/"../../decisions/2026-12-31-nhl-gs-v13-tie-results.md", PLAN)
    fits = {r["target"]: r for r in records(local(HERE/"gs_window_fits.csv", FITS)) if r["mode"] == "stored"}
    refs = {(r["year"], r["date"]): r for r in records(local(HERE/"gs_window_dates.csv", DATES))
            if r["mode"] == "stored"}
    assert len(refs) == 536 and len(fits) == 3
    extra = records(local(HERE/"earlier_ml_derived.csv", w.g.PRIOR["earlier_ml_derived"]))
    data, _, _ = w.g.games(home, extra)
    out = {key: [] for key in REFERENCE}
    with w.threadpool_limits(limits=1):
        for target in sorted(w.TARGETS):
            fit = fits[str(target)]
            result = run_season(data, target, fit, refs)
            for suffix, rows in zip(out, result, strict=True):
                if target == 2025:
                    assert table(rows).encode() == local(HERE/("gs_v13_tie"+suffix+".csv"), REFERENCE[suffix])
                out[suffix].extend(label(rows, fit))
    assert not refs
    return {"gs_tie_seasons"+key: table(rows) for key, rows in out.items()}


if __name__ == "__main__":
    import sys
    if not __debug__:
        raise RuntimeError("Assertions required")
    assert sys.argv[1:] in ([], ["--save"])
    for name, body in reports(Path.home()).items():
        print(name, len(body.splitlines())-1)
        if sys.argv[1:]:
            write_once(name, body)
