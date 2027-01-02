"""A7/A12. Aggregate checks of pinned December research exports before grading."""
import hashlib
import json
import zipfile
from pathlib import Path

import numpy as np
import openpyxl
import pandas as pd


def check(ok, reason):
    if not ok:
        raise ValueError(reason)


def sheet(w, key):
    rows = w[key].values
    return pd.DataFrame(rows, columns=next(rows))


def audit(folder, repo=Path(".")):
    pins = json.loads((repo / "docs/research/implementations/2026-12-19-ncaabb-midnight-pins.json").read_text())
    prior = repo / "tests/golden/fixtures/NCAABB_V4_20261101/expected/prior_2026_ratings.csv"
    check(hashlib.sha256(prior.read_bytes()).hexdigest() ==
          "e1e3cc4dbef8a08b30154e0d68069df1a3ea9966854ecd9808e00889acb16efa", "prior")
    r = pd.read_csv(prior).set_index("team_id", verify_integrity=True)
    boards, runs, cases = [], [], {}
    for name, pin in sorted(pins.items()):
        path = folder / name
        check(hashlib.sha256(path.read_bytes()).hexdigest() == pin, name)
        if path.suffix == ".json":
            doc = json.loads(path.read_text())
            board = pd.DataFrame(doc["board"])
            ids = {m: {c["Game ID"] for c in doc["allContracts"] if c["Model"] == m}
                   for m in ("V4", "V5")}
            check(ids["V4"] == ids["V5"] == set(board.game_id), "contract ID coverage")
            boards.append(board)
        elif path.suffix == ".xlsx":
            w = openpyxl.load_workbook(path, read_only=True)
            if "Board inputs" in w:
                cases["fix"] = sheet(w, "Board inputs")
            else:
                meta = dict(sheet(w, "Provenance").iloc[:, :2].values)
                check("unverified" in meta["Quote"].lower(), "candidate timing")
                cases["candidate_n"] = len(sheet(w, "Match board"))
            w.close()
        elif path.suffix == ".zip":
            with zipfile.ZipFile(path) as z:
                def read(suffix, cols=None):
                    key, = [k for k in z.namelist() if k.endswith(suffix)]
                    return pd.read_csv(z.open(key), usecols=cols)
                board = read("reference.csv")
                keys = ["game_id", "market"]
                v = read("v4.csv", keys + ["selected_probability"])
                shadow = read("v5pred.csv", keys + ["quote_timestamp_utc", "scored_timestamp_utc",
                              "data_cutoff_timestamp_utc", "start_time_utc", "v4_selected_probability",
                              "primary_shadow_p_positive", "freeze_name", "authoritative_version"])
            d = v.merge(shadow, on=keys, validate="one_to_one")
            check(len(d) == len(v) == len(shadow) == len(board)*3 and
                  set(d.game_id) == set(board.game_id) and d.groupby("game_id").size().eq(3).all(),
                  "market mapping")
            check(d.authoritative_version.eq("V4_PRODUCTION_CANDIDATE").all() and
                  d.freeze_name.eq("NCAABB_V5_PROSPECTIVE_FREEZE_2026").all(), "version")
            check(np.allclose(d.selected_probability, d.v4_selected_probability, atol=1e-9, rtol=0),
                  "V4 selected probability")
            tip = pd.to_datetime(d.start_time_utc, utc=True)
            score = pd.to_datetime(d.scored_timestamp_utc, utc=True)
            check(score.notna().all(), "score")
            date = board.game_date.iloc[0]
            if date == "2026-12-08":
                cases[name] = set(board.game_id)
            else:
                boards.append(board)
            runs.append(dict(source=name, date=date, games=len(board), markets=len(d),
                             primary_shadow_present=d.primary_shadow_p_positive.count(),
                             quote_time=d.quote_timestamp_utc.count(), scored=score.count(),
                             cutoff_equals_score=d.data_cutoff_timestamp_utc.eq(d.scored_timestamp_utc).sum(),
                             before_tip=(score < tip).sum(), at_or_after=(score >= tip).sum(),
                             missing_tip=tip.isna().sum()))
    x = pd.concat(boards, ignore_index=True)
    x = x.mask(x.eq(""))
    check(x.game_id.is_unique, "board keys")
    # Mixed numeric and text team IDs otherwise hide the Dec 12 overlap.
    for side in ("away", "home"):
        x[side+"_id"] = pd.to_numeric(x[side+"_id"]).astype("Int64").astype(float)
    key = ["game_date", "away_id", "home_id"]
    repeated = x[x.duplicated(key, keep=False)]
    check(len(repeated) == 10 and repeated.game_date.eq("2026-12-12").all(), "overlap")
    verify = ["start_time_utc", "away_team", "home_team", "rating_asof_date"]
    for side in ("away", "home"):
        for k in ("srs", "osrs", "def_allowance"):
            values = pd.to_numeric(repeated[side+"_"+k+"_pregame"])
            ranges = values.groupby([repeated[c] for c in key]).agg(["min", "max"])
            check(values.notna().all() and (ranges["max"]-ranges["min"]).le(1e-9).all(),
                  "conflicting ratings")
    check(repeated.start_time_utc.notna().all() and
          repeated.groupby(key)[verify].nunique(dropna=False).eq(1).all().all(), "overlap conflict")
    counts = x.groupby("game_date").size()
    x = x.drop_duplicates(key)
    check(x.game_id.is_unique and not x.duplicated(["game_date", "away_id", "home_id"]).any(),
          "board duplicates")
    for name in pins:
        if name.endswith(".zip") and "20261208" in name:
            check(cases[name] == set(x.loc[x.game_date.eq("2026-12-08"), "game_id"]), "December 8")
    original = x[x.game_date.eq("2026-12-15")].set_index("game_id").start_time_utc
    fixed = cases["fix"].set_index("game_id", verify_integrity=True).start_time_utc
    check(original.sort_index().equals(fixed.sort_index()), "Dec 15 UTC comparison")
    check(cases["candidate_n"] == 30, "Dec 18")
    check(x.capture_state.eq("unverified").all() and x.rating_asof_date.eq("2026-10-31").all()
          and x.rating_max_result_date.eq("2026-04-07").all(), "snapshot context")
    rows = []
    for date, g in x.groupby("game_date"):
        ids, differences, slopes = [], [], []
        for side in ["away", "home"]:
            team = pd.to_numeric(g[side+"_id"])
            ids.extend(team.dropna())
            slopes.append(g[side+"_srs_slope_28d"].count())
            for metric in ["srs", "osrs", "def_allowance"]:
                ref = team.map(r[metric])
                stored = pd.to_numeric(g[side+"_prior_"+metric])
                live = pd.to_numeric(g[side+"_"+metric+"_pregame"])
                check(ref.isna().equals(team.isna()) and ref.isna().equals(stored.isna())
                      and np.allclose(stored, live, rtol=0, atol=0, equal_nan=True), "rating coverage or carry-forward")
                differences.extend((ref-stored).abs().dropna())
        check(max(differences) <= 1e-9, "rating mismatch")
        rows.append(dict(date=date, week=int(g.season_week.iloc[0]), records=counts[date], games=len(g),
                         unique_teams=len(set(ids)), mapped_slots=len(ids), cells=len(differences),
                         max_abs_error=max(differences), slope_slots=sum(slopes),
                         utc_tip=g.start_time_utc.count(), unverified=g.capture_state.eq("unverified").sum()))
    return pd.DataFrame(rows), pd.DataFrame(runs).sort_values("date")
