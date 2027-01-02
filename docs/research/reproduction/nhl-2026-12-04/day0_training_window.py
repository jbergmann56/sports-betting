"""Compare the two historical Day-0 training windows, with game and quote held fixed."""
import io
from collections import defaultdict
from zipfile import ZipFile

import day0_forward as f
from day0_price_lineage import checked

PREFIX = "nhl_rebuild/day0_recovered/"
ORIGINAL = PREFIX + "original/NHL_DAY0_THREE_MARKET_2026_10_25/"
PINS = {
    "run_day0.py": "9e5c5db566f7609a12c35bcfedea211e43e9b4c5bc0811d9cc5d3ab3d7c6d18a",
    "OBSERVED_PRICE_ALL_CONTROLS.csv": "38c6989b8aca4416ec623901fc84747f54dc1d0b7c98b60bb3ce79e02da2ab8a",
    "ROLLING_TRAINED_SEGMENTS.csv": "cabd0d106ee5c4a60d9269d1cf9428a740287803a85d71bcf1deefea6cf8db19",
    "CHRONOLOGICAL_DAY0_PREDICTIONS.csv": "e5e7c5bed95011d11b4b08cfbbf4a64a6ba53d89db8acaaa7d685cce5d87a8d8",
}


def same_formula(short, long):
    cutoff = "save('ROLLING_TRAINED_SEGMENTS.csv',fits);save('CHRONOLOGICAL_DAY0_PREDICTIONS.csv',preds)"
    for body in (short, long):
        assert body.count(cutoff) == 1 and "\nK=200\n" in body.split(cutoff)[0]
    expanded = short.split(cutoff)[0].replace("y not in (2023,2024,2025)", "y not in (2021,2022,2023,2024,2025)")
    expanded = expanded.replace("testyear in (2024,2025)", "testyear in (2023,2024,2025)")
    assert expanded == long.split(cutoff)[0]


def original(downloads):
    f.local(f.HERE.parents[1] / "decisions/2026-12-29-nhl-day0-training-window-protocol.md",
            "d28fcf5a4013359682c6d2ac44ee4fb8700a0e1877f7b20b9aecc8a4947d268d")
    with ZipFile(downloads / "NHL_FOUR_MODEL_BENCHMARK_PACKAGE_2026-11-17.zip") as z:
        body = z.read("NHL_EXTERNAL_BASELINES_2026-11-17/inputs/nhl_models/"
                      "NHL_DAY0_PRODUCTION_ROLLOUT_OCT27_2026_10_26.zip")
    with ZipFile(io.BytesIO(body)) as z:
        data = {name: checked(z.read(ORIGINAL + name), digest) for name, digest in PINS.items()}
        script = checked(z.read(PREFIX + "expanded/run_day0_expanded.py"), f.PINS["run_day0_expanded.py"])
    same_formula(data["run_day0.py"].decode(), script.decode())
    return tuple(f.records(data[k]) for k in PINS if k.endswith(".csv"))


def match(rows, common):
    a = {f.key(r): r for r in rows}
    b = {f.key(r): r for r in common}
    assert len(a) == len(rows) == len(b) == len(common) and a.keys() == b.keys()
    for k, row in a.items():
        for field in ("year", "date", "week", "early", "away", "home", "segment", "odds",
                      "p_market", "outcome", "push", "book_source"):
            assert row[field] == b[k][field], (k, field)
    return a


def contribution(short, full, year):
    sn, sr, sd, sp, tests = f.fold(short, year)
    ln, lr, ld, lp, full_tests = f.fold(full, year)
    assert [f.key(r) for r in tests] == [f.key(r) for r in full_tests]
    extra = [r for r in full if int(r["year"]) < 2023 and not int(r["push"])]
    assert ln == sn + len(extra)
    total = sum(float(r["outcome"]) - float(r["p_market"]) for r in extra)
    retained = sd * (sn + 200) / (ln + 200)
    added = total / (ln + 200)
    assert abs(retained + added - ld) < 1e-12
    stats = dict(short_n=sn, added_n=len(extra), expanded_n=ln, short_mean=sr,
                 added_mean=total / len(extra) if extra else None, expanded_mean=lr,
                 short_weight=sn / (sn + 200), expanded_weight=ln / (ln + 200),
                 short_offset=sd, retained_offset=retained, added_offset=added, expanded_offset=ld,
                 offset_change=ld-sd, short_push=sp, expanded_push=lp, verified_sides=len(tests))
    return stats, tests


