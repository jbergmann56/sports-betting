"""Read-only NFL Phase 6 evaluation. No account access, fitting of live releases or registry writes."""
from collections import Counter
from datetime import datetime
from hashlib import sha256
from pathlib import Path
from contextlib import closing
import csv
import io
import json
import sqlite3
import zipfile

import numpy as np
import pandas as pd

ARCHIVE = "498536495d1f86e5771862bfa8ff60ee2096f8127463d2bfa90a9e63d45a439f"
HISTORY = "54e7eba80afbbc157ad1e987bdbafe8b737be17698ae18909d189d7d860e4dc5"
NFELO = "837b3bfe5894438a5b96e210be3dfbc7dc27185352eb12a5b9ebf9ea4ee961e8"
LAST = "20261219T011116Z"
ID = {"CHAMPION": "NFL_REV2_CAL_SLATE_20261208", "CHALLENGER": "NFL_W8_FULL_SLOPE_SLATE_20261208"}


def require(value, msg):
    if not value:
        raise ValueError(msg)


def digest(p):
    return sha256(p.read_bytes()).hexdigest()


def instant(s):
    d = datetime.fromisoformat(s.replace("Z", "+00:00"))
    require(d.utcoffset() is not None, "missing offset")
    return d


def normalized(a, b):
    def implied(x):
        x = np.asarray(x, float)
        require(np.all(np.abs(x) >= 100), "invalid price")
        return np.where(x > 0, 100, -x) / (100 + np.abs(x))

    p, q = implied(a), implied(b)
    return p / (p + q)


def delta(diff, groups):
    """Paired differences resampled in whole season-week blocks."""
    grouped = pd.DataFrame(dict(d=np.asarray(diff), g=np.asarray(groups))).groupby("g").d.agg(["sum", "size"])
    out = dict(mean=float(np.mean(diff)), blocks=len(grouped))
    if len(grouped) >= 8:
        ix = np.random.default_rng(618).integers(len(grouped), size=(4000, len(grouped)))
        samples = grouped["sum"].to_numpy()[ix].sum(1) / grouped["size"].to_numpy()[ix].sum(1)
        out["interval"] = np.quantile(samples, [.025, .975]).tolist()
    return out


def losses(y, p):
    y, p = np.asarray(y), np.asarray(p)
    require(len(y) and np.isin(y, [0, 1]).all() and ((0 <= p) & (p <= 1)).all(), "invalid observation")
    return (y-p)**2, -np.log(np.maximum(np.where(y, p, 1-p), 1e-9))


def compare(y, p, base, block):
    b, l = losses(y, p)
    bb, ll = losses(y, base)
    return dict(n=len(y), events=int(np.sum(y)), observed=float(np.mean(y)), predicted=float(np.mean(p)),
                reference=float(np.mean(base)), brier=float(b.mean()), reference_brier=float(bb.mean()),
                logloss=float(l.mean()), reference_logloss=float(ll.mean()),
                delta_brier=delta(b-bb, block), delta_logloss=delta(l-ll, block))


def earlier(frame, season):
    history = frame[frame.season < season]
    require(len(history) > 0 and history.season.max() < season, "empty training fold")
    return history


