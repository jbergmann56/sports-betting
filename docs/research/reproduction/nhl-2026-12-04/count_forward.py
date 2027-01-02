"""Predeclared historical structural OU comparison. Private verified archives required."""
import csv
import io
import json
import sys
from collections import defaultdict
from datetime import date, datetime, timedelta, timezone
from hashlib import sha256
from pathlib import Path
from zipfile import ZipFile

import numpy as np
import pandas as pd
from threadpoolctl import threadpool_limits

import count_v6_training as count
from day0_forward import HERE, calibration, clustered, holm, local, records
from league_srs_clock import fit as ratings
from nhl_club_clock import index
from oct28_seasonal import probabilities
from price_totals_replay import implied
from selected_game_boards import build as verify_boards

PINS = {
    "../../decisions/2026-12-29-nhl-count-forward-protocol.md": "ccd66db0774d63eca54dc9a0c9334551cb38fca362e8c502508033a84723eabb",
    "selected_game_boards.csv": "11a4f17b90cf8e6d68317e279fc4b329c710a0ff1d4946c5b827c6357cfe65c5",
    "league_srs_clock.csv": "48ec025d74b04e8448101036f4e288bcf56ea53eb6c98ae21ec808c35453247b",
    "all_editions_previous_game_clock.csv": "de6e23aab2c3bb9b5cb4e4cc0e2ac309586b6d4894c61e33f8aea95ae2f62198",
    "gs_v13_receipts.json": "db8a42eca28e8302457b2dcd2aa72cb4427f78160dd719ce116d5d0c42b9929e",
}
VERSIONS = ("EXP", "ONE")


def official(d, receipts):
    index()  # Both clubs, all game IDs, teams and dates against board schedule.
    games = d[d.season_end >= 2023].set_index("game_id").to_dict("index")
    seen = defaultdict(set)
    with ZipFile(HERE/"gs_v13_clubs.zip") as archive:
        for entry in json.loads(receipts):
            club = entry["file"].split("_")[0]
            for g in json.loads(count.checked(archive.read(entry["file"]), entry["sha256"]))["games"]:
                if g["gameType"] not in (2, 3):
                    continue
                r = games[g["id"]]
                assert g["gameState"] == "OFF"
                assert (g["gameDate"], g["startTimeUTC"]) == (r["date"], r["start_time_utc"])
                for side in ("away", "home"):
                    t = g[side+"Team"]
                    assert (t["abbrev"], t["score"]) == (r[side+"_abbr"], r[side+"_goals"])
                seen[g["id"]].add(club)
    assert len(seen) == len(games) == 4198 and all(len(v) == 2 for v in seen.values())


def status(team_ok, late):
    if not team_ok:
        return "BLOCKED_TEAM_AND_LEAGUE" if late else "BLOCKED_TEAM"
    return "BLOCKED_LEAGUE" if late else "ELIGIBLE"


def prior(g, side, history, clock, capture):
    team = g[side+"_abbr"]
    assert clock["team"] == team and len(history) == g[side+"_games_before"]
    last = g[side+"_history_through"]
    if not history:
        assert pd.isna(last) and not clock["previous_game_id"] and clock["timing"] == "NO_PRIOR_IN_SEASON"
        return True
    day, gid, _, _ = history[-1]
    assert day == last < g["date"] and str(gid) == clock["previous_game_id"]
    days = (date.fromisoformat(g["date"])-date.fromisoformat(day)).days
    assert g[side+"_days_since_game"] == days and g[side+"_back_to_back"] == int(days == 1)
    for n in (5, 10):
        for i, metric in enumerate(("gf", "ga"), 2):
            actual = np.mean([row[i] for row in history[-n:]])
            assert abs(actual-g[f"{side}_{metric}_last{n}"]) < 1e-8
    end = datetime.fromisoformat(clock["end_minute_utc"])
    ok = end + timedelta(minutes=1) <= capture
    assert ok == (clock["timing"] == "AFTER_END_MINUTE")
    return ok


