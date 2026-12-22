"""Isolated first-postseason outcome study. No production registration or wagering."""
from collections import Counter, defaultdict
from itertools import product
import json
import math
import os
from pathlib import Path
import sys

import numpy as np
import pandas as pd
from scipy.special import expit

from . import bowl_candidates as r1
from .ncaafb_p6 import TRAIN, TEST, ratings, read, sha, stamp
from .ncaafb_p6_report import load_run, now, write
from .ncaafb_p7_forward import fixture

VERSION = "NCAAFB_POSTSEASON_W8_ACTIVE_V1_20261220"
PP = "NCAAFB-W8PLUS-SPREAD-PARTIAL-POOLING-V2-20261028"
HISTORY = "5d1f6df9ed21e282c7f95b28acfe560adb426ad3a2d1936c471e60a8e26fff03"
BOARD = "3924ef94ae5edc0b343542230dde0f45694ee2dd83a607c327f79f701d9f417e"
BOWLS = "7833415783c0ff78cf704149895fc9c95fbdfa1234fc62055732c79b9fe33b13"
LOCK = "c469dcf1ce1498920bdef2797ac95e05f7403af9fc574581e34aa3d50be3c10b"
MODELS = ("r1", "strength", "active")


def require(ok, message):
    if not ok:
        raise ValueError(message)


def save(path, obj):
    with path.open("x", encoding="utf8") as f:
        json.dump(obj, f, indent=2, allow_nan=False)


def load(path, digest):
    require(sha(path) == digest, "Changed " + path.name)
    return json.loads(path.read_bytes())


def trend(points):
    require(len(points) >= 4, "Missing fourth weekly observation")
    return float(np.dot(points[-4:], [-.3, -.1, .1, .3]))


def panel(schedule, cutoff):
    prior = [r for r in schedule if int(r["week"]) < 16]
    targets = [r for r in schedule if int(r["week"]) == 16]
    require(len({r["game_id"] for r in schedule}) == len(schedule), "Duplicate game")
    require(targets and len(prior) + len(targets) == len(schedule), "Unrecognized season")
    for g in targets:
        require(g["actual_phase"] == "postseason" and g["completed"] == "False"
                and not g["away_points"] and not g["home_points"] and stamp(g["start_date"]) > cutoff,
                "Unmasked or early target")
    require(all(g["actual_phase"] in ("regular", "championship") and g["completed"] == "True"
                for g in prior), "Invalid prior game")
    weeks = defaultdict(list)
    tables = {}
    for week in range(4, 16):
        tables[week] = ratings([r for r in prior if int(r["week"]) <= week], cutoff)
        played = {r[t] for r in prior if int(r["week"]) == week for t in ("a", "h")}
        for team in played:
            if team in tables[week]:
                weeks[team].append(week)
    return weeks, tables


def features(info, a, h, neutral):
    weeks, tables = info
    require(type(neutral) is bool and a != h, "Invalid matchup")
    active, calendar = [], []
    for team in (a, h):
        active.append(trend([tables[w][team][0] for w in weeks[team]]))
        calendar.append(trend([tables[w][team][0] for w in range(12, 16)]))
    return dict(srs=float(tables[15][a][0] - tables[15][h][0] - (0 if neutral else 2.5)),
                slope=calendar[0] - calendar[1], active=active[0] - active[1],
                away_weeks="/".join(map(str, weeks[a][-4:])), home_weeks="/".join(map(str, weeks[h][-4:])))


