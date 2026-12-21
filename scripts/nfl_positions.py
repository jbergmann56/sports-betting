"""Read-only NFL ticket ledger and time-specific exposure. Units are cents unless noted."""
from argparse import ArgumentParser
from collections import Counter, defaultdict
from contextlib import closing
from datetime import datetime, timezone
import json
from pathlib import Path
import sqlite3

from gambling.accounts import sheet_links as sl
from gambling.accounts.ledger import cents
from gambling.betsheets.contract import RESEARCH_AUTHORIZATION
from gambling.pipeline.nfl_v1 import adjusted_kelly
from scripts.nfl_history import FRESH, capture_history, decimal, utc
from scripts.research.nfl_phase8 import REF, check, digest, reconcile

STATES = {"PL":"OPEN", "US":"OPEN", "ST":"SETTLED", "VD":"VOID"}


def state(steps, at):
    status = "NOT_PLACED" if steps[0][0] == "PL" else "UNKNOWN_TICKET_TIME"
    for kind, when, _ in steps:
        if when > at:
            break
        status = STATES[kind]
    return status


def reconcile_steps(steps, risk, expected, net):
    check(steps and risk >= 0, "missing lifecycle or risk")
    placed = steps[0][0] == "PL"
    last, previous, previous_amount, total, corrections = None, None, None, 0, 0
    for kind, when, amount in steps:
        check(previous is None or when >= previous, "lifecycle order")
        if kind == "PL":
            check(last is None and amount == -risk, "duplicate placement or debit mismatch")
        elif kind == "US":
            check(last in ("ST","VD") and amount == -previous_amount, "unbalanced reversal")
            corrections += 1
        else:
            check(kind in ("ST","VD") and last in (None,"PL","US"), "invalid settlement")
            check(amount >= 0 and (kind != "VD" or amount == risk), "refund mismatch")
        total += amount
        last, previous, previous_amount = kind, when, amount
    status = STATES[last] if placed else "PLACEMENT_NOT_COVERED"
    realized = None if STATES[last] == "OPEN" else total - (0 if placed else risk)
    check(status == expected and net == realized, "ticket status or cash drift")
    return dict(corrections=corrections, refund=steps[-1][2] if last=="VD" else None)


def exposure(rows, start, end, at):
    blank = dict(count=None,risk=None,groups=None,flags=None,tickets=None)
    if not start <= at <= end:
        return dict(status="UNKNOWN_COVERAGE", **blank)
    check(len({r["label"] for r in rows}) == len(rows), "duplicate ticket")
    active = []
    for row in rows:
        status = state(row["steps"],at)
        if status == "UNKNOWN_TICKET_TIME" or (status=="OPEN" and row["steps"][0][0]!="PL"):
            return dict(status="UNKNOWN_TICKET_TIME", **blank)
        if status=="OPEN":
            active.append(row)
    groups = {}
    for k in ("event","market","release"):
        g = defaultdict(lambda:dict(count=0,risk=0))
        for row in active:
            bucket = g[row[k] or "Unattributed"]
            bucket["count"] += 1
            bucket["risk"] += row["risk"]
        groups[k] = dict(g)
    games, contracts, markets = defaultdict(list), defaultdict(list), defaultdict(list)
    for r in active:
        if not r["event"] or r["event"]=="None":
            continue
        games[r["event"]].append(r["label"])
        if r["scope"]!="Game" or not r["side"]:
            continue
        key = r["event"],r["market"]
        markets[key].append(r)
        if r["market"]=="Moneyline" or r["line"] is not None:
            contracts[key,r["side"],r["line"]].append(r["label"])
    flags = {"Shared game":[v for v in games.values() if len(v)>1],
             "Same contract":[v for v in contracts.values() if len(v)>1],
             "Opposing sides":[[r["label"] for r in v] for v in markets.values()
                               if len({r["side"] for r in v})>1]}
    return dict(status="COVERED", count=len(active), risk=sum(r["risk"] for r in active),
                groups=groups,flags=flags,tickets=[r["label"] for r in active])


def prices(row, history, at):
    """Every visible game-side tick constrains kickoff, only this side supplies prices."""
    key = row["event"], row["market"], row["side"]
    if row["kickoff"]:
        starts = [q.kickoff for (event, _, _), ticks in history.items()
                  if event == row["event"] for q in ticks if q.stamp <= q.receipt <= at]
        row = dict(row, kickoff=min([row["kickoff"], *starts]))
    return compare(row, history.get(key, []), at)