def screen(root, d):
    data = {name: local(HERE/name, pin) for name, pin in PINS.items()}
    official(d, data["gs_v13_receipts.json"])
    sides = records(data["selected_game_boards.csv"])
    assert sides == verify_boards(root)
    boards = defaultdict(dict)
    for row in sides:
        if row["market"] == "Total":
            boards[row["game_id"]][row["side"]] = row
    league = {r["game_id"]: r for r in records(data["league_srs_clock.csv"])}
    clocks = {(r["game_id"], r["capture_utc"], r["response_sha256"], r["side"]): r
              for r in records(data["all_editions_previous_game_clock.csv"])}
    assert boards.keys() == league.keys()
    flow = []
    for year in (2023, 2024, 2025):
        def regular(y):
            frame = d[(d.season_end == y) & (d.game_type == "R")]
            return frame.to_dict("records"), sorted(set(frame.home_abbr))
        reg, teams = regular(year)
        prev = ratings(*regular(year-1))
        baseline = np.array([prev["ARI" if team == "UTA" else team] for team in teams])
        history = defaultdict(list)
        for g in d[d.season_end == year].sort_values(["date","game_id"]).to_dict("records"):
            gid = str(g["game_id"])
            if gid in boards:
                o, u = boards[gid]["O"], boards[gid]["U"]
                assert o["market_id"] == u["market_id"] and float(o["handicap"]) == float(u["handicap"])
                assert all(r[k] for r in (o,u) for k in ("book_event_id","market_id","outcome_id","price_id"))
                assert (o["league_date"],o["away"],o["home"]) == (g["date"],g["away_abbr"],g["home_abbr"])
                cap = o["capture_utc"]
                capture = datetime.strptime(cap,"%Y%m%d%H%M%S").replace(tzinfo=timezone.utc)
                c = league[gid]
                current = g["analysis_week"] > 7
                assert g["date"] == g["feature_cutoff_exclusive"] == c["date"] and cap == c["capture_utc"]
                assert c["regime"] == g["srs_input_regime"] == ("current_season_pregame" if current else "previous_season")
                strength = (ratings([r for r in reg if r["date"] < g["date"]], teams, baseline)
                            if current else dict(zip(teams,baseline)))
                passed, openers = [], []
                for side in ("away","home"):
                    team = g[side+"_abbr"]
                    assert g[side+"_srs_source_season"] == year-int(not current)
                    assert abs(g[side+"_model_srs"]-strength[team]) < 1e-8
                    if not history[team]:
                        openers.append(team)
                    clock = clocks[gid, cap, o["response_sha256"], side]
                    passed.append(prior(g,side,history[team],clock,capture))
                assert all(passed) == bool(int(c["team_clock_pass"]))
                flow.append(dict(game_id=g["game_id"], year=year, date=g["date"], population=o["population"],
                                 capture=cap, openers=" ".join(openers), regime=c["regime"],
                                 status=status(all(passed),c["late_games"])))
            for a,b in (("away","home"),("home","away")):
                history[g[a+"_abbr"]].append((g["date"],g["game_id"],g[a+"_goals"],g[b+"_goals"]))
    assert len(flow) == len(boards) == 218
    return flow, boards

def digest(frame):
    return sha256(frame.to_csv(index=True,lineterminator="\n",float_format="%.17g").encode()).hexdigest()


def features(d):
    # Mask scores and both unused price inputs before any feature arithmetic.
    masked = d.assign(home_goals=0,away_goals=0,total_goals=0,
                      day0_total_line=np.nan,day0_fair_over_p=np.nan)
    return count.build(masked).iloc[:,:10]


def train(d, flow):
    d = d.set_index("game_id",drop=False)
    x = features(d)
    fits, forecasts = {}, {}
    for year in (2023,2024,2025):
        ids = [r["game_id"] for r in flow if r["year"] == year and r["status"] == "ELIGIBLE"]
        test = x.loc[ids]
        assert (d.loc[ids,"season_end"] == year).all()
        for version in VERSIONS:
            start = 2022 if version == "EXP" else year-1
            selected = d[d.season_end.between(start,year-1)]
            assert selected.date.max() < d.loc[ids,"date"].min()
            train_x = x.loc[selected.index]
            y = selected.total_goals
            stats, beta, steps = count.fit(train_x,y)
            z = (np.where(test.isna(),stats[:,0],test.to_numpy())-stats[:,1])/stats[:,3]
            mu = np.exp(z@beta[:-1]+beta[-1])
            assert np.isfinite(mu).all() and min(mu)>0
            name = f"NHL-COUNT-STRUCT-{version}-v1/{year}"
            fits[name] = dict(first=start,last=year-1,train_ids=selected.index.tolist(),
                              train_sha256=digest(train_x.assign(goals=y)),target_sha256=digest(test),
                              features=list(x),statistics=["median","center","variance","sd"],
                              transform=stats.tolist(),coefficients=beta[:-1].tolist(),intercept=beta[-1],
                              iterations=steps,alpha=10)
            for gid, value in zip(ids,mu,strict=True):
                forecasts.setdefault(gid,{})[version] = float(value)
                if year == 2023 and version == "ONE":
                    assert value == forecasts[gid]["EXP"]
    return fits, forecasts


def price(s):
    odds = 100 if s == "EVEN" else int(s)
    assert abs(odds) >= 100
    return implied(odds)


def project(flow, boards, forecasts):
    predictions = []
    for r in flow:
        if r["status"] != "ELIGIBLE":
            continue
        gid = r["game_id"]
        sides = boards[str(gid)]
        over, under = (price(sides[s]["american"]) for s in "OU")
        line = float(sides["O"]["handicap"])
        day = date.fromisoformat(r["date"])
        row = dict(**r, week=(day-timedelta(days=day.weekday())).isoformat(),
                   line=line, market=over/(over+under))
        for k, mu in forecasts[gid].items():
            a,b,p = probabilities(mu,line)
            assert 0 < a < 1 and 0 < b < 1 and p >= 0 and abs(a+b+p-1)<1e-12
            assert line.is_integer() or p == 0
            row.update({k+"_mu":mu,k+"_over":a,k+"_under":b,k+"_push":p,k:a/(1-p)})
        predictions.append(row)
    assert len(predictions) == len({r["game_id"] for r in predictions}) == len(forecasts)
    return predictions


