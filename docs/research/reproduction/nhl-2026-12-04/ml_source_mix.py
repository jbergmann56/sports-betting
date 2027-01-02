"""Attribution of historical ML source choices. No quote changes or model fitting."""
import itertools
import math
from collections import Counter, defaultdict
from fractions import Fraction
from hashlib import sha256
from statistics import fmean, median
from zipfile import ZipFile

import common_ml
import ml_replication
from common_ml import PHASES, TARGET, REFERENCE, f, v3
from ml_pl_editions_replay import BOOKS, implied, indexed, OBS, V3, select_book, verify_selection

PROTOCOL = "4bbd46ba76d27d89c64241ce99144b781fc5cfc968ad851f60a43e458160c031"
YEARS = (2024, 2025)


def nearest(pairs, winner):
    """Exact arithmetic on the archive's fixed set of plausible book pairs (home, away)."""
    assert pairs and set(pairs) <= set(BOOKS) and winner in pairs
    ps = {}
    for name, odds in pairs.items():
        a, b = [implied(Fraction(value)) for value in odds]
        ps[name] = a / (a + b)
    center = median(ps.values())
    assert isinstance(center, Fraction)
    gap = min(abs(p-center) for p in ps.values())
    tied = tuple(b for b in BOOKS if b in ps and abs(ps[b]-center) == gap)
    if winner not in tied:
        raise ValueError("archived choice outside exact nearest set")
    same = tuple(b for b in tied if ps[b] == ps[winner])
    same_pair = tuple(b for b in same if pairs[b] == pairs[winner])
    kind = "unique" if len(tied) == 1 else "same_probability" if len(same) == len(tied) else "distinct_probabilities"
    return dict(nearest=tied, same_probability=same, same_pair=same_pair, choice_type=kind,
                exact_priority=tied[0], priority_difference=int(winner != tied[0]))


def audit_source(game, master, obs, year):
    gid = game["gid"]
    book, fallback = select_book(obs)
    assert book == game["book"] == master["ml_direct_selected_book"]
    assert fallback == game["fallback"] == (master["ml_snapshot"] == "opening_fallback")
    edition = "open" if fallback else "latest"
    field = "opening_pair_plausible" if fallback else "latest_pregame_consistent"
    observed = {r["book"]: r for r in obs}
    assert len(observed) == len(obs) and set(observed) <= set(BOOKS)
    assert all(r["game_id"] == gid and r["observation_eligible"] == "1" and
               r["outcome_used_for_selection"] == "0" for r in obs)
    selected = observed[book]
    assert selected["model_observation_id"] == master["ml_direct_observation_id"]
    assert verify_selection(master, selected)
    pairs = {b: tuple(Fraction(r["ml_" + side + "_" + edition]) for side in ("home", "away"))
             for b, r in observed.items() if r[field] == "1"}
    info = nearest(pairs, book)
    assert sum(r["latest_pregame_consistent"] == "1" for r in obs) >= 2 or fallback
    return dict(game_id=gid, season_end=year, phase=game["phase"], selected=book,
                snapshot=master["ml_snapshot"], observation_id=selected["model_observation_id"],
                page_sha256=selected["source_page_sha256"], observed=tuple(b for b in BOOKS if b in observed),
                candidates=tuple(b for b in BOOKS if b in pairs), **info)


def load(db, downloads, recovered, folder):
    f.local(f.HERE.parents[1] / "decisions/2026-12-29-nhl-ml-source-mix-protocol.md", PROTOCOL)
    games = {}
    for year, module in zip(YEARS, (common_ml, ml_replication)):
        games[year] = module.cohort(db, downloads, recovered, folder)
        for name, body in module.render(games[year]).items():
            assert (f.HERE / name).read_text(encoding="utf8") == body
    with ZipFile(recovered / "NHL_ML_DIRECT_RECONSTRUCTION_PACKAGE_V3.zip") as z:
        assert sha256(z.read(V3)).hexdigest() == v3.V3_HASH and sha256(z.read(OBS)).hexdigest() == v3.OBS_HASH
        master = {k: r for k, r in indexed(z, V3).items() if int(r["season_end"]) in YEARS
                  and r["game_type"] == "R" and r["ml_eligible"] == "1"}
        by_game = defaultdict(list)
        for r in indexed(z, OBS, "model_observation_id").values():
            if r["game_id"] in master:
                by_game[r["game_id"]].append(r)
    trace = [audit_source(g, master[g["gid"]], by_game[g["gid"]], year)
             for year in YEARS for g in games[year]]
    assert len(trace) == len({r["game_id"] for r in trace}) == len(master) == 2622
    assert len({r["observation_id"] for r in trace}) == len(trace)
    assert set(master) == {r["game_id"] for r in trace}
    return games, trace