def historic(folder, pins, train):
    file = "training.csv" if train else "holdout.csv"
    rows = read(folder / file, pins[file])
    require(len(rows) == len({r["id"] for r in rows}) == (274 if train else 119), "Wrong cohort")
    for year in TRAIN if train else TEST:
        name = f"schedule_{year}.csv"
        schedule = read(folder / name, pins[name])
        target = {g["game_id"]: g for g in schedule if g["week"] == "16"}
        cohort = [r for r in rows if int(r["year"]) == year]
        require(set(target) == {r["id"] for r in cohort}, "Historical roster changed")
        info = panel(schedule, stamp(cohort[0]["cutoff"]))
        for r in cohort:
            game = target[r["id"]]
            f = features(info, game["a"], game["h"], {"True": True, "False": False}[game["neutral_site"]])
            require(all(abs(f[k] - float(r[k])) < 1e-8 for k in ("srs", "slope")), "R1 feature drift")
            # Preserve the exact serialized R1 doubles after the independent feature check.
            f.update(srs=float(r["srs"]), slope=float(r["slope"]))
            r.update(f)
    return rows


def fit(rows, source):
    train = pd.DataFrame(rows).astype({"srs": float, "margin": float, "total": float,
                                      "year": int, "pfpa": float})
    require(set(train.year) == set(TRAIN) and len(train) == 274, "Invalid training years")
    models = {}
    for name, signal in zip(MODELS, (train.slope, 0., train.active)):
        par = r1.fit(train.assign(slope=signal))
        if name == "r1":
            require(source["version"] == r1.VERSION and source["production"] == "NO", "R1 identity")
            for key in ("margin", "win"):
                require(np.allclose(par[key], source[key], atol=1e-8, rtol=0), "R1 fit drift")
            par = source
        models[name] = {key: par[key] for key in ("margin", "win")}
    return dict(version=VERSION, production="NO", r1=r1.VERSION, years=list(TRAIN), models=models,
                method="R1 margin and win fits with last four played weekly SRS observations",
                scope="FIRST_POSTSEASON_ONLY", training_rows=len(rows))


def predict(f, params):
    require(params["production"] == "NO" and params["version"] == VERSION, "Invalid release")
    out = {}
    for name, x in zip(MODELS, (f["slope"], 0., f["active"])):
        coef = params["models"][name]
        out[name + "_margin"] = float(np.dot(coef["margin"], [f["srs"], x]))
        out[name + "_win"] = float(expit(np.dot(coef["win"], [f["srs"], x])))
    return out


def losses(row, name):
    margin = float(row["margin"])
    win = int(margin > 0)
    p = row[name + "_win"]
    return np.array([abs(row[name + "_margin"] - margin), (p - win)**2,
                     -math.log(p if win else 1-p), p - win])


def summarize(rows, names=MODELS):
    return {n: dict(zip(("mae", "brier", "log_loss", "win_bias"),
                        np.mean([losses(r, n) for r in rows], axis=0).tolist())) for n in names}


def evaluate(rows, params):
    for r in rows:
        r.update(predict(r, params))
        for field in ("win", "margin"):
            require(abs(r["r1_" + field] - float(r["pred_" + field])) < 1e-9, "R1 holdout drift")
    groups = {y: [r for r in rows if int(r["year"]) == y] for y in TEST}
    deltas = {y: [losses(r, "active") - losses(r, "r1") for r in g] for y, g in groups.items()}
    resamples = [np.mean([v for y in sample for v in deltas[y]], axis=0)
                 for sample in product(TEST, repeat=3)]
    return dict(games=len(rows), metrics=summarize(rows), years={y: summarize(g) for y, g in groups.items()},
                active_minus_r1_range=dict(zip(("mae", "brier", "log_loss", "win_bias"),
                                               np.array([np.min(resamples, 0), np.max(resamples, 0)]).T.tolist())))


def implied(odds):
    v = float(odds)
    require(math.isfinite(v) and abs(v) >= 100, "Invalid price")
    return 1 / (1 + (v / 100 if v > 0 else -100 / v))


def market(away, home, spread):
    a, h = implied(away), implied(home)
    return dict(book_win=a/(a+h), book_margin=-float(spread))


def first_game(event, schedule):
    teams = {event["away"], event["home"]}
    return not any(stamp(other["start"]) < stamp(event["start"]) and
                   teams.intersection((other["away"], other["home"])) for other in schedule.values())