def band(p):
    return "below48" if p < .48 else "48to52" if p < .52 else "52plus"


def summarize(rows, group, metrics, bins):
    dec = [r for r in rows if r["total"] != r["line"]]
    weeks = [r["week"] for r in dec]
    y = np.array([float(r["total"] > r["line"]) for r in dec])
    market = np.array([r["market"] for r in dec])
    integer = [r for r in rows if r["line"].is_integer()]
    pushes = len(rows)-len(dec)
    losses = {}
    for k in ("market",*VERSIONS):
        p = np.array([r[k] for r in dec])
        assert len(p) and np.all((p>0)&(p<1))
        losses[k] = -np.where(y,np.log(p),np.log1p(-p))
        intercept,slope = calibration(y,p)
        metrics.append(dict(group=group, model=k,games=len(rows),decisive=len(dec),weeks=len(set(weeks)),
                            integer=len(integer),pushes=pushes,observed_push=pushes/len(integer) if integer else None,
                            expected_push=np.mean([r[k+"_push"] for r in integer]) if integer and k!="market" else None,
                            observed_over=y.mean(),mean_p=p.mean(),bias=np.mean(p-y),
                            brier=np.mean((p-y)**2),log_loss=losses[k].mean(),intercept=intercept,slope=slope))
        if k == "market":
            continue
        for label in ("below48","48to52","52plus"):
            b = np.array([band(q) == label for q in market])
            bins.append(dict(group=group,model=k,band=label,n=int(b.sum()),
                             model_minus_market=np.mean(p[b]-market[b]) if b.any() else None,
                             actual_minus_market=np.mean(y[b]-market[b]) if b.any() else None))
    return losses, weeks


def evaluate(predictions, totals):
    labeled = [dict(r,total=int(totals[r["game_id"]])) for r in predictions]
    main = [r for r in labeled if r["year"] in (2024,2025)]
    metrics, bins, tests = [], [], []
    losses,weeks = summarize(main,"primary",metrics,bins)
    for year in (2023,2024,2025):
        summarize([r for r in labeled if r["year"]==year],str(year),metrics,bins)
    for pop in ("complete_date","partial_date"):
        summarize([r for r in main if r["population"]==pop],pop,metrics,bins)
    for a,b in (("EXP","market"),("ONE","market"),("ONE","EXP")):
        delta = losses[a]-losses[b]
        stats = clustered(delta,weeks)
        tests.append(dict(pair=a+"-"+b,n=len(delta),weeks=len(set(weeks)),fragile=len(set(weeks))<12,
                          mean=delta.mean(),**{k:stats.get(k) for k in ("low","high","omit_min","omit_max","p_raw")}))
    adj = holm({r["pair"]:r["p_raw"] if r["p_raw"] is not None else 1. for r in tests})
    for r in tests:
        r["holm"] = adj[r["pair"]] if r["p_raw"] is not None else None
    return metrics,bins,tests


def table(rows):
    out = io.StringIO()
    w = csv.DictWriter(out,fieldnames=list(rows[0]),lineterminator="\n")
    w.writeheader()
    w.writerows(rows)
    return out.getvalue()


def reports(root):
    if not __debug__:
        raise RuntimeError("Assertions required")
    master = count.inputs(root)[0]
    d = master[master.season_end.between(2022,2025)]
    assert len(d) == 5599 and (d.total_goals == d.home_goals+d.away_goals).all()
    with threadpool_limits(limits=1):
        flow, boards = screen(root,d)
        fits, forecasts = train(d,flow)
        predictions = project(flow,boards,forecasts)
        body = table(predictions)
        manifest = dict(pins=PINS,master=count.MASTER,folds=fits,
                        prediction_sha256=sha256(body.encode()).hexdigest())
        metrics,bins,tests = evaluate(predictions,d.set_index("game_id").total_goals)
    return {"fits.json":json.dumps(manifest,indent=1,allow_nan=False)+"\n","predictions.csv":body,
            "screen.csv":table(flow),"metrics.csv":table(metrics),"bins.csv":table(bins),"tests.csv":table(tests)}


if __name__ == "__main__":
    results = reports(Path(sys.argv[1]))
    for suffix, body in results.items():
        path = HERE/("count_forward_"+suffix)
        if path.exists():
            assert path.read_text(encoding="utf8") == body, path
        else:
            with path.open("x",encoding="utf8",newline="") as f:
                f.write(body)
        print(path.name,sha256(body.encode()).hexdigest())
