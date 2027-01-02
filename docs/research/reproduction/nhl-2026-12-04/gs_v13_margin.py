"""Frozen V13 historical aggregate margins. No market settlement or live authority."""
import io
import json
import math
from bisect import bisect_right
from collections import defaultdict
from datetime import date, datetime, timedelta
from decimal import Decimal
from hashlib import sha256
from zipfile import ZipFile

import numpy as np
from scipy.stats import t

from day0_forward import HERE, csv_report, holm, local, records, source
from ml_pl_editions_replay import OBS, V3, implied, indexed, select_book, verify_selection

CUTS = (.35, .45, .55, .65)
METRICS = ("rps", "brier", "decisive_log")
AXIS = np.arange(-12, 13)
EXCLUDED = {"2022020485", "2023020691", "2023021164"}


def official(receipts, archive):
    """Reconcile all regular games from both club perspectives, before filtering eligibility."""
    seen = defaultdict(dict)
    for m in receipts:
        name = m["file"]
        team, year = name.removesuffix(".json").split("_")
        season = str(int(year)-1) + year
        assert m["url"] == f"https://api-web.nhle.com/v1/club-schedule-season/{team}/{season}"
        assert datetime.fromisoformat(m["retrieved_utc"]).tzinfo
        games = json.loads(source.checked(archive.read(name), m["sha256"]))["games"]
        regular = [g for g in games if g["gameType"] == 2]
        assert len(regular) == 82
        for g in regular:
            gid = str(g["id"])
            assert str(g["season"]) == season and g["gameState"] in ("OFF", "FINAL")
            a, h = g["awayTeam"], g["homeTeam"]
            assert a["abbrev"] != h["abbrev"] and team in (a["abbrev"], h["abbrev"])
            assert team not in seen[gid] and a["score"] != h["score"]
            finish = g["gameOutcome"]["lastPeriodType"]
            assert finish in ("REG", "OT", "SO")
            assert finish == "REG" or abs(a["score"] - h["score"]) == 1
            seen[gid][team] = (year, g["gameDate"], a["abbrev"], h["abbrev"], g["startTimeUTC"],
                               a["score"], h["score"], finish)
    return {gid: consensus(pair) for gid, pair in seen.items()}


def consensus(pair):
    if len(pair) != 2 or len(set(pair.values())) != 1:
        raise ValueError("incomplete or inconsistent official game")
    return next(iter(pair.values()))


