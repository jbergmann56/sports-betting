"""Historical home ML calibration by archive coverage, game and date weighting."""
from collections import defaultdict
from math import fsum, log
from pathlib import Path
import sys
from zipfile import ZipFile

from kelly_contract_check import MASTER, MASTER_ZIP, pin
from ml_rank_coverage import (GROUPS, HERE, ORIGINAL, ROLES, load_games, local,
                              moneylines, records, table, write_once)

PLAN = "470427af763b223d829ca1cb6cf80939f665b702aae3cc44c6a7b92a4c8755bf"
COUNTS = "44cfbc4df55293c4ef9ebb04a321700212c330df87cc41c291102904e4b473d3"
FULL = "7ee95b18a2303eccc596481baf441301e6b72f6c558c0af51af08e258df1d5e4"
MATCH = "0171c6d02940e52b9850235f5dbe2137d0a0e2851df7237b4985feb16f270f78"
METRICS = ("predicted", "observed", "bias", "brier", "log_loss")


def archived_rate(value, wins, n):
    assert float(value) == round(wins/n, 10)
    return float(value)


def prior_rates(root, games):
    path = root/"NHL_RESEARCH_20261205_RECOVERED"/"NHL_ML_DIRECT_RECONSTRUCTION_PACKAGE_V3.zip"
    pin(path.read_bytes(), MASTER_ZIP)
    with ZipFile(path) as z:
        name, = [n for n in z.namelist() if n.endswith("NHL_HISTORICAL_MARKET_MASTER_ML_DIRECT_V3.csv")]
        master = records(pin(z.read(name), MASTER))
    original = moneylines("structural_anchor_games.csv", ORIGINAL)
    rates = {}
    for season, prev, wins in (("2023-24", "2022-23", 728), ("2024-25", "2023-24", 752)):
        train = [r for r in master if r["season_label"] == prev]
        assert len(train) == len({r["game_id"] for r in train}) == 1400
        assert all(int(r["home_goals"]) != int(r["away_goals"]) for r in train)
        assert sum(int(r["home_goals"]) > int(r["away_goals"]) for r in train) == wins
        current = [g for g in games if g["season"] == season]
        assert max(r["date"] for r in train) < min(g["date"] for g in current)
        rates[season], = {archived_rate(original.pop(g["game"])["rate"], wins, len(train))
                          for g in current}
    assert not original
    return rates


def daily(games, rate):
    assert 0 < rate < 1 and len({g["game"] for g in games}) == len(games)
    groups = defaultdict(list)
    for g in games:
        assert g["won"] in (0, 1) and 0 < g["p"] < 1 and g["date"] and g["week"]
        groups[g["date"]].append(g)
    rows = []
    for day, group in sorted(groups.items()):
        week, = {g["week"] for g in group}
        n = len(group)
        row = dict(date=day, week=week, n=n, observed=sum(g["won"] for g in group)/n)
        for k in ("anchor", "rate"):
            pairs = [(g["p"] if k == "anchor" else rate, g["won"]) for g in group]
            row[k+"_predicted"] = fsum(p for p, y in pairs)/n
            row[k+"_bias"] = row[k+"_predicted"]-row["observed"]
            row[k+"_brier"] = fsum((p-y)**2 for p, y in pairs)/n
            row[k+"_log_loss"] = -fsum(log(p if y else 1-p) for p, y in pairs)/n
        rows.append(row)
    return rows


def summarize(days, weight):
    assert days and weight in ("game", "date")
    n = sum(d["n"] for d in days)
    row = dict(games=n, dates=len(days), weeks=len({d["week"] for d in days}))
    for k in days[0]:
        if k in ("date", "week", "n"):
            continue
        row[k] = (fsum(d[k]*d["n"] for d in days)/n if weight == "game"
                  else fsum(d[k] for d in days)/len(days))
    for src in ("anchor", "rate"):
        assert abs(row[src+"_predicted"]-row["observed"]-row[src+"_bias"]) < 1e-12
    for m in ("brier", "log_loss"):
        row[m+"_gap"] = row["anchor_"+m]-row["rate_"+m]
    return row


def compute(games, rate):
    season, = {g["season"] for g in games}
    covered = {g["date"] for g in games if g["verified"]}
    weeks = sorted({g["week"] for g in games})
    subsets = [games, [g for g in games if g["date"] in covered],
               [g for g in games if g["date"] not in covered], [g for g in games if g["verified"]]]
    summary, cuts, detail = [], [], []
    for label, subset in zip(GROUPS, subsets, strict=True):
        days = daily(subset, rate)
        keys = dict(season=season, sample=label)
        detail.extend({**keys, **d} for d in days)
        for weight in ("game", "date"):
            base = dict(**keys, weight=weight, **summarize(days, weight))
            others = [dict(**keys, weight=weight, omitted=w,
                           **summarize([d for d in days if d["week"] != w], weight)) for w in weeks]
            changed = [r for r in others if r["games"] < base["games"]]
            assert len(changed) == base["weeks"]
            assert sum(base["games"]-r["games"] for r in changed) == base["games"]
            for k in ("anchor_bias", "brier_gap", "log_loss_gap"):
                values = [r[k] for r in changed]
                base[k+"_min"], base[k+"_max"] = min(values), max(values)
                base[k+"_negative"] = sum(v < 0 for v in values)
            summary.append(base)
            cuts.extend(others)
    return summary, cuts, detail


def reconcile(row, src, ref):
    for k in ("games", "dates", "weeks"):
        assert row[k] == int(ref[k])
    for m in METRICS:
        k = m if m == "observed" else src+"_"+m
        assert abs(row[k]-float(ref[m])) < 1e-12


def reports(root):
    local(HERE/"../../decisions/2026-12-31-nhl-ml-rank-coverage-results.md", PLAN)
    counts = {(r["season"], r["sample"]): r for r in records(local(HERE/"ml_rank_coverage.csv", COUNTS))}
    full = {(r["year"], r["model"]): r for r in records(local(HERE/"structural_anchor_summary.csv", FULL))
            if r["market"] == "ML" and r["model"] in ("anchor", "rate")}
    match = {r["year"]: r for r in records(local(HERE/"anchor_market_summary.csv", MATCH))
             if r["market"] == "ML" and r["model"] == "Anchor_probability"}
    games = load_games(root)
    rates = prior_rates(root, games)
    out = [[], [], []]
    for season in ROLES:
        year = str(int(ROLES[season][1])+1)
        results = compute([g for g in games if g["season"] == season], rates[season])
        for row in results[0]:
            c = counts[season, row["sample"]]
            assert (row["games"], row["dates"], row["weeks"]) == tuple(int(c[k]) for k in ("n","dates","weeks"))
            if row["weight"] == "game":
                assert abs(row["observed"]*row["games"]-int(c["home_wins"])) < 1e-10
                if row["sample"] == "full":
                    for src in ("anchor", "rate"):
                        reconcile(row, src, full.pop((year, src)))
                if row["sample"] == "verified":
                    reconcile(row, "anchor", match.pop(year))
        for target, data in zip(out, results, strict=True):
            target.extend(data)
    assert not full and not match
    return {"ml_rate_coverage"+suffix: table(rows) for suffix, rows in
            zip(("", "_weeks", "_days"), out, strict=True)}


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Assertions required")
    assert len(sys.argv) == 2 or (len(sys.argv) == 3 and sys.argv[2] == "--save")
    for name, body in reports(Path(sys.argv[1])).items():
        print(name, len(body.splitlines())-1)
        if len(sys.argv) == 3:
            write_once(name, body)
