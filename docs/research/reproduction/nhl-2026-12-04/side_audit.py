"""Test recorded away ML vs the historical home event on 22 graded games."""
import csv
import json
from datetime import datetime as dt
from math import log
from statistics import mean

import historical_brier as hb
from momentum_editions import SOURCES, index, render
from november_linkage import write_once
from publisher_ranks import pinned

PLAN = "96a6cd11ee91ebaf58fd54e0121b26a9b390d134754436f6f50dd1f75ec46e7b"
EARLY = "0b52ebcd3cae73cf026cc5231f1a25fb072cba66fbd1205c6fd434418de97580"
LAST = "ae2fc84ea2a33f1994ca043c80b8702de2b970e4bf92c92f5bbceaf728db4c8c"
SECOND = "e1891bb191b0b98efd0f436d1c586a571e53d1bb4b86b7b4524eda7d34d170e9"
THIRD = "111b1042cb74951109b93f6b0607e4971dd5e28f230804c64cf48616b25b7733"


def losses(away, home, result):
    if result not in (0, 1) or not (0 < away < 1 and 0 < home < 1):
        raise ValueError("Invalid binary record")
    if abs(away+home-1) > 1e-12:
        raise ValueError("Sides disagree, do not normalize")
    def score(p, y):
        return (p-y)**2, -log(p if y else 1-p)
    a, h = score(away, 1-result), score(home, result)
    return dict(away_brier=a[0], home_brier=h[0], away_log=a[1], home_log=h[1])


def record(g, model, vector, time, kind, version, file, sha):
    a, push, h = vector
    if push != 0 or dt.fromisoformat(time) >= dt.fromisoformat(g["start"]):
        raise ValueError("Push or late record")
    if h != g[model]:
        raise ValueError("Home probability changed")
    native = model in hb.VERSIONS
    return dict(day=g["day"], game_id=g["game_id"], away=g["away"], home=g["home"],
                start=g["start"], model=model, release=version, timestamp=time, time_kind=kind,
                evidence=file, evidence_sha256=sha, away_source="away win",
                home_source="away loss" if native else "home win",
                p_away=a, p_home=h, home_won=g["observed"], **losses(a, h, g["observed"]))


def native(games):
    first = hb.archived(hb.DEC19, "2026-12-19-nhl-plan-a-expansion", EARLY)
    extra = hb.archived(hb.DEC19, "2026-12-20-nhl-plan-a-80", LAST)
    second = hb.archived(hb.DEC20, "2026-12-21-nhl-plan-a-dec20", SECOND)
    third = json.loads(pinned("../../results/2026-12-21-nhl-native-first-pairs.json", THIRD))
    by_name = index([g for g in games.values() if g["day"] == "2026-12-19"],
                    lambda g: g["away"]+" @ "+g["home"])
    for r in first["added_observations"]:
        if r["market"] == "ML":
            m = r["model"]
            yield record(by_name[r["game"]], m, (r["p_win"], r["p_push"], r["p_loss"]),
                         extra["start"], "run start", hb.VERSIONS[m], "Dec19 expansion", EARLY)
    for m in hb.VERSIONS:
        r = extra["appended"]["ML "+m]
        yield record(games["2026020575"], m, r["p"], extra["start"], "run start",
                     r["version"], "Dec19 supplement", LAST)
    for r in second["rows"]:
        if r["market"] == "ML":
            yield record(games["202602"+r["game_number"]], r["model"], r["probabilities_win_push_loss"],
                         second["source"]["preserved_utc"], "preserved", r["release"], "Dec20 cohort", SECOND)
    for r in third["rows"]:
        if r["market"] == "ML":
            yield record(games[r["id"]], r["model"], r["win_push_loss"], third["source"]["timestamp"],
                         "preserved", r["release"], "Dec21 first pairs", THIRD)


def external(games):
    def ledger(name):
        return hb.ledger(name, hb.publishers.PINS[name+".csv"])
    sources = index([r for r in ledger("puckcast_edition_sources") if r["edition"] == "GAME_DAY"],
                    lambda r: r["day"])
    for r in ledger("puckcast_edition_audit"):
        if r["edition"] == "GAME_DAY" and r["game_id"] in games:
            src = sources[r["day"]]
            assert src["received"] == r["received"]
            yield record(games[r["game_id"]], "PuckCast", (float(r["p_away"]), 0, float(r["p_home"])),
                         r["received"], "received", "GAME_DAY", src["directory"], src["page_sha"])
    meta = index([r for r in ledger("momentum_editions") if r["role"] == "PREGAME"],
                 lambda r: r["game_id"])
    sources = index(ledger("momentum_sources"), lambda r: r["directory"])
    for folder, name, _, digest in SOURCES[:3]:
        src = sources[folder]
        for r in csv.DictReader(pinned(name, digest).decode().splitlines()):
            key = r["game_id"]
            if key == "2026020577":
                continue
            info = meta[key]
            assert info["received"] == src["received"]
            prefix = "momentum_p_" if "momentum_p_home" in r else "p_"
            yield record(games[key], "MomentumNHL", (float(r[prefix+"away"]), 0, float(r[prefix+"home"])),
                         info["received"], "received", info["version"], folder, src["page_sha"])


def summary(rows):
    days = sorted({r["day"] for r in rows})
    for omit in [""]+days:
        for model, targets in hb.SCORES.items():
            sample = [r for r in rows if r["day"] != omit and r["model"] == model]
            scores = {k: mean(r[k] for r in sample) for k in ("home_brier", "away_brier", "home_log", "away_log")}
            if not omit:
                assert tuple(round(scores[k], 6) for k in ("away_brier", "away_log")) == targets
            for metric in ("brier", "log"):
                assert max(abs(r["home_"+metric]-r["away_"+metric]) for r in sample) < 1e-12
            yield dict(omit=omit, model=model, games=len(sample), **scores)


def audit(root):
    if not __debug__:
        raise RuntimeError("Requires assertions")
    pinned("../../decisions/2027-01-01-nhl-paired-loss.md", PLAN)
    pinned("historical_brier.py", "d73ffadcf697c3acc7b9ae2c68d18ed9566c2bc59b87201e18d3744a8baa9d99")
    games = index(hb.prepare(root), lambda g: g["game_id"])
    assert len(games) == 22 and "2026020577" not in games
    panel = index([*native(games), *external(games)], lambda r: (r["game_id"], r["model"]))
    assert set(panel) == {(key, m) for key in games for m in hb.SCORES}
    rows = [panel[k] for k in sorted(panel)]
    return rows, list(summary(rows))


if __name__ == "__main__":
    import sys
    from pathlib import Path
    full, scores = audit(Path(sys.argv[1]))
    write_once("side_audit", render(full))
    write_once("side_audit_scores", render(scores))