def joint_and_refunds(games, seasons=range(2020, 2026)):
    """Score actual paired football scores under two empirical distributions of prior scores."""
    rows, refunds, unsupported = [], [], []
    for season in seasons:
        train = earlier(games, season)
        margin, total = train.result.to_numpy(), train.total.to_numpy()
        for r in games[games.season == season].itertuples():
            block = f"{season}-{r.week}"
            # Positive nflverse spread_line denotes the home margin needed to cover.
            w = np.exp(-.5 * (((train.spread_line.to_numpy()-r.spread_line)/4)**2
                              + ((train.total_line.to_numpy()-r.total_line)/5)**2))
            w = w/w.sum()
            states = [margin, margin-r.spread_line, total-r.total_line]
            observed = [r.result, r.result-r.spread_line, r.total-r.total_line]
            hit = np.vstack([np.sign(x) == np.sign(y) for x, y in zip(states, observed)])
            correct = hit.all(axis=0)
            if not correct.any():
                unsupported.append(dict(game=r.game_id, spread=r.spread_line, total=r.total_line,
                                        margin=r.result, points=r.total))
            rows.append((block, float(w @ correct), float(correct.mean()), float(np.prod(hit @ w))))
            for i, (market, line) in enumerate(zip(("ML", "Spread", "Total"), (0, r.spread_line, r.total_line))):
                require(float(2*line).is_integer(), "line")
                if line % 1:
                    require(observed[i] != 0, "half point push")
                    continue
                if i:
                    hist_line = train.spread_line if i == 1 else train.total_line
                    eligible = (hist_line % 1 == 0).to_numpy()
                    pooled = ((margin if i == 1 else total) == hist_line.to_numpy())[eligible]
                else:
                    pooled = margin == 0
                refunds.append((market, block, int(observed[i] == 0), float(w @ (states[i] == 0)),
                                (pooled.sum()+.5)/(len(pooled)+1)))
    table = pd.DataFrame(refunds, columns=["market", "block", "y", "p", "ref"])
    blocks, model, control, independent = zip(*rows)

    def log(x):
        return -np.log(np.maximum(x, 1e-9))

    joint = dict(n=len(rows), unsupported=unsupported, zero_support=int(np.sum(np.array(model)==0)),
                 mean_logloss=float(log(model).mean()), prior_only=float(log(control).mean()),
                 product=float(log(independent).mean()), vs_prior=delta(log(model)-log(control), blocks),
                 vs_product=delta(log(model)-log(independent), blocks))
    diagnostics = {k: compare(g.y, g.p, g.ref, g.block) for k, g in table.groupby("market")}
    for market in ("ML", "Spread", "Total"):
        diagnostics.setdefault(market, {"n": 0, "status": "NO_ELIGIBLE_LINES"})
    return joint, diagnostics


def history_study(db, games, nfelo):
    blob = b"".join(x[0] for x in db.execute(
        "SELECT data FROM md_source_file_chunks WHERE sha256=? ORDER BY chunk_no", (ARCHIVE,)))
    require(sha256(blob).hexdigest() == ARCHIVE, "segment archive")
    with zipfile.ZipFile(io.BytesIO(blob)) as z:
        raw = z.read("nfl_week8_full_slope/results/primary2018__reconstructed__candidate_predictions.csv")
    rows = pd.read_csv(io.BytesIO(raw))
    require(not rows.duplicated(["market", "rule", "game_id"]).any(), "duplicate archived prediction")
    detail = {}
    for (market, rule), g in rows.groupby(["market", "rule"]):
        d = g.dropna(subset=["y"])
        detail[market+"/"+rule] = dict(games=len(g), decisive=len(d), gap=float((d.p-d.y).mean()),
                                      delta_brier=float(((d.p-d.y)**2-(d.anchor-d.y)**2).mean()))
    studies = {}
    for market, rule in [("Moneyline", "relative_positive__dog_large"), ("Spread", "relative_positive__underdog")]:
        g = rows[(rows.market == market) & (rows.rule == rule)].dropna(subset=["y"]).copy()
        g["block"] = g.season.astype(str)+"-"+g.week.astype(str)
        folds = []
        for season in range(2022, 2026):
            train = earlier(g, season)
            test = g[g.season == season].copy()
            # Exploratory shrinkage of calibration-in-the-large with 50 zero-residual pseudo cases.
            shift = (train.y-train.p).sum()/(len(train)+50)
            test["candidate"] = np.clip(test.p+shift, 1e-6, 1-1e-6)
            folds.append(test)
        test = pd.concat(folds)
        studies[market+"/"+rule] = dict(original_vs_anchor=compare(g.y, g.p, g.anchor, g.block),
            offset_vs_original=compare(test.y, test.candidate, test.p, test.block))
    aliases = {"OAK":"LV", "LAR":"LA", "SD":"LAC", "STL":"LA", "WSH":"WAS"}
    nfelo = nfelo.copy()
    nfelo["game_id"] = nfelo.game_id.map(lambda k: "_".join(aliases.get(x,x) for x in k.split("_")))
    g = games[games.season >= 2020].merge(nfelo[["game_id","nfelo_home_probability_close"]],
                                               on="game_id", validate="one_to_one")
    g = g.dropna(subset=["nfelo_home_probability_close", "home_moneyline", "away_moneyline"])
    g = g[g.result != 0]
    external = compare(g.result>0, g.nfelo_home_probability_close, normalized(g.home_moneyline, g.away_moneyline),
                       g.season.astype(str)+"-"+g.week.astype(str))
    return dict(input_sha256=sha256(raw).hexdigest(), rows=len(rows), games=rows.game_id.nunique(),
                rules=detail, segment_tests=studies, nfelo_vs_market=external)