def compare(row, ticks, at):
    result = dict(current=None, close=None, clv=None)
    if row["scope"]!="Game" or not row["kickoff"] or row["steps"][0][0]!="PL":
        return dict(result, reason="Outside comparable pregame coverage")
    placed = row["steps"][0][1]
    if placed > at:
        return dict(result, reason="Not placed at cutoff")
    known = [q for q in ticks if q.receipt<=at and q.stamp<=q.receipt]
    kickoff = min([row["kickoff"]]+[q.kickoff for q in known])
    done = at >= kickoff
    stop = kickoff if done else at
    candidates = [q for q in known if placed<q.stamp and stop-FRESH<=q.stamp and q.receipt<kickoff]
    if not candidates:
        return dict(result, reason="No fresh post-placement "+("close" if done else "quote"))
    q = max(candidates, key=lambda x:(x.stamp,x.receipt,x.attempt))
    check(all((x.line,x.price)==(q.line,q.price) for x in candidates if x.stamp==q.stamp),
          "ambiguous quote")
    result["close" if done else "current"] = dict(price=q.price,line=q.line,stamp=q.stamp.isoformat(),
                                                   received=q.receipt.isoformat(),attempt=q.attempt,quote=q.quote)
    if q.line != row["line"] or (row["market"]!="Moneyline" and q.line is None):
        return dict(result,reason="Line changed or unknown")
    if done and row["accepted"]:
        result["clv"] = decimal(row["accepted"])/decimal(q.price)-1
    return dict(result,reason="Last observed pregame" if done else "Close pending")


def lifecycle(t, transactions, used):
    ids = json.loads(t["raw_transaction_ids"])
    check(len(ids)==len(set(ids)) and not used.intersection(ids), "duplicate transaction")
    used.update(ids)
    steps, repeats = [], 0
    for item in ids:
        x = transactions[item]
        refs = json.loads(x["item_json"])["aggregate"]["wallet"]["references"]
        check(x["wallet_category"] in ("BGS-SB-PL","BGS-SB-ST","BGS-SB-US","BGS-SB-VD"), "wallet category")
        check(list(map(str, refs)) == [t[REF]] and x["wallet_currency"]=="USD"
              and x["versions"]==1 and x["copies"]>=1, "ambiguous wallet history")
        repeats += x["copies"]-1
        steps.append((x["wallet_category"][-2:],utc(x["timestamp_utc"]),cents(x["delta_total"])))
    check([x[0] for x in steps] == json.loads(t["lifecycle"]), "category mismatch")
    facts = reconcile_steps(steps,t["risk_cents"],t["ticket_status"],t["net_pnl_cents"])
    check((steps[0][1] if steps[0][0]=="PL" else None) ==
          (utc(t["placed_utc"]) if t["placed_utc"] else None), "placement timestamp")
    check((steps[-1][1] if steps[-1][0] in ("ST","VD") else None) ==
          (utc(t["settled_utc"]) if t["settled_utc"] else None), "final timestamp")
    return dict(facts, steps=steps, repeated_sightings=repeats)


def model(link):
    if not link.get("release_id"):
        return {}
    check(link["archive_status"]==sl.ADMISSIBLE_SEAL and link["chronology"]=="VERIFIED"
          and link["attribution_basis"]==sl.ATTRIBUTION_BASIS and link["row_source"]=="SEALED_FILE",
          "unverified attribution")
    research = link["signal_basis"].removeprefix("NOT_SIGNAL:")=="RESEARCH_BROAD_V3"
    if research:
        check(link.get("research_authorization") in (None, "", RESEARCH_AUTHORIZATION), "research authority")
    saved = {} if research else link["original_kelly"]
    display, basis = adjusted_kelly(dict(saved, release_role=link.get("release_role")))
    return dict(display_adjusted=display, display_basis=basis, name=link["release_id"], role="RESEARCH" if research else link["release_role"],
                tier=None if research else link["tier"], segment=link["segment"],
                status=link.get("research_authorization") if research else link["original_status"],
                authorized=False if research else link["release_authorized"],
                scored_price=link["price_scored"], run=link["run_key"], quote=link["quote_id"],
                kelly=saved)