def recheck(short_tables, full_tables, sample):
    short, fits, preds = short_tables
    full, _, all_preds, _, master, _ = full_tables
    assert (len(short), len(fits), len(preds)) == (9236, 44, 5412)
    match(short, [r for r in full if int(r["year"]) >= 2023])
    index = match(preds, [r for r in all_preds if int(r["year"]) >= 2024])
    groups, original_groups = defaultdict(list), defaultdict(list)
    for r in full:
        groups[f.group(r)].append(r)
    for r in short:
        original_groups[f.group(r)].append(r)
    assert groups.keys() == original_groups.keys() and len(groups) == 22
    saved = {(f.group(r), int(r["prediction_year"])): r for r in fits}
    assert len(saved) == 44
    effects = []
    for k in sorted(groups):
        for year in (2024, 2025):
            info, test = contribution(original_groups[k], groups[k], year)
            entry = saved[k, year]
            assert (int(entry["training_nonpush"]), float(entry["train_mean_residual"]),
                    float(entry["shrunken_probability_delta"]), int(entry["test_count"])) == (
                info["short_n"], round(info["short_mean"], 6), round(info["short_offset"], 6), len(test))
            for r in test:
                f.check_prediction(r, index[f.key(r)], info["short_offset"], info["short_push"])
            effects.append(dict(market=k[0], side=k[1], segment=k[2], year=year, **info))
    assert sum(row["verified_sides"] for row in effects) == len(index)
    joined = []
    for row in sample:
        if row["year"] < 2024:
            continue
        gid, m = row["gid"], row["market"]
        side, other = ("over", "under") if m == "OU" else ("home", "away")
        a, b = index[gid, m, side], index[gid, m, other]
        push = float(a["model_p_push"])
        assert push < 1 and push == float(b["model_p_push"])
        p, q = [float(r["model_p_win"]) / (1 - push) for r in (a, b)]
        assert 0 < p < 1 and 0 < q < 1
        # Both generator editions read the same raw master by game. No line is inferred from a bucket.
        if m == "OU":
            assert row["line"] == float(master[gid]["total_line"])
        if m == "PL":
            assert abs(float(master[gid]["pl_away"])) == 1.5
        joined.append(dict(row, short=p, short_push=push, short_gap=abs(p+q-1)))
    assert len(joined) == len({(r["gid"], r["market"]) for r in joined}) == 2706
    return effects, joined


def compare(rows, market, season, scenario):
    short = [dict(r, model=r["short"], push_p=r["short_push"], gap=r["short_gap"]) for r in rows]
    paired = [dict(r, baseline=r["short"]) for r in rows]
    contrast = f.score(paired, market, season, scenario)
    metrics, diagnostic = [], []
    for edition, group in (("short", short), ("expanded", rows)):
        metrics.append(dict(edition=edition, **f.score(group, market, season, scenario)))
        diagnostic.append(dict(edition=edition, **f.diagnostic(group, market, season)))
    if contrast["decisive"]:
        assert abs(metrics[1]["difference"] - metrics[0]["difference"] - contrast["difference"]) < 1e-12
    keep = ("market", "season", "scenario", "games", "dates", "pushes", "decisive", "weeks", "inference",
            "difference", "omit_min", "omit_max", "low", "high", "p_raw")
    return {k: contrast.get(k) for k in keep}, metrics, diagnostic


def render(effects, joined):
    results, metrics, checks, sensitivity, pooled = [], [], [], [], {}
    for m in f.MARKETS:
        for season in (2024, 2025, "pooled"):
            subset = [r for r in joined if r["market"] == m and (season == "pooled" or season == r["year"])]
            contrast, values, diagnostic = compare(subset, m, season, "all")
            results.append(contrast)
            metrics.extend(values)
            checks.extend(diagnostic)
            if season == "pooled":
                pooled[m] = contrast
            exclusions = {"PL": {"without_formula": lambda r: r["formula"], "same_source_and_row": lambda r: r["split"]},
                          "OU": {"without_Mar2_SBR": lambda r: r["sbr"], "without_BUF_PIT": lambda r: r["gid"] == "2024020057"}}
            for name, omit in exclusions.get(m, {}).items():
                remaining = [r for r in subset if not omit(r)]
                pair, scores, _ = compare(remaining, m, season, name)
                sensitivity.append(dict(removed=len(subset)-len(remaining), **pair,
                                        short_vs_market=scores[0].get("difference"),
                                        expanded_vs_market=scores[1].get("difference")))
    adjusted = f.holm({k: r["p_raw"] if r["p_raw"] is not None else 1. for k, r in pooled.items()})
    for k in pooled:
        pooled[k]["p_holm"] = adjusted[k]
    return {"day0_window_" + name + ".csv": f.csv_report(rows)
            for name, rows in [("groups", effects), ("paired", results), ("market", metrics),
                               ("diagnostics", checks), ("sensitivity", sensitivity)]}


def verify(db, downloads, recovered):
    full = f.inputs(db, downloads, recovered)
    counts, sample = f.replay(*full)
    for name, body in f.render(counts, sample).items():
        assert body == (f.HERE / name).read_text(encoding="utf8")
    return recheck(original(downloads), full, sample)