def load(downloads, recovered, inputs=HERE):
    if not __debug__:
        raise RuntimeError("Run with assertions enabled")
    local(HERE.parents[1] / "decisions/2026-12-29-nhl-gs-margin-protocol.md",
          "bcf20c45d5405514680f189f3327ab3e89cf98ec21a4b0e7fdabb5033dc34831")
    receipts = json.loads(local(inputs / "gs_v13_receipts.json",
                               "db8a42eca28e8302457b2dcd2aa72cb4427f78160dd719ce116d5d0c42b9929e"))
    assert len(receipts) == 96
    with ZipFile(inputs / "gs_v13_clubs.zip") as z:
        assert sorted(z.namelist()) == sorted(m["file"] for m in receipts)
        finals = official(receipts, z)
    raw = source.checked((downloads / "NHL_DB_DAY0_MARKET_COMPLETE_AUTH_V13.csv").read_bytes(),
                         "ae2b264667e91ea1fc16e2b35ca9f840ff8624750cd6d84bc5f65ee10ae5df12")
    rows = [r for r in records(raw) if r["season_end"] in ("2023", "2024", "2025") and r["game_type"] == "R"]
    assert len(rows) == len(finals) == 3936 and {r["game_id"] for r in rows} == set(finals)
    direct = source.checked((recovered / "NHL_ML_DIRECT_RECONSTRUCTION_PACKAGE_V3.zip").read_bytes(),
                            "508bde322897706e25da16e6ccc4f13c4c863caa06382a3cee9e6be10ac65bd2")
    with ZipFile(io.BytesIO(direct)) as z:
        assert sha256(z.read(V3)).hexdigest() == "17573bed423f4f428ce4603d868b370572abb1c9777f80c5bf8defa5f160b8a8"
        assert sha256(z.read(OBS)).hexdigest() == "a09cb6ab0922afb225cb2112595bba50672807638cf215f1699482fed8243278"
        master, obs = indexed(z, V3), indexed(z, OBS, "model_observation_id")
    by_game = defaultdict(list)
    for b in obs.values():
        by_game[b["game_id"]].append(b)
    ledger = []
    for r in sorted(rows, key=lambda row: (row["date"], row["game_id"])):
        gid = r["game_id"]
        y, day, away, home, start, a, h, finish = finals[gid]
        assert (y, day, away, home, start, a, h) == (
            r["season_end"], r["date"], r["away_abbr"], r["home_abbr"], r["start_time_utc"],
            Decimal(r["away_goals"]), Decimal(r["home_goals"]))
        assert r["validation_role"] == ("holdout_2025" if y == "2025" else "development")
        for k in ("date", "season_end", "game_type", "validation_role", "away_abbr", "home_abbr",
                  "ml_eligible", "ml_source", "ml_snapshot", "ml_direct_observation_id",
                  "ml_direct_selected_book", "ml_direct_selected_snapshot_type", "ml_direct_source_page_sha256"):
            assert r[k] == master[gid][k]
        assert r["ml_eligible"] == ("0" if gid in EXCLUDED else "1")
        row = dict(game_id=gid, date=day, season_end=y, away=away, home=home, start_utc=start, finish=finish,
                   away_goals=a, home_goals=h, margin=h-a, role=r["validation_role"],
                   observation_id=r["ml_direct_observation_id"], snapshot=r["ml_snapshot"],
                   book=r["ml_direct_selected_book"], source_sha256=r["ml_direct_source_page_sha256"])
        if gid in EXCLUDED:
            row.update(status="BLOCKED_MISSING_ML")
        else:
            entry = obs[row["observation_id"]]
            assert r["ml_source"] == "SportsbookReview dated multi-book page"
            same_start = verify_selection(r, entry)
            assert select_book(by_game[gid]) == (row["book"], row["snapshot"] == "opening_fallback")
            for k in ("ml_away", "ml_home"):
                assert Decimal(r[k]) == Decimal(master[gid][k])
            pa, ph = [implied(float(r[k])) for k in ("ml_away", "ml_home")]
            p = float(r["market_away_no_vig"])
            assert abs(p - pa/(pa+ph)) < 1e-12 and 0 < p < 1
            row.update(status="EVALUATION" if y == "2025" else "TRAIN",
                       sbr_start=entry["start_time_utc"], start_match=same_start, bucket=bucket(p))
        ledger.append(row)
    assert {r["game_id"] for r in ledger if r.get("start_match") is False} == {"2022020949"}
    assert len({r["observation_id"] for r in ledger if r["observation_id"]}) == 3933
    return ledger


def bucket(p):
    return bisect_right(CUTS, p)


def fit(train):
    counts = np.zeros((5, 25))
    for r in train:
        assert r["status"] == "TRAIN" and r["season_end"] in ("2023", "2024")
        counts[r["bucket"], 12+max(-12, min(12, -r["margin"]))] += 1
    assert counts.sum(axis=1).tolist() == [489, 754, 684, 494, 200]
    pooled = counts.sum(axis=0) / counts.sum()
    bins = (counts + 100 * pooled) / (counts.sum(axis=1)[:, None] + 100)
    return bins, pooled


def distribution(away_pmfs):
    assert len(away_pmfs) > 0
    dist = np.array([1.])
    mean = 0.
    for pmf in away_pmfs:
        assert len(pmf) == 25 and np.all(pmf >= 0) and abs(pmf.sum()-1) < 1e-12
        dist = np.convolve(dist, pmf)
        mean -= pmf @ AXIS
    dist = dist[::-1]
    radius = len(away_pmfs)*12
    assert len(dist) == 2*radius+1 and abs(dist.sum()-1) < 1e-12
    assert abs(dist @ np.arange(-radius, radius+1) - mean) < 1e-10
    return dist