def load_csv(path):
    with path.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def score_result(r, game):
    """Return win, refund or loss from an independently supplied final."""
    if pd.isna(game.result) or pd.isna(game.total):
        return None
    require(r["market"] in ("Moneyline", "Spread", "Total"), "unknown market")
    require(r["side"] in (("Over", "Under") if r["market"] == "Total" else ("Home", "Away")), "unknown side")
    if r["market"] == "Total":
        value = (game.total-float(r["line"])) * (1 if r["side"] == "Over" else -1)
    else:
        value = game.result * (1 if r["side"] == "Home" else -1)
        if r["market"] == "Spread":
            value += float(r["line"])
    return int(np.sign(value))


def first_forecasts(items):
    chosen = {}
    for item in sorted(items, key=lambda x: instant(x["time"])):
        k = item["game"], item["market"], item["role"]
        chosen.setdefault(k, item)
    return list(chosen.values())


def december_coverage(runs):
    """Check original score overlap before deduplication. No prospective admission."""
    counts = Counter()
    for rows in runs:
        groups = {}
        for r in rows:
            role = r["release_role"]
            if role not in ID:
                continue
            require(r["model_release_id"] == ID[role], "December release")
            if r["quote_status"] != "OFFERED_PREGAME":
                continue
            pair = groups.setdefault((r["event_id"], r["market"]), {})
            pair.setdefault(role, [])
            if r["p_win"] or r["p_win_given_decisive"]:
                require(not pair[role], "duplicate selection")
                pair[role].append(r)
        for (_, market), pair in groups.items():
            require(set(pair) == set(ID), "missing role")
            a, b = pair["CHAMPION"], pair["CHALLENGER"]
            if a and b:
                x, y = a[0], b[0]
                keys = ("away", "home", "side", "quote_id", "line", "american_odds",
                        "quote_as_of_utc", "score_as_of_utc", "start_time_utc")
                if x["side"] != y["side"]:
                    label = "opposite_sides"
                elif all(x[k] == y[k] for k in keys):
                    label = "same_contract"
                else:
                    label = "different_contract"
            else:
                label = "champion_only" if a else "challenger_only" if b else "neither"
            counts[market+"/"+label] += 1
    return dict(game_market_runs=sum(counts.values()), counts=dict(counts),
                same_contract=sum(n for k,n in counts.items() if k.endswith("/same_contract")),
                prospective_admission=False)


