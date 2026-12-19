"""Provisional Week 15 grades. No database, account or release writes."""
from datetime import datetime, timezone
import json
import math
from pathlib import Path
from types import SimpleNamespace

from gambling.results import espn
from scripts.research.nfl_phase6 import digest, instant, require, score_result

LOCK = "19178557bc467da0a8c1e293b8014788693274f4c566c08fe6cc353e39634429"
MARKETS = ("Moneyline", "Spread", "Total")


def read_capture(path):
    info = json.loads(path.with_suffix(".json").read_bytes())
    body_hash = info.pop("sha256")
    capture = espn.Capture(**info, body=path.read_bytes())
    require(capture.capture_id == path.stem and capture.body_sha256 == body_hash
            and capture.sport == "NFL" and capture.url == espn.scoreboard_url("NFL", capture.requested_date),
            "receipt integrity")
    return capture


def matches(event, obs):
    return (event["espn_event"] == obs.espn_game_id and event["away"] == obs.away_id
            and event["home"] == obs.home_id and event["day"] == obs.game_date
            and obs.start_utc and instant(event["start"]) == instant(obs.start_utc))


def resolve(event, captures):
    """One score per game. Preserve receipt IDs and withhold any disputed result."""
    evidence, scores = [], set()
    final_seen = False
    start = instant(event["start"])
    for cap in sorted(captures, key=lambda c: instant(c.retrieved_utc)):
        if cap.requested_date != event["day"]:
            continue
        rows = [r for r in espn.parse(cap) if r.espn_game_id == event["espn_event"]]
        evidence.append(cap.capture_id)
        if len(rows) != 1 or not matches(event, rows[0]):
            return "BLOCKED_IDENTITY", None, evidence
        r = rows[0]
        if not r.is_final:
            if final_seen or r.completed:
                return "BLOCKED_STATUS", None, evidence
            continue
        if (instant(cap.retrieved_utc) <= start or min(r.home_score, r.away_score) < 0
                or r.status_name != "STATUS_FINAL"):
            return "BLOCKED_FINAL", None, evidence
        final_seen = True
        scores.add((r.home_score, r.away_score))
    if len(scores) > 1:
        return "BLOCKED_CORRECTION", None, evidence
    if not scores:
        return "PENDING", None, evidence
    return "PROVISIONAL", scores.pop(), evidence


def outcome(home, away):
    return SimpleNamespace(result=home-away, total=home+away)


