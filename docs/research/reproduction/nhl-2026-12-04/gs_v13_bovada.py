"""Paired V13 input sensitivity. Historical distributions only, no contract grading."""
import csv
import io
import math
from bisect import bisect_right
from collections import defaultdict
from datetime import datetime
from decimal import Decimal
from fractions import Fraction
from statistics import fmean

import numpy as np

import gs_v13_dependence as dep
import gs_v13_margin as v
import nhl_club_clock as clock
from gs_v13_dependence_check import check_clocks, check_errors

PROTOCOL = "a0c83b35c89474d205fbe5a42dda4f47c15724271f73ab20ceb986a90fa77ea9"
CUTS = tuple(Fraction(str(x)) for x in v.CUTS)
MASS = ("home", "tie", "away", "mean")
MODELS = ("sbr", "bovada", "pooled")


def odds(s):
    n = 100 if s == "EVEN" else int(s)
    if abs(n) < 100:
        raise ValueError("invalid price")
    return Fraction(100, 100+n) if n > 0 else Fraction(-n, 100-n)


def probability(away, home):
    a, h = odds(away), odds(home)
    p = a/(a+h)
    k = bisect_right(CUTS, p)
    assert 0 < p < 1 and v.bucket(float(p)) == k
    return p, k


def data(cache, downloads):
    v.local(v.HERE.parents[1] / "decisions/2026-12-29-nhl-gs-bovada-protocol.md", PROTOCOL)
    games, dates = dep.replay(downloads, cache/"NHL_RESEARCH_20261205_RECOVERED")
    daily, _, tests = dep.evaluate(games, dates)
    check_errors(games, daily, tests)
    files = clock.render(cache)
    check_clocks(files)
    for name, text in {**files, **dep.render(games, dates)}.items():
        assert (v.HERE/name).read_text(encoding="utf8") == text
    def table(name):
        return list(csv.DictReader(io.StringIO(files["nhl_club_clock_"+name+".csv"])))
    receipts = [r for r in table("receipts") if r["season"] == "2024-25" and r["game_type"] == "02"]
    members = {r["game_id"]: r for r in table("members")}
    raw = v.source.checked((downloads/"NHL_DB_DAY0_MARKET_COMPLETE_AUTH_V13.csv").read_bytes(),
                           "ae2b264667e91ea1fc16e2b35ca9f840ff8624750cd6d84bc5f65ee10ae5df12")
    original = {r["game_id"]: r for r in v.records(raw) if r["season_end"] == "2025" and r["game_type"] == "R"}
    assert len(original) == 1312 and len(receipts) == 22
    raw = v.local(v.HERE/"alternate_bovada_sides.csv",
                  "e68c5491a42e59b2a229506f8873ea9d0801428a8adef94a85f322ce0e0cd79d")
    grouped = defaultdict(lambda: defaultdict(list))
    for r in v.records(raw):
        grouped[r["league_date"], key(r)][r["game_id"]].append(r)
    return games, dates, original, receipts, members, grouped


def key(row):
    return tuple(row[k] for k in clock.KEY)


def inputs(game, source, receipt, sides, member):
    gid = game["game_id"]
    official = dict(away_abbr=game["away"], home_abbr=game["home"], date=game["date"],
                    game_id=gid, start_time_utc=game["start_utc"])
    base = clock.board(sides, official)
    assert key(receipt) == key(base) and receipt["date"] == game["date"]
    assert source["game_id"] == gid and source["ml_direct_observation_id"] == game["observation_id"]
    primary = int(receipt["latest_complete"])
    if primary:
        assert member["game_id"] == gid and member["book_event_id"] == base["book_event_id"]
        assert key(member) == key(base)
    assert len({r["market_id"] for r in sides}) == 3
    assert len({r["outcome_id"] for r in sides}) == 6
    ml = {r["side"]: r for r in sides if r["market"] == "Moneyline"}
    assert set(ml) == {"A", "H"} and ml["A"]["market_id"] == ml["H"]["market_id"]
    p, b = probability(ml["A"]["american"], ml["H"]["american"])
    original = float(source["market_away_no_vig"])
    original_pair = [Decimal(source[k]) for k in ("ml_away", "ml_home")]
    assert all(n == int(n) for n in original_pair)
    old_p, old_k = probability(*(str(int(n)) for n in original_pair))
    assert abs(float(old_p)-original) < 1e-12 and old_k == v.bucket(original) == game["bucket"]
    row = dict(date=game["date"], game_id=gid, away=game["away"], home=game["home"], primary=primary,
               **dict(zip(clock.KEY, key(receipt))), book_event_id=base["book_event_id"],
               book_start_ms=base["book_start_ms"], edition=base["edition"],
               sbr_id=game["observation_id"], sbr_page=game["source_sha256"], sbr_book=game["book"],
               sbr_snapshot=game["snapshot"], sbr_away=int(original_pair[0]), sbr_home=int(original_pair[1]),
               sbr_p=original, sbr_p_exact=str(old_p), sbr_boundary=int(old_p in CUTS), sbr_bucket=game["bucket"],
               bovada_p_exact=str(p), bovada_p=float(p), boundary=int(p in CUTS),
               bovada_bucket=b, changed=int(b != game["bucket"]))
    for side in sorted(sides, key=lambda s: (s["market"], s["side"])):
        market = {"Moneyline": "ml", "Puck Line": "pl", "Total": "ou"}[side["market"]]
        for field in ("market_id", "outcome_id", "price_id", "handicap", "american"):
            row[market+"_"+side["side"]+"_"+field] = side[field]
    return row