def current(db, data, schedule, freeze=None):
    """Restricted observational diagnostic, never prospective cohort admission."""
    from gambling.pipeline.run_archive import verify
    games = {r.game_id: r for r in schedule[schedule.season == 2026].itertuples()}
    counts, candidates, sources, boards = Counter(), [], {}, {}
    public_runs = []
    sql = """SELECT run_key, run_id, slate_date, betsheet_sha256, capture_sha256 FROM pipeline_runs
             WHERE sport='NFL' AND slate_date in ('2026-W14','2026-W15') AND run_id<=? ORDER BY run_id"""
    for key, run, week, sheet_hash, capture_hash in db.execute(sql, (LAST,)):
        root = data/"daily/NFL"/week/run
        m = json.loads((root/"manifest.json").read_text())
        require(instant(m["started_utc"]) <= instant(m["finished_utc"]), "negative runtime")
        require(m["slate_date"] == week and m["run_id"] == run and verify(root)["status"] == "INTACT", "archive")
        stored = [json.loads(j) for j, in db.execute(
            "SELECT row_json FROM pipeline_sheet_rows WHERE run_key=? ORDER BY row_no", (key,))]
        require(digest(root/"betsheet.csv") == sheet_hash and load_csv(root/"betsheet.csv") == stored, "ledger")
        pin = f"NFL_LIVE_{run}_{week}"
        releases = {x[0] for x in db.execute("SELECT release_id FROM md_run_releases WHERE run_id=?", (pin,))}
        require(releases == set(ID.values()) | {"NFL_REV2_CAL_20261024", "NFL_W8_FULL_SLOPE_20261026"}, "release pins")
        pins = list(db.execute("SELECT stage_path,source_sha256 FROM md_run_inputs WHERE run_id=? ORDER BY stage_path",
                               (pin,)))
        require(len(pins) >= 6, "missing run inputs")
        sources[run] = dict(sheet=sheet_hash, capture=capture_hash, manifest=digest(root/"manifest.json"),
                            pins=len(pins), pin_hash=sha256(json.dumps(pins).encode()).hexdigest())
        counts["ledger"] += len(stored)
        if m["inputs"]["board"]["source_kind"] != "PUBLIC_FEED_CAPTURE":
            counts["manual"] += len(stored)
            continue
        public_runs.append(stored)
        cap = Path(m["inputs"]["capture_quotes_csv"]["path"])
        require(digest(cap) == capture_hash == digest(root/"inputs/board_raw.csv"), "capture")
        raw = {("BOVADA:"+r["price_id"]):r for r in load_csv(cap) if r["price_id"]}
        v1 = {(r["quote_id"], r["model_release_id"]):r for r in load_csv(root/"betsheet_v1.csv")}
        meta = {a["attempt_id"]:a for a in (json.loads(p.read_text()) for p in cap.parent.glob("*.meta.json"))}
        baseline = m["inputs"]["nfelo"]
        if isinstance(baseline, dict):
            require(digest(root/"inputs/nfelo_games.csv") == baseline["sha256"], "nfelo")
        for r in stored:
            role = r["release_role"]
            if role not in ID:
                counts["shadow"] += 1
                continue
            require(ID[role] == r["model_release_id"], "wrong release")
            p = r["p_win"] or r["p_win_given_decisive"]
            if not p:
                counts["no_probability"] += 1
                if role != "CHAMPION" or r["side"] not in ("Home", "Over") or r["quote_status"] != "OFFERED_PREGAME":
                    continue
            else:
                counts["numerical"] += 1
            q = raw[r["quote_id"]]
            a = meta[q["source_attempt_id"]]
            require(a["url"] and a["outcome"] == "OK" and digest(cap.parent/a["body_file"]) == a["body_sha256"]
                    and a["snapshot_as_of_utc"] == q["snapshot_as_of_utc"] == r["quote_as_of_utc"]
                    and a["cdn_age_seconds"] <= 900 and q["event_id"] == r["event_id"]
                    and q["market"] == r["market"] and q["side"] == r["side"]
                    and q["market_id"] and q["outcome_id"] and q["quote_status"] == "OFFERED_PREGAME"
                    and q["start_utc"] == r["start_time_utc"]
                    and float(q["odds_american"]) == float(r["american_odds"])
                    and (not q["line"] and not r["line"] or float(q["line"]) == float(r["line"])), "quote")
            stamp = instant(r["score_as_of_utc"] if p else m["started_utc"])
            if not (instant(r["quote_as_of_utc"]) <= instant(a["received_utc"]) <= stamp
                    <= instant(m["finished_utc"]) < instant(q["start_utc"])):
                counts["timing" if p else "board_timing"] += 1
                continue
            opposite = [z for z in raw.values() if z["event_id"] == q["event_id"] and z["market"] == q["market"]
                        and z["side"] != q["side"] and z["source_attempt_id"] == q["source_attempt_id"]
                        and z["quote_status"] == "OFFERED_PREGAME"]
            if len(opposite) != 1:
                counts["no_pair" if p else "board_no_pair"] += 1
                continue
            other = opposite[0]
            if q["line"]:
                require(float(q["line"]) == float(other["line"])*(-1 if q["market"]=="Spread" else 1), "line pair")
            reference = float(normalized(q["odds_american"], other["odds_american"]))
            v = v1[r["quote_id"], ID[role]]
            external = None
            if (isinstance(baseline, dict) and instant(baseline["retrieved_utc"]) <= stamp
                    and v["nfl_baseline_p_win"] and v["nfl_baseline_status"] in
                    ("EXACT_PUBLISHED_SPREAD", "WIN_PUBLISHED_TIE_HANDLING_UNSPECIFIED")
                    and (not r["line"] or float(r["line"]) % 1)):
                external = float(v["nfl_baseline_p_win"])
            game = f"2026_{week[-2:]}_{r['away']}_{r['home']}"
            require(game in games, "unmapped game "+game)
            if role == "CHAMPION" and r["side"] in ("Home", "Over"):
                boards.setdefault((game, r["market"]), dict(game=game, market=r["market"], side=r["side"],
                                                           line=r["line"], reference=reference))
            if not p:
                continue
            candidates.append(dict(game=game, time=r["score_as_of_utc"], role=role, market=r["market"],
                                   tier=r["original_tier"], quote=r["quote_id"], side=r["side"], line=r["line"],
                                   price=r["american_odds"], p=float(p), market_p=reference, nfelo=external))
    picked = first_forecasts(candidates)
    # Lock membership before grades. The digest covers all first choices, including future games.
    frozen = json.dumps(picked, sort_keys=True, allow_nan=False).encode()
    cohort_sha = sha256(frozen).hexdigest()
    if freeze is not None:
        freeze(frozen)
    counts["selected_games"] = len({r["game"] for r in picked})
    counts["final_games"] = len({r["game"] for r in picked if score_result(r, games[r["game"]]) is not None})
    counts["repeat"] = len(candidates)-len(picked)

    def describe(records, ref):
        out = {}
        for row in records:
            row["result"] = score_result(row, games[row["game"]])
        for role in ID:
            for market in ("Moneyline", "Spread", "Total"):
                subset = [r for r in records if r["role"] == role and r["market"] == market]
                final = [r for r in subset if r["result"] in (-1, 1)]
                info = dict(selected=len(subset), pending=sum(r["result"] is None for r in subset),
                            refunds=sum(r["result"] == 0 for r in subset))
                if final:
                    info.update(compare([r["result"]==1 for r in final], [r["p"] for r in final],
                                        [r[ref] for r in final], [r["game"][5:7] for r in final]))
                out[role+"/"+market] = info
        return out

    def identity(r):
        return tuple(r[k] for k in ("game", "market", "side", "quote", "line", "price", "time"))

    refund_check = {}
    for market in ("Moneyline", "Spread", "Total"):
        complete = [r for r in boards.values() if r["market"] == market and score_result(r, games[r["game"]]) is not None]
        eligible = [r for r in complete if not r["line"] or float(r["line"]).is_integer()]
        refund_check[market] = dict(final=len(complete), eligible=len(eligible),
                                     refunds=sum(score_result(r, games[r["game"]]) == 0 for r in eligible))
    shared_sides = set.intersection(*[{identity(r)[:3] for r in candidates if r["role"]==role} for role in ID])
    shared = set.intersection(*[{identity(r) for r in candidates if r["role"]==role} for role in ID])
    require(len(sources) == 17 and LAST in sources and counts["ledger"] == 5136, "source census")
    return dict(sources=sources, cohort_sha256=cohort_sha, counts=dict(counts),
                december_coverage=december_coverage(public_runs),
                shared_same_quote=len(shared), shared_sides=len(shared_sides),
                first_board_refunds=refund_check,
                vs_market=describe(picked, "market_p"), segments=dict(Counter(r["role"]+"/"+r["market"]+"/"+r["tier"]
                                                                            for r in picked)),
                vs_nfelo=describe(first_forecasts([r for r in candidates if r["nfelo"] is not None]), "nfelo"),
                legacy_pairs=db.execute("""select count(*) from (select quote_id from model_scores where sport='NFL'
                    and scored_at_utc <= '2026-12-19T03:25:10+00:00'
                    and model_probability is not null group by quote_id having count(distinct model_role)>1)""").fetchone()[0],
                official_finals=db.execute("""select count(*) from official_game_results where sport='NFL'
                    and observed_utc <= '2026-12-19T03:25:10+00:00' and game_date between '2026-12-10' and '2026-12-18'""").fetchone()[0])