def score(pmf, actual):
    radius = len(pmf)//2
    xs = np.arange(-radius, radius+1)
    assert len(xs) == len(pmf) and abs(sum(pmf)-1) < 1e-12 and min(pmf) >= 0
    rps = np.square(np.cumsum(pmf)[:-1] - (xs[:-1] >= actual)).sum() + max(0, abs(actual)-radius)
    home, tie, away = pmf[radius+1:].sum(), pmf[radius], pmf[:radius].sum()
    brier = (home-int(actual > 0))**2 + (tie-int(actual == 0))**2 + (away-int(actual < 0))**2
    win = home if actual > 0 else away
    loss = None if actual == 0 else (-math.log(win/(home+away)) if win > 0 else math.inf)
    return dict(mean=pmf @ xs, home=home, tie=tie, away=away, rps=rps, brier=brier, decisive_log=loss)


def paired(metric, dates):
    used = [r for r in dates if metric != "decisive_log" or r["margin"]]
    weeks = sorted({r["week"] for r in used})
    n, g = len(used), len(weeks)
    x, y = [np.array([r[k+"_"+metric] for r in used]) for k in ("v13", "pooled")]
    out = dict(metric=metric, n=n, omitted=len(dates)-n, weeks=g, v13=x.mean() if n else None,
               pooled=y.mean() if n else None)
    if not n or not (np.isfinite(x).all() and np.isfinite(y).all()):
        return dict(out, status="NO_FINITE_COMPARISON")
    diff = x-y
    delta = diff.mean()
    out.update(delta=delta)
    grouped = defaultdict(list)
    for r, d in zip(used, diff):
        grouped[r["week"]].append(d)
    if metric == "rps" and g > 1:
        sensitivity = [(diff.sum()-sum(v))/(n-len(v)) for v in grouped.values()]
        out.update(omit_week_min=min(sensitivity), omit_week_max=max(sensitivity))
    if g < 12:
        return dict(out, status="FEW_WEEKS")
    se = math.sqrt(g/(g-1)*sum(sum(d-delta for d in group)**2 for group in grouped.values()))/n
    if se == 0 or np.ptp(diff) == 0:
        return dict(out, status="ZERO_VARIANCE")
    half = t.ppf(.975, g-1)*se
    return dict(out, se=se, low=delta-half, high=delta+half, p=2*t.sf(abs(delta)/se, g-1), status="OK")


def evaluate(ledger):
    train = [r for r in ledger if r["status"] == "TRAIN"]
    test = [r for r in ledger if r["season_end"] == "2025"]
    assert len(test) == len({r["game_id"] for r in test}) == 1312
    assert all(r["status"] == "EVALUATION" for r in test)
    assert max(r["date"] for r in train) < min(r["date"] for r in test)
    bins, pooled = fit(train)
    by_day = defaultdict(list)
    for r in test:
        by_day[r["date"]].append(r)
    assert len(by_day) == 178
    dates = []
    for day, games in sorted(by_day.items()):
        d = date.fromisoformat(day)
        starts = [r["start_utc"] for r in games]
        margin = sum(r["margin"] for r in games)
        row = dict(date=day, week=str(d-timedelta(days=d.weekday())), games=len(games),
                   first_start=min(starts), later_starts=sum(s > min(starts) for s in starts), margin=margin)
        for label, pmfs in (("v13", [bins[r["bucket"]] for r in games]), ("pooled", [pooled]*len(games))):
            row.update({label+"_"+k: v for k, v in score(distribution(pmfs), margin).items()})
        dates.append(row)
    tests = [paired(k, dates) for k in METRICS]
    adjusted = holm({r["metric"]: r.get("p", 1.) for r in tests})
    for row in tests:
        if "p" in row:
            row["holm"] = adjusted[row["metric"]]
    return dates, tests


def render(ledger):
    dates, tests = evaluate(ledger)
    return {"gs_v13_" + key + ".csv": csv_report(rows)
            for key, rows in (("games", ledger), ("dates", dates), ("tests", tests))}