def reference(z, slope, away_line):
    if abs(z) < 1.243:
        return "BELOW_Z"
    away = slope > 0
    return ("Away" if away else "Home") if (away_line if away else -away_line) > 0 else "NOT_UNDERDOG"


def compare_current(run, loaded, params):
    receipt, ledger, quotes, mapping, targets, _, schedule, venues = loaded
    info = panel(read(run / "model_input.csv"), stamp(receipt["feature_cutoff"]))
    espn = {e["id"]: e for e in json.loads((run / "espn_bowls.json").read_bytes())["events"]}
    cache = {r["game_id"]: r for r in read(run / "features.csv")}
    for row in ledger:
        if row["model_version"] != PP or row["side"] != "Away":
            continue
        eid, key = row["espn_id"], row["event_id"]
        event = schedule[eid]
        game = targets[mapping[row["tip"], row["matchup"]]]
        require(event["state"] == "pre" and stamp(event["start"]) == stamp(row["start_utc"])
                and row["matchup_status"] == "CONFIRMED" and
                {game["a"], game["h"]} == {event["away"], event["home"]}, "Invalid current event")
        require((game["a"], game["h"]) == (event["away"], event["home"]) or venues[eid], "Venue conflict")
        raw = cache[game["game_id"]]
        f = features(info, game["a"], game["h"], venues[eid])
        require(abs(f["slope"] - float(raw["slope_diff"])) < 1e-8, "Calendar slope mismatch")
        cohort = first_game(event, schedule)
        team_ids = fixture(espn[eid])
        require(event["away"] == game["a"], "Verify book order before locking")
        require(stamp(espn[eid]["date"]) == stamp(row["start_utc"]), "Kickoff conflict")
        source = [quotes[key, m, side] for m in ("Moneyline", "Spread") for side in ("Away", "Home")]
        require(all(q["quote_status"] == "OFFERED_PREGAME" and q["live"] == "0" and
                    q["price_id"] and stamp(q["snapshot_as_of_utc"]) <= stamp(q["received_utc"])
                    <= stamp(receipt["selection_utc"]) < stamp(q["start_utc"]) for q in source), "Invalid quote")
        ml, home, line, opponent = source
        require(float(line["line"]) == -float(opponent["line"]), "Inconsistent lines")
        gate = reference(float(raw["z"]), f["slope"], float(line["line"]))
        originals = [r for r in ledger if r["event_id"] == key and r["model_version"] == PP]
        require(len(originals) == 2 and all((r["side"] == gate) == bool(r["p_win"] or r["conditional_probability"])
                                           for r in originals), "PP reference mismatch")
        yield dict(event_id=key, espn_id=eid, matchup=row["matchup"], start_utc=row["start_utc"],
                   status="FORECAST" if cohort else "BLOCKED_REPEAT_POSTSEASON", production="NO",
                   away_id=team_ids[0], home_id=team_ids[1], release=VERSION,
                   pp_reference=gate, pp_z=raw["z"], **f, **market(ml["odds_american"], home["odds_american"], line["line"]),
                   **(predict(f, params) if cohort else {}))


def compare_december(run, locked, schedule, venues, params):
    sample = read(locked / "bowls.csv", BOWLS)
    info = panel(read(run / "model_input.csv"), stamp(json.loads((run/"run_receipt.json").read_bytes())["feature_cutoff"]))
    targets = {r["game_id"]: r for r in read(run / "model_input.csv") if r["week"] == "16"}
    for eid in sorted({r["event_id"] for r in sample}):
        group = {(r["market"], r["side"]): r for r in sample if r["event_id"] == eid}
        a, h = group["Moneyline", "Away"], group["Moneyline", "Home"]
        g, ev = targets[eid], schedule[a["espn_id"]]
        require(ev["state"] == "post" and first_game(ev, schedule) and
                {g["a"], g["h"]} == {ev["away"], ev["home"]}, "December roster")
        off = 1 if g["a"] == ev["away"] else -1
        require(off == 1 or venues[a["espn_id"]], "December venue conflict")
        margin = off*(ev["away_points"] - ev["home_points"])
        require(margin == int(a["margin"]) and len(group) == 6, "December grade mismatch")
        f = features(info, g["a"], g["h"], venues[a["espn_id"]])
        yield dict(event_id=eid, espn_id=a["espn_id"], matchup=a["description"], margin=margin,
                   **f, **predict(f, params), **market(a["odds"], h["odds"], group["Spread", "Away"]["line"]))