def joint_grade(board, game):
    quotes = board["quotes"]
    digits = [1+score_result(dict(quotes[m], market=m), game) for m in MARKETS]
    cell = 9*digits[0]+3*digits[1]+digits[2]
    output = {}
    for model in ("paired", "mixed"):
        p = board[model]
        require(len(p)==27 and all(0 <= v <= 1 for v in p)
                and abs(math.fsum(p)-1)<1e-12, "distribution")
        refunds = {}
        for i, m in enumerate(MARKETS):
            if i and not float(quotes[m]["line"]).is_integer():
                continue
            mass = math.fsum(v for j,v in enumerate(p) if j//(9,3,1)[i]%3 == 1)
            refunds[m] = (mass-int(digits[i]==1))**2
        output[model] = dict(cell=cell, probability=p[cell], refund_brier=refunds)
    return output


def summarize(grades):
    result = {}
    for model in ("paired", "mixed"):
        probs = [g[model]["probability"] for g in grades]
        zeros = probs.count(0)
        loss = None if not probs else "INFINITE" if zeros else -math.fsum(map(math.log, probs))/len(probs)
        rates = {}
        for market in MARKETS:
            values = [g[model]["refund_brier"][market] for g in grades if market in g[model]["refund_brier"]]
            rates[market] = dict(n=len(values), brier=math.fsum(values)/len(values) if values else None)
        result[model] = dict(n=len(probs), unsupported=zeros, mean_log_loss=loss, refunds=rates)
    differences = [math.log(g["paired"]["probability"])-math.log(g["mixed"]["probability"])
                   for g in grades if g["paired"]["probability"] and g["mixed"]["probability"]]
    result["common"] = dict(n=len(differences), mixed_minus_paired=math.fsum(differences)/len(differences)
                            if differences else None)
    return result


def evaluate(root, fetch=False):
    folder = root/"pregame-event-lock"
    index = folder/"week15-events.json"
    require(digest(index)==LOCK, "event lock")
    lock = json.loads(index.read_bytes())
    require(digest(root/"cohort.json")==lock["cohort_sha256"] and
            digest(root/"locked-support.json")==lock["locked_sha256"], "forecast lock")
    events = lock["events"]
    boards = json.loads((root/"locked-support.json").read_bytes())["locked"]
    cohort = json.loads((root/"cohort.json").read_bytes())
    require(len(events)==15 and events.keys()==boards.keys(), "population")
    for key,event in events.items():
        cap = read_capture(folder/(event["capture_id"]+".raw"))
        pre = [r for r in espn.parse(cap) if matches(event,r)]
        require(len(pre)==1 and pre[0].status_name=="STATUS_SCHEDULED" and not pre[0].completed
                and cap.body_sha256==event["sha256"] and cap.requested_date==event["day"]
                and cap.retrieved_utc==event["receipt_utc"] and instant(cap.retrieved_utc)<instant(event["start"]),
                "pregame observation")
        require(all(q["event_id"]==event["bovada_event"] and instant(q["start_time_utc"])==instant(event["start"])
                    for q in boards[key]["quotes"].values()), "board identity")
        require(sum(r["game"]==key for r in cohort)==event["cohort_observations"], "cohort membership")

    receipts = root/"week15-results"
    now = datetime.now(timezone.utc)
    if fetch:
        receipts.mkdir(exist_ok=True)
        for day in sorted({e["day"] for e in events.values() if instant(e["start"]) < now}):
            cap = espn.fetch("NFL", day)
            with (receipts/(cap.capture_id+".raw")).open("xb") as f:
                f.write(cap.body)
            with (receipts/(cap.capture_id+".json")).open("x") as f:
                json.dump(dict({k:v for k,v in vars(cap).items() if k!="body"}, sha256=cap.body_sha256), f)
    captures = [read_capture(p) for p in sorted(receipts.glob("*.raw"))]
    require(all(instant(c.retrieved_utc)<=datetime.now(timezone.utc) for c in captures), "future receipt")
    audit, original, grades = {}, [], []
    for key, event in events.items():
        status, score, ids = resolve(event, captures)
        audit[key] = dict(status=status, receipts=ids, home_away=score)
        if score is None:
            continue
        game = outcome(*score)
        grade = joint_grade(boards[key], game)
        grades.append(grade)
        audit[key]["experiment"] = grade
        for row in cohort:
            if row["game"] != key:
                continue
            y = score_result(row, game)
            original.append(dict(game=key, role=row["role"], market=row["market"], quote=row["quote"],
                                 result=y, decisive_brier=(row["p"]-int(y>0))**2 if y else None,
                                 market_brier=(row["market_p"]-int(y>0))**2 if y else None))
    return dict(scope="WEEK15_REMAINING_RESEARCH_ONLY", event_lock=LOCK, audit=audit, joint=summarize(grades),
                original=original, unresolved_forecasts=11-len(original), prospective_admission=False,
                production_authority=False)


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("--fetch", action="store_true")
    args = parser.parse_args()
    require(not any((p/".git").exists() for p in [args.root.resolve(), *args.root.resolve().parents]),
            "private folder required")
    result = evaluate(args.root, args.fetch)
    target = args.root/("week15-grades-"+datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")+".json")
    with target.open("x") as f:
        json.dump(result, f, sort_keys=True, allow_nan=False, indent=2)
    print(target)