def select_primary(versions):
    assert len({r["capture_utc"] for r in versions}) == len(versions)
    selected, = [r for r in versions if r["primary"]]
    assert selected["capture_utc"] == max(r["capture_utc"] for r in versions)
    return selected


def compare(sbr, bovada, pooled, margin):
    assert len(sbr) == len(bovada) == len(pooled)
    result = {}
    for label, pmf in zip(MODELS, (sbr, bovada, pooled)):
        scores = v.score(pmf, margin)
        result.update({label+"_"+k: value for k, value in scores.items()})
    for k in MASS:
        result["change_"+k] = result["bovada_"+k]-result["sbr_"+k]
    result["tv"] = .5*float(np.abs(bovada-sbr).sum())
    assert abs(sum(result["change_"+k] for k in MASS[:3])) < 1e-12
    assert all(abs(result["change_"+k]) <= result["tv"]+1e-12 for k in MASS[:3])
    return result


def summarize(dates):
    if len({r["date"] for r in dates}) != len(dates) or not all(r["primary"] for r in dates):
        raise ValueError("primary dates required once each")
    result = []
    for metric in v.METRICS:
        rows = [r for r in dates if metric != "decisive_log" or r["margin"] != 0]
        assert rows
        out = dict(loss=metric, dates=len(rows), omitted=len(dates)-len(rows),
                   weeks=len({r["week"] for r in rows}), responses=len({r["response_sha256"] for r in rows}))
        for label in MODELS:
            out[label] = fmean(r[label+"_"+metric] for r in rows)
            assert math.isfinite(out[label])
        out.update(bovada_minus_sbr=out["bovada"]-out["sbr"], bovada_minus_pooled=out["bovada"]-out["pooled"])
        result.append(out)
    return result


def evaluate(games, dates, original, receipts, members, grouped):
    bins, pooled = v.fit([g for g in games if g["status"] == "TRAIN"])
    ref = {d["date"]: d for d in dates}
    expected = defaultdict(dict)
    for g in games:
        if g["status"] == "EVALUATION":
            expected[g["date"]][g["game_id"]] = g
    versions = defaultdict(list)
    trace = []
    for receipt in receipts:
        day = receipt["date"]
        subset = grouped[day, key(receipt)]
        games_today = expected[day]
        d = ref[day]
        assert len(games_today) == int(receipt["scheduled"]) == d["games"]
        assert set(subset) == set(games_today)
        assert clock.utc(receipt["capture_utc"]) < datetime.fromisoformat(d["first_start"])
        obs = [inputs(games_today[k], original[k], receipt, subset[k], members[k]) for k in sorted(games_today)]
        assert len({r["book_event_id"] for r in obs}) == len(obs)
        trace.extend(obs)
        dist = [v.distribution([bins[r[k]] for r in obs]) for k in ("sbr_bucket", "bovada_bucket")]
        scores = compare(*dist, v.distribution([pooled]*len(obs)), d["margin"])
        for label, other in (("sbr", "v13"), ("pooled", "pooled")):
            for k in (*MASS, *v.METRICS):
                a, b = scores[label+"_"+k], d[other+"_"+k]
                assert a == b or abs(a-b) < 1e-12
        versions[day].append(dict(date=day, week=d["week"], games=len(obs), margin=d["margin"],
                                  primary=int(receipt["latest_complete"]), capture_utc=receipt["capture_utc"],
                                  response_sha256=receipt["response_sha256"], changed=sum(r["changed"] for r in obs),
                                  **scores))
    primary, all_versions = [], []
    for day, group in sorted(versions.items()):
        pick = select_primary(group)
        r = dict(pick, editions=len(group))
        for k in MASS:
            values = [item["bovada_"+k] for item in group]
            r[k+"_min"], r[k+"_max"] = min(values), max(values)
        primary.append(r)
        all_versions.extend(group)
    assert len(primary) == 13 and len({r["week"] for r in primary}) == 7
    assert sum(r["games"] for r in primary) == 86 and len(all_versions) == 22 and len(trace) == 120
    return trace, all_versions, primary, summarize(primary)


def render(tables):
    return {"gs_v13_bovada_"+k+".csv": v.csv_report(rows)
            for k, rows in zip(("games", "editions", "dates", "losses"), tables)}
