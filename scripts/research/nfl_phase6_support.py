"""Experimental score support study. No changes to production probabilities."""
from pathlib import Path
import json
import numpy as np
import pandas as pd

from scripts.research.nfl_phase6 import HISTORY, LAST, delta, digest, earlier, instant, load_csv, require


def index(margin, points, spread, total):
    """Base-three order: home win, home cover, over. Each digit is loss/refund/win."""
    return (9*(1+np.sign(margin))+3*(1+np.sign(margin-spread))+1+np.sign(points-total)).astype(int)


def predict(train, spread, total):
    """Mix paired scores with a 1% product of their team-score marginals."""
    h, a, s, t = train[["home_score", "away_score", "spread_line", "total_line"]].to_numpy().T
    require(len(h) and np.isfinite([spread, total]).all() and np.isfinite([h, a, s, t]).all(), "inputs")
    require(all(((x >= 0) & (x % 1 == 0)).all() for x in (h, a)), "scores")
    w = np.exp(-.5*(((s-spread)/4)**2+((t-total)/5)**2))
    require(w.sum() > 0, "empty kernel")
    w /= w.sum()
    paired = np.bincount(index(h-a, h+a, spread, total), weights=w, minlength=27)
    ph, pa = [np.bincount(x.astype(int), weights=w) for x in (h, a)]
    home, away = np.ogrid[:len(ph), :len(pa)]
    cells = index(home-away, home+away, spread, total)
    product = np.bincount(cells.ravel(), weights=np.outer(ph, pa).ravel(), minlength=27)
    mixed = .99*paired+.01*product
    require(np.allclose([paired.sum(), mixed.sum()], 1, atol=1e-12, rtol=0), "mass")
    return paired, mixed


def review(games, seasons):
    rows, missed = [], []
    for season in seasons:
        train = earlier(games, season)
        for r in games[games.season == season].itertuples():
            p, q = predict(train, r.spread_line, r.total_line)
            k = index(r.result, r.total, r.spread_line, r.total_line)
            if p[k] == 0:
                missed.append(dict(game=r.game_id, revised=float(q[k])))
            rows.append((f"{season}-{r.week}", p[k], q[k]))
    groups, base, revised = zip(*rows)
    base, revised, groups = map(np.asarray, (base, revised, groups))
    supported = base > 0
    require((revised[supported] > 0).all(), "lost support")
    return dict(n=len(rows), misses=missed, remaining=int(sum(revised == 0)),
                mean_unfloored_loss=float(-np.log(revised).mean()) if (revised > 0).all() else None,
                supported_n=int(supported.sum()),
                supported_loss_delta=delta(np.log(base[supported])-np.log(revised[supported]), groups[supported]))


def experiment(data, evidence):
    """Reproduce only from the previously audited run and the pinned historical scores."""
    root = Path(data)/"daily/NFL/2026-W15"/LAST
    history, sheet = root/"inputs/games_snapshot.csv", root/"betsheet.csv"
    require(digest(history) == HISTORY and digest(sheet) == evidence["sheet"]
            and digest(root/"inputs/board_raw.csv") == evidence["capture"]
            and digest(root/"manifest.json") == evidence["manifest"], "source identity")
    g = pd.read_csv(history, low_memory=False).query("season>=2016 and game_type=='REG' and week>=8")
    train = earlier(g, 2026)
    require(g.game_id.is_unique and (train.home_score-train.away_score == train.result).all()
            and (train.home_score+train.away_score == train.total).all(), "scores")
    manifest = json.loads((root/"manifest.json").read_text())
    cap = Path(manifest["inputs"]["capture_quotes_csv"]["path"])
    require(digest(cap) == evidence["capture"], "receipt")
    meta = {a["attempt_id"]:a for a in (json.loads(p.read_text()) for p in cap.parent.glob("*.meta.json"))}
    raw = {("BOVADA:"+r["price_id"]):r for r in load_csv(cap) if r["price_id"]}
    boards = {}
    for r in load_csv(sheet):
        if r["release_role"] != "CHAMPION" or r["side"] not in ("Home", "Over"):
            continue
        require(r["quote_status"] == "OFFERED_PREGAME" and instant(r["quote_as_of_utc"]) <
                instant(r["start_time_utc"]), "pregame")
        q = raw[r["quote_id"]]
        a = meta[q["source_attempt_id"]]
        require(a["url"] and a["outcome"] == "OK" and digest(cap.parent/a["body_file"]) == a["body_sha256"]
                and a["snapshot_as_of_utc"] == q["snapshot_as_of_utc"] == r["quote_as_of_utc"]
                and instant(q["snapshot_as_of_utc"]) <= instant(a["received_utc"]) <= instant(manifest["finished_utc"])
                < instant(q["start_utc"]) and q["start_utc"] == r["start_time_utc"]
                and a["cdn_age_seconds"] <= 900 and q["market_id"] and q["outcome_id"]
                and all(q[k] == r[k] for k in ("event_id", "market", "side", "quote_status"))
                and float(q["odds_american"]) == float(r["american_odds"])
                and (not q["line"] and not r["line"] or float(q["line"]) == float(r["line"])), "raw quote")
        key = "2026_15_"+r["away"]+"_"+r["home"]
        quotes = boards.setdefault(key, {})
        require(r["market"] not in quotes, "duplicate")
        quotes[r["market"]] = {k:r[k] for k in ("quote_id", "quote_as_of_utc", "line", "american_odds",
                                                "side", "event_id", "start_time_utc")}
    require(len(boards) == 15, "slate")
    locked = {}
    for game, quotes in sorted(boards.items()):
        require(set(quotes) == {"Moneyline", "Spread", "Total"} and
                len({(r["event_id"], r["quote_as_of_utc"], r["start_time_utc"]) for r in quotes.values()}) == 1
                and g.loc[g.game_id == game, "result"].isna().tolist() == [True], "board")
        p, q = predict(train, -float(quotes["Spread"]["line"]), float(quotes["Total"]["line"]))
        locked[game] = dict(quotes=quotes, paired=p.tolist(), mixed=q.tolist())
    require(len({b["quotes"]["Spread"]["event_id"] for b in locked.values()}) == 15, "events")
    return dict(scope="RESEARCH_ONLY", history=HISTORY, run=LAST, source=evidence, locked=locked,
                historical=review(g, range(2020, 2026)), retrospective_2026=review(g[g.result.notna()], [2026]))


if __name__ == "__main__":
    import sys
    evidence = json.loads((Path(__file__).resolve().parents[2]/
                           "docs/research/nfl/2026-12-18-phase6.json").read_text())["observed"]["sources"][LAST]
    print(json.dumps(experiment(sys.argv[1], evidence), sort_keys=True, allow_nan=False, indent=2))