def run_study(root, out):
    start = now()
    folder = root / "research_20261218/validation"
    pins = load(folder / "research_receipt.json", HISTORY)["files"]
    locked = root / "phase7_20261219/commitment"
    lock = load(locked / "lock.json", LOCK)
    roster = {r["espn_id"]: r for r in read(locked / "forward.csv", lock["hashes"]["forward.csv"])}
    run = root / "2026-12-20/20261220T135033Z_24fd1e67"
    load(run / "run_receipt.json", BOARD)
    loaded = load_run(run, root.parents[1] / "captures")
    out.mkdir(exist_ok=False)
    params = fit(historic(folder, pins, True), load(folder / "parameters.json", pins["parameters.json"]))
    save(out / "parameters.json", params)
    digest = sha(out / "parameters.json")
    frozen = now()
    params = load(out / "parameters.json", digest)
    test = historic(folder, pins, False)
    summary = evaluate(test, params)
    december = list(compare_december(run, locked, loaded[6], loaded[7], params))
    current = list(compare_current(run, loaded, params))
    valid = [r for r in current if r["status"] == "FORECAST"]
    require(len(december) == 8 and len(current) == len({r["espn_id"] for r in current}) == 35, "Roster size")
    require(len(valid) == 31 and min(stamp(r["start_utc"]) for r in valid) > stamp(now()), "Forward cutoff")
    for r in valid:
        original = roster[r["espn_id"]]
        require(all(r[k] == original[k] for k in ("away_id", "home_id", "start_utc")), "Roster mismatch")
    write(out / "historical.csv", test)
    write(out / "december.csv", december)
    write(out / "forward.csv", valid)
    write(out / "excluded.csv", [r for r in current if r not in valid])
    ids = {r["event_id"] for r in current}
    write(out / "quote_evidence.csv", [r for r in loaded[2].values() if r["event_id"] in ids])
    require(sha(out / "parameters.json") == digest, "Parameters changed")
    save(out / "review.json", dict(historical=summary, december=summarize(december, MODELS + ("book",)),
                                    december_n=len(december), forward_n=len(valid),
                                    original_gate_counts=dict(Counter(r["pp_reference"] for r in current))))
    sealed = now()
    require(stamp(sealed) < min(stamp(r["start_utc"]) for r in valid), "Late seal")
    save(out / "receipt.json", dict(version=VERSION, production="NO", start=start, frozen=frozen, sealed=sealed,
         feature_cutoff=loaded[0]["feature_cutoff"], capture=loaded[0]["capture"],
         source_code={p.name: sha(p) for p in [Path(__file__).with_name(n) for n in
                      ("bowl_candidates.py", "ncaafb_p6.py", "ncaafb_p6_report.py", "ncaafb_p7_forward.py")]},
         source=BOARD, history=HISTORY, original_pp=PP, phase7_lock=LOCK, early_postseason="BLOCKED_UNRECOVERED",
         r1_sha256=pins["parameters.json"], model_sha256=digest, code=sha(Path(__file__)),
         files={p.name: sha(p) for p in out.iterdir()}))


if __name__ == "__main__":
    data = Path(os.environ["NCAAFB_DATA"]).resolve()
    dest = Path(sys.argv[1]).resolve()
    require(not dest.is_relative_to(data) or dest.parent == data / "daily/NCAAFB", "Use a new standalone directory")
    run_study(data / "daily/NCAAFB", dest)
