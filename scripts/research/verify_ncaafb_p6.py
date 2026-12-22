"""Independent archive checks for the Phase 6 research handoff. No disk writes."""
import csv
import gzip
import hashlib
import json
import math
from datetime import datetime


def read(path):
    with path.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def stamp(value):
    return datetime.fromisoformat(value.replace("Z", "+00:00"))


def espn(history):
    """Reconcile game identity, venue, outcomes and time against the raw source."""
    count = 0
    for year in (2015, 2016, 2017, 2018, 2019, 2021, 2022, 2023, 2024, 2025):
        schedule = read(history / f"schedule_{year}.csv")
        finals = {r["id"]: r for r in read(history / ("training.csv" if year <= 2022 else "holdout.csv"))}
        for week in [*range(1, 16), "post"]:
            p = history.parent / "sources" / f"{year}_{week}.json.gz"
            raw = gzip.decompress(p.read_bytes())
            if hashlib.sha256(raw).hexdigest() != json.loads(p.with_suffix(".receipt").read_bytes())["sha256"]:
                raise ValueError(p)
            events = {e["id"]: e for e in json.loads(raw)["events"]}
            for g in schedule:
                if int(g["week"]) != (16 if week == "post" else week):
                    continue
                e = events[g["game_id"]]
                c = e["competitions"][0]
                team = {x["homeAway"]: x for x in c["competitors"]}
                a, h = [int(team[x]["score"]) for x in ("away", "home")]
                if (c["neutralSite"] != (g["neutral_site"] == "True")
                        or stamp(g["start_date"]) != stamp(e["date"])
                        or not e["status"]["type"]["completed"]
                        or (g["a"], g["h"]) != tuple("t" + team[x]["team"]["id"] for x in ("away", "home"))):
                    raise ValueError(g["game_id"])
                if week == "post":
                    r = finals[g["game_id"]]
                    if (a - h, a + h) != (int(r["margin"]), int(r["total"])):
                        raise ValueError("Postseason mismatch")
                elif (a, h) != (float(g["away_points"]), float(g["home_points"])):
                    raise ValueError("Regular-season mismatch")
                count += 1
    return count


def verify(out, run):
    """Reconstruct each priced contract without the scorer, NumPy or the shared pricing code."""
    info = json.loads((out / "receipt.json").read_bytes())
    for path, digest in info["outputs"].items():
        if hashlib.sha256((out / path).read_bytes()).hexdigest() != digest:
            raise ValueError(path)
    model = json.loads((out / "model.json").read_bytes())
    original = read(run / "all.csv")
    record = read(out / "comparison.csv")
    seen = {}
    checked = 0
    for row in record:
        key = row["quote_id"]
        if key in seen:
            raise ValueError("Duplicate price")
        seen[key] = row
        if row["production"] != "NO":
            raise ValueError("Authority change")
        if row["status"] == "BLOCKED":
            if any(row[k] for k in ("p_win", "p_loss", "p_push", "ev", "full_kelly", "adjusted_kelly")):
                raise ValueError("Unexpected blocked values")
            continue
        strength, points = float(row["strength_diff"]), float(row["expected_points_input"])
        for scale in (5, 7.5, 10):
            mass = [0., 0., 0.]
            squared = 0.
            for _, _, _, s, t, m, total in model["support"]:
                physical = 0.
                for direction in (1, -1):
                    weight = math.exp(-((s * direction - strength)**2 + (t - points)**2) / (2 * scale**2))
                    physical += weight
                    line = float(row["line"] or 0)
                    edge = direction * m * (1 if row["side"] == "Away" else -1) + line
                    if row["market"] == "Total":
                        edge = (total - line) * (1 if row["side"] == "Over" else -1)
                    mass[0 if edge > 0 else 1 if edge == 0 else 2] += weight
                squared += physical**2
            if sum(mass)**2 / squared >= 30:
                break
        else:
            raise ValueError("Unsupported sample")
        p, push, loss = [v / sum(mass) for v in mass]
        odds = float(row["odds"])
        b = odds / 100 if odds > 0 else -100 / odds
        ev = p * b - loss
        full = max(0, ev / (b * (1 - push)))
        fields = ("p_win", "p_push", "p_loss", "ev", "full_kelly", "adjusted_kelly")
        for k, v in zip(fields, (p, push, loss, ev, full, 0)):
            if not math.isclose(float(row[k]), v, abs_tol=1e-10):
                raise ValueError((key, k))
        checked += 1
    for r in original:
        row = seen[r["quote_id"]]
        for field in ("tier", "status", "p_win", "p_push", "p_loss", "ev", "conditional_ev",
                      "full_kelly", "adjusted_kelly", "production"):
            if row[r["model_version"] + " " + field] != r[field]:
                raise ValueError((r["quote_id"], field))
    return checked, len(original)

def paired_spreads(data, run, out):
    """Recalculate each historical comparison at its own verified spread price."""
    from .ncaafb_p6 import Model
    from .ncaafb_p6_report import DEC15, context, load_run, quotes, score

    captures = data / "captures"
    model = Model((out / "model.json").read_bytes())
    _, _, _, _, games, table, post, neutral = load_run(run, captures)
    for r in read(run / "paper_settlements.csv"):
        if r["market"] != "Spread" or r["model_version"] != "NCAAFB-KEYAWARE-COHERENT-SLOPE-MLE-SHADOW-v3-20261119":
            continue
        if r["run"] == "postseason_research_20261215_v4":
            cap, digest = "20261215T222321Z_e9d24c", DEC15
        else:
            p, = run.parent.parent.glob("2026-12-*/" + r["run"] + "/run_receipt.json")
            rec = json.loads(p.read_bytes())
            cap, digest = rec["capture"], rec["quotes_sha256"]
        q = quotes(captures / cap, digest)[r["event_id"], r["market"], r["side"]]
        e = post[r["espn_id"]]
        if (q["price_id"] != r["quote_id"] or q["snapshot_as_of_utc"] != r["quote_as_of_utc"]
                or float(q["odds_american"]) != float(r["odds"]) or float(q["line"]) != float(r["line"])
                or stamp(q["received_utc"]) >= stamp(e["start"]) or e["status"] != "STATUS_FINAL"):
            raise ValueError("Unmatched spread")
        f = games[r["event_id"]]
        weights, _ = context(model, table, f, e, neutral[e["espn_id"]])
        result = score(model, weights, q)
        margin = (e["away_points"] - e["home_points"]) * (1 if f["a"] == e["away"] else -1)
        edge = margin * (1 if r["side"] == "Away" else -1) + float(r["line"])
        if r["result"] != ("WIN" if edge > 0 else "LOSS" if edge < 0 else "PUSH"):
            raise ValueError("Incorrect grade")

        def brier(d):
            if edge:
                return (float(d["p_win"]) / (1 - float(d["p_push"])) - (edge > 0)) ** 2

        yield dict(event=r["event_id"], quote_id=r["quote_id"], capture=cap, side=r["side"],
                   outcome=r["result"], v3=brier(r), p6=brier(result))