def coverage(trace):
    for year in (*YEARS, "pooled"):
        for phase in PHASES:
            rows = [r for r in trace if (year == "pooled" or r["season_end"] == year)
                    and (phase == "all" or r["phase"] == phase)]
            assert set(r["selected"] for r in rows) == set(BOOKS)
            for b in BOOKS:
                chosen = [r for r in rows if r["selected"] == b]
                counts = Counter(r["choice_type"] for r in chosen)
                yield dict(season_end=year, phase=phase, book=b, games=len(rows),
                           observed=sum(b in r["observed"] for r in rows),
                           candidate=sum(b in r["candidates"] for r in rows),
                           nearest=sum(b in r["nearest"] for r in rows), selected=len(chosen),
                           share=len(chosen)/len(rows), unique=counts["unique"],
                           tied_same_probability=counts["same_probability"],
                           tied_distinct=counts["distinct_probabilities"],
                           other_equal_probability=sum(len(r["same_probability"]) > 1 for r in chosen),
                           other_equal_pair=sum(len(r["same_pair"]) > 1 for r in chosen),
                           exact_priority_count=sum(b == r["exact_priority"] for r in rows),
                           priority_differences=sum(r["priority_difference"] for r in chosen),
                           fallback=sum(r["snapshot"] == "opening_fallback" for r in chosen))


def decompose(early, late, weights):
    assert set(early) == set(late) == set(weights)
    assert all(early[k] and late[k] and weights[k] > 0 for k in weights)
    assert abs(math.fsum(weights.values())-1) < 1e-12
    en, ln = sum(map(len, early.values())), sum(map(len, late.values()))
    details = []
    for b, common in weights.items():
        e, l = fmean(early[b]), fmean(late[b])
        se, sl = len(early[b])/en, len(late[b])/ln
        details.append(dict(book=b, early_n=len(early[b]), late_n=len(late[b]), early_share=se,
                            late_share=sl, common_share=common, early_loss_difference=e, late_loss_difference=l,
                            within=(l-e)*(se+sl)/2, mix=(sl-se)*(l+e)/2))
    a = fmean(itertools.chain.from_iterable(early.values()))
    b = fmean(itertools.chain.from_iterable(late.values()))
    x = math.fsum(w*fmean(early[k]) for k,w in weights.items())
    y = math.fsum(w*fmean(late[k]) for k,w in weights.items())
    within, mix = [math.fsum(r[k] for r in details) for k in ("within", "mix")]
    assert abs(b-a-within-mix) < 1e-12
    return dict(early=a, late=b, change=b-a, within=within, mix=mix, common_early=x,
                common_late=y, common_change=y-x, early_shift=x-a, late_shift=y-b, change_shift=(y-x)-(b-a),
                actual_pattern=a > 0 > b, common_pattern=x > 0 > y), details


def contrasts(games, trace):
    counts = Counter(r["selected"] for r in trace)
    assert set(counts) == set(BOOKS)
    weights = {b:counts[b]/len(trace) for b in BOOKS}
    summary, details = [], []
    for year, a, b in itertools.product(YEARS, TARGET, REFERENCE):
        cells = {phase:defaultdict(list) for phase in PHASES[1:]}
        for g in games[year]:
            pa, pb = (g[name] if g["y"] else 1-g[name] for name in (a,b))
            cells[g["phase"]][g["book"]].append(math.log(pb/pa))
        record, parts = decompose(cells[PHASES[1]], cells[PHASES[2]], weights)
        keys = dict(season_end=year, v3=a, day0=b)
        summary.append(dict(**keys, **record))
        details.extend(dict(**keys, **row) for row in parts)
    return summary, details


def render(games, trace):
    summary, parts = contrasts(games, trace)
    ledger = [{k: "|".join(v) if isinstance(v, tuple) else v for k,v in row.items()} for row in trace]
    return {"ml_source_" + k + ".csv": f.csv_report(rows) for k,rows in (
        ("trace", ledger), ("coverage", list(coverage(trace))), ("decomposition", summary), ("components", parts))}
