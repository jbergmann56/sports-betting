"""Historical Grand Salami benchmark. Freeze a prior-date rate before scoring."""
from collections import defaultdict
from math import isclose

from gs_winner_calibration import HERE, METHODS, errors, local, prior, records, table, w

PLAN = "6255b13efb5640805c6ed0fff4dae1886403277b60d6f7fb96b5aa67381d8c87"
PINS = {
    "": "bf1e9a9946e5028090d47b6fdb2e0302c8dacc072081ce16885c26083aa6158c",
    "_weeks": "3d328fdd2ad412553edc92ca88379c2b7a6456fdbeda2c17f9dabb6f77b8860d",
    "_days": "2204b5f6dbf45699a920fb8f8555767d0582d270f993c30269f8b91c1550376f",
}


def slate(rows):
    missing = [r["game_id"] for r in rows if r["status"] == "BLOCKED_MISSING_ML"]
    if missing:
        return "INCOMPLETE_ML", "", " ".join(sorted(missing))
    margin = sum(r["home_goals"]-r["away_goals"] for r in rows)
    if not margin:
        return "TIE", 0, ""
    return ("HOME" if margin > 0 else "AWAY"), margin, ""


def benchmark(games, year, cutoff):
    by_day = defaultdict(list)
    ids = set()
    for r in games:
        if int(r["season_end"]) not in (year-2, year-1):
            raise ValueError("Outside training seasons")
        if r["role"] != "development" or r["date"] > cutoff or r["game_id"] in ids:
            raise ValueError("Invalid training role, time or duplicate")
        if r["status"] not in ("TRAIN", "BLOCKED_MISSING_ML"):
            raise ValueError("Unknown training status")
        ids.add(r["game_id"])
        by_day[r["date"]].append(r)
    assert {int(r["season_end"]) for r in games} == {year-2, year-1}
    assert max(by_day) == cutoff
    audit = []
    for day, group in sorted(by_day.items()):
        state, margin, missing = slate(group)
        audit.append(dict(year=year, phase="training", date=day, games=len(group), status=state,
                          margin=margin, missing_ids=missing))
    n = sum(r["status"] in ("HOME", "AWAY") for r in audit)
    wins = sum(r["status"] == "HOME" for r in audit)
    if not 0 < wins < n:
        raise ValueError("Undefined or degenerate training frequency")
    return dict(training_wins=wins, training_dates=n, rate=wins/n), audit


def score(days, ref, fit):
    used = [r for r in days if r["week"] != ref["omitted"]]
    y = [int(r["home_win"]) for r in used]
    assert len(y) == int(ref["dates"]) and sum(y) == int(ref["home_wins"])
    row = {k: ref[k] for k in ("year", "model", "cutoff", "omitted", "dates", "home_wins")}
    row.update(fit, observed=sum(y)/len(y))
    for name in ("constant", *METHODS):
        forecast = [fit["rate"]]*len(y) if name == "constant" else [float(r[name]) for r in used]
        stats = errors(forecast, y)
        for metric in ("bias", "brier", "log_loss"):
            key = name+"_"+metric
            row[key] = stats[metric]
            if name != "constant":
                assert isclose(stats[metric], float(ref[key]), abs_tol=1e-12, rel_tol=0)
                if metric != "bias":
                    row[key+"_gap"] = stats[metric]-row["constant_"+metric]
    return row


def reports(home):
    if not __debug__:
        raise RuntimeError("Assertions required")
    local(HERE/"../../decisions/2026-12-31-nhl-gs-winner-calibration.md", PLAN)
    extra = records(local(HERE/"earlier_ml_derived.csv", w.g.PRIOR["earlier_ml_derived"]))
    data, _, _ = w.g.games(home, extra)
    windows = records(local(HERE/"gs_window_fits.csv", prior.FITS))
    saved = {k: records(local(HERE/("gs_winner_calibration"+k+".csv"), h)) for k, h in PINS.items()}
    audit, full, weekly = [], [], []
    for target in sorted(w.TARGETS):
        year = str(target)
        window, = [r for r in windows if r["target"] == year and r["mode"] == "stored"]
        train = [r for r in data if target-2 <= int(r["season_end"]) < target]
        fit, log = benchmark(train, target, window["cutoff"])
        assert min(r["date"] for r in train) == window["two_start"]
        assert sum(r["status"] == "TRAIN" for r in train) == int(window["two_games"])
        audit.extend(log)
        days = [r for r in saved["_days"] if r["year"] == year]
        ref = {r["date"]: r for r in days}
        assert len(ref) == len(days)
        eligible, slates = w.partition(data, target, "stored")
        assert {r["game_id"] for r in eligible} == {r["game_id"] for r in train if r["status"] == "TRAIN"}
        assert window["cutoff"] < min(slates)
        blocked, weeks = set(), set()
        for day, group in sorted(slates.items()):
            state, margin, missing = slate(group)
            audit.append(dict(year=target, phase="evaluation", date=day, games=len(group), status=state,
                              margin=margin, missing_ids=missing))
            if state == "INCOMPLETE_ML":
                blocked.add(day)
                continue
            d = w.date.fromisoformat(day)
            week = str(d-w.timedelta(days=d.weekday()))
            weeks.add(week)
            if state == "TIE":
                continue
            row = ref.pop(day)
            assert int(row["home_win"]) == (margin > 0) and row["week"] == week
            assert row["cutoff"] == window["cutoff"] and int(row["games"]) == len(group)
            assert all(r["role"] == row["role"] for r in group)
        assert not ref and blocked == w.EXCLUSIONS[year]
        summary, = [r for r in saved[""] if r["year"] == year]
        cuts = [r for r in saved["_weeks"] if r["year"] == year]
        assert len(cuts) == len(weeks) == 28 and weeks == {r["omitted"] for r in cuts}
        full.append(score(days, summary, fit))
        weekly.extend(score(days, r, fit) for r in cuts)
    assert sum(int(r["dates"]) for r in full) == 507
    return {"gs_prior_rate": table(full), "gs_prior_rate_weeks": table(weekly),
            "gs_prior_rate_dates": table(audit),
            "gs_prior_rate_skipped": table([r for r in audit if r["status"] in ("INCOMPLETE_ML", "TIE")])}