def read_tickets(account, verified, rid, start, end):
    primary = {r[REF]:r for r in verified if r["is_primary"]}
    with closing(sqlite3.connect(account.resolve().as_uri()+"?mode=ro",uri=True)) as db:
        db.row_factory = sqlite3.Row
        db.execute("BEGIN")
        tx = {x["transaction_id"]:x for x in db.execute("""
          SELECT t.*, s.copies, s.versions FROM latest_transactions t JOIN
          (SELECT transaction_id, count(*) copies, count(DISTINCT version_sha256) versions
           FROM transaction_sightings GROUP BY transaction_id) s USING(transaction_id)
          WHERE wallet_category LIKE 'BGS-SB-%'""")}
        raw = list(db.execute("SELECT * FROM raw_tickets WHERE sport='NFL' ORDER BY placed_utc,bovada_reference"))
    check(len(primary)==len(raw) and set(primary)=={r[REF] for r in raw}, "ticket coverage")
    used, result = set(), []
    for n,t in enumerate(raw,1):
        check(t["run_id"]==rid,"wrong accounts run")
        link = primary[t[REF]]
        life = lifecycle(t,tx,used)
        check(all(start<=when<=end for _,when,_ in life["steps"]), "outside coverage")
        leg, = json.loads(t["legs_json"])
        game = " @ ".join((x or "Unknown").strip("{}") for x in (t["away"],t["home"]))
        eligible = t["market_scope"]=="MODEL_MARKET" and not t["is_live"] and leg["period"]=="Game"
        attrs = model(link)
        check(link["price_placed"]==t["price_american"] and link["side"]==t["direction"]
              and link["market"]==t["market"], "ticket terms mismatch")
        result.append(dict(life,label=f"T{n:03}",event=link["event_id"],game=game,market=t["market"],
                           scope="Game" if eligible else "Other",side=link["side"],line=link["line_placed"],
                           accepted=link["price_placed"] if t["placed_utc"] else None,
                           kickoff=utc(leg["event_date"]) if leg.get("event_date") else None,
                           selection=t["selection"],status=t["ticket_status"],outcome=t["result"],
                           risk=t["risk_cents"],net=t["net_pnl_cents"] if t["placed_utc"] else None,
                           release=attrs.get("name") if link["attribution_class"] in sl.SIGNAL_CLASSES else None,
                           model=attrs,reason=link["reason_code"],attribution=link["attribution_class"]))
    return result


def evaluate(data,package,at):
    check(at <= datetime.now(timezone.utc), "future snapshot")
    evidence, links, start, end = reconcile(data,package)
    account = data/"accounts/accounts.sqlite"
    items = read_tickets(account,links,evidence["accounts_run"],start,end)
    check(digest(account)==evidence["account_sha256"], "accounts changed")
    targets = {"Requested time":at,"Export cutoff":end}
    placements = [r["steps"][0][1] for r in items if r["steps"][0][0]=="PL"]
    if placements:
        targets["Last covered placement"] = max(placements)
    snapshots = {label:dict(time=when.isoformat(),**exposure(items,start,end,when))
                 for label,when in targets.items()}
    events = {r["event"] for r in items if r["scope"]=="Game" and r["event"]}
    with closing(sqlite3.connect((data/"gambling.sqlite").resolve().as_uri()+"?mode=ro",uri=True)) as db:
        db.row_factory = sqlite3.Row
        history = capture_history(db,data,events,at) if events else {}
    for r in items:
        r["prices"] = prices(r, history, at)
        r["steps"] = [(k,t.isoformat(),v) for k,t,v in r["steps"]]
        if r["kickoff"]:
            r["kickoff"] = r["kickoff"].isoformat()
    return dict(evidence=evidence,snapshots=snapshots,items=items,
                counts=dict(Counter(r["status"] for r in items)))


def render(report):
    payload = json.dumps(report, allow_nan=False, separators=(",",":")).replace("<", "\\u003c")
    return Path(__file__).with_suffix(".html").read_text(encoding="utf8").replace("__DATA__", payload)


def main():
    parser = ArgumentParser(description=__doc__)
    for key in ("data", "package", "output"):
        parser.add_argument(key, type=Path)
    parser.add_argument("--as-of", required=True, type=utc, help="Board timestamp with explicit UTC offset")
    args = parser.parse_args()
    dest = args.output.resolve()
    check(not any((p/".git").exists() for p in (dest,*dest.parents)), "private directory required")
    check(not dest.exists() and not any(dest.is_relative_to(p.resolve()) for p in (args.data,args.package)),
          "new destination outside source data required")
    report = evaluate(args.data.resolve(),args.package.resolve(),args.as_of)
    report["generated_utc"] = datetime.now(timezone.utc).isoformat()
    page = render(report)
    dest.mkdir(parents=True,exist_ok=False)
    (dest/"NFL-Positions.json").write_text(json.dumps(report,allow_nan=False,indent=2),encoding="utf8")
    (dest/"NFL-Positions.html").write_text(page,encoding="utf8")
    print("Reconciled",len(report["items"]),"NFL records",report["snapshots"]["Requested time"]["status"])


if __name__ == "__main__":
    main()