def evaluate(data, freeze=None):
    inputs = data/"daily/NFL/2026-W15"/LAST/"inputs"
    history, external = inputs/"games_snapshot.csv", inputs/"nfelo_games.csv"
    require(digest(history) == HISTORY and digest(external) == NFELO, "source version")
    schedule = pd.read_csv(history, low_memory=False)
    games = schedule.query("2016<=season<=2025 and game_type=='REG' and week>=8")
    require(not games.game_id.duplicated().any() and len(games[games.season>=2020]) == 974
            and (games.home_score-games.away_score == games.result).all()
            and (games.home_score+games.away_score == games.total).all(), "game population")
    joint, refunds = joint_and_refunds(games)
    extra = schedule.query("season==2026 and game_type=='REG' and week>=8 and result==result")
    require(len(extra) == 102 and extra.game_id.is_unique and (extra.home_score-extra.away_score == extra.result).all()
            and (extra.home_score+extra.away_score == extra.total).all(), "2026 outcomes")
    check_joint, check_refunds = joint_and_refunds(pd.concat([games, extra]), [2026])
    with closing(sqlite3.connect((data.resolve()/"gambling.sqlite").as_uri()+"?mode=ro", uri=True)) as db:
        db.execute("BEGIN")
        historical = history_study(db, games, pd.read_csv(external, low_memory=False))
        observed = current(db, data, schedule, freeze)
    return dict(scope="RESEARCH_ONLY", releases=ID, history=HISTORY, nfelo=NFELO, archive=ARCHIVE,
                historical=historical, joint=joint, refunds=refunds, observed=observed,
                season_2026=dict(joint=check_joint, refunds=check_refunds))
