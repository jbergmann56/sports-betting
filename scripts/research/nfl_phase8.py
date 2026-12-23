"""Read-only NFL original-ticket attribution. Write private output only outside Git."""
from collections import Counter, defaultdict
from contextlib import closing
import csv
from datetime import datetime, timedelta, timezone
from decimal import Decimal
from hashlib import sha256
import json
from pathlib import Path
import sqlite3
from zoneinfo import ZoneInfo

from gambling.accounts import sheet_links as sl
from gambling.betsheets.contract import RESEARCH_AUTHORIZATION

CT = ZoneInfo("America/Chicago")
REF = "bovada_reference"
PNL = "net_pnl_cents"
RISK = "risk_cents"


def check(ok, reason):
    if not ok:
        raise ValueError(reason)


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def cents(value):
    return Decimal(value)*100 if value else None


def verify_cash(raw, primary, tickets):
    """Compare individual identities and amounts, not just offsetting totals."""
    def index(rows):
        out = {r[REF]:r for r in rows}
        check(len(out) == len(rows) and all(out), "nonunique ticket")
        return out
    a,b,c = map(index, (raw, primary, tickets))
    check(a and a.keys() == b.keys() == c.keys(), "coverage")
    for key, t in a.items():
        link, row = b[key], c[key]
        for field in ("sport", "ticket_status", "result", "settled_utc", "placed_utc"):
            check(t[field] == link[field] and (t[field] or "") == row[field], "identity "+field)
        check(t[RISK] == link[RISK] == cents(row["stake_usd"]) and
              t[PNL] == link[PNL] == cents(row["pnl_usd"]), "cash disagreement")
        check(all((link[k] or "") == (row[k] or "") for k in
                  ("attribution_class","reason_code","release_id","segment")), "classification")
        if t["ticket_status"] == "SETTLED":
            check(t[PNL] is not None and t[RISK] is not None and t["settled_utc"], "missing cash")
    return sha256("\n".join(sorted(a)).encode()).hexdigest()


def stats(rows):
    check(all(r["ticket_status"] == "SETTLED" for r in rows), "not settled")
    check(len({r[REF] for r in rows}) == len(rows), "duplicate attribution")
    stake = sum(t[RISK] for t in rows)
    net = sum(t[PNL] for t in rows)
    outcomes = Counter(t["result"] for t in rows)
    matched = [t for t in rows if t["ev_placed"] is not None]
    check(all(t["expectation_status"] == "AVAILABLE" for t in matched), "conditional expectation")
    return dict(bets=len(rows), wins=outcomes["WIN"], losses=outcomes["LOSS"], pushes=outcomes["PUSH"],
                stake_usd=stake/100 if rows else None, pnl_usd=net/100 if rows else None,
                roi=net/stake if stake else None, pnl_per_bet_usd=net/100/len(rows) if rows else None,
                price_changes=sum(t["attribution_class"]=="SHEET_SIGNAL_PRICE_DIFF" for t in rows),
                expected_n=len(matched),
                matched_expected_usd=sum(t[RISK]*t["ev_placed"] for t in matched)/100 if matched else None,
                matched_actual_usd=sum(t[PNL] for t in matched)/100 if matched else None)


def summarize(rows, *, include_authorization=False):
    primary = [r for r in rows if r["is_primary"]]
    signals = [r for r in primary if r["attribution_class"] in sl.SIGNAL_CLASSES]
    groups = defaultdict(list)
    for r in rows:
        if r["attribution_class"] in sl.SIGNAL_CLASSES:
            kind = "signal"
        elif r["reason_code"] in sl.AGAINST_MODEL_CODES:
            kind = "against_model"
        else:
            continue
        check(r["archive_status"] == sl.ADMISSIBLE_SEAL and r["chronology"] == "VERIFIED"
              and r["attribution_basis"] == sl.ATTRIBUTION_BASIS and r["row_source"] == "SEALED_FILE",
              "unverified attribution")
        basis = r["signal_basis"]
        source = basis.removeprefix("NOT_SIGNAL:")
        check(source in ("ORIGINAL_MODEL", "RESEARCH_BROAD_V3"), "unknown signal basis")
        role, tier = ("RESEARCH", None) if source == "RESEARCH_BROAD_V3" else (r["release_role"], r["tier"])
        groups[kind,r["release_id"],role,r["market"],tier,r["segment"],basis].append(r)
    keys = ("kind","release","role","market","tier","segment","signal_basis")
    views = []
    for key, members in sorted(groups.items()):
        view = dict(zip(keys,key), **stats(members))
        if include_authorization:
            permissions = set()
            for member in members:
                if view["signal_basis"].removeprefix("NOT_SIGNAL:") == "RESEARCH_BROAD_V3":
                    auth = member.get("research_authorization")
                    check(auth in (None, "", RESEARCH_AUTHORIZATION), "invalid research permission")
                    permissions.add((auth or "RESEARCH_AUTHORIZATION_MISSING", "False"))
                    continue
                flag = member.get("release_authorized")
                permissions.add((member.get("original_status") or "Unknown",
                                 "Unknown" if flag in ("", None) else str(flag)))
            view["authorization"] = [dict(status=s, release_permission=f) for s,f in sorted(permissions)]
        views.append(view)
    return dict(all_settled=stats(primary), primary_signals=stats(signals),
                other=stats([r for r in primary if r["attribution_class"] not in sl.SIGNAL_CLASSES]),
                primary_reasons=dict(Counter(r["reason_code"] for r in primary)),
                nonadditive_views=views)


def rolling(rows, start, cutoff):
    """Every complete Central week end plus a separate through-cutoff view."""
    begin, end = start.astimezone(CT), cutoff.astimezone(CT)
    monday = begin.date()+timedelta(days=(-begin.weekday())%7)
    if monday == begin.date() and begin.time() != datetime.min.time():
        monday += timedelta(days=7)
    dated = []
    for r in rows:
        if r["ticket_status"] != "SETTLED":
            continue
        stamp = datetime.fromisoformat(r["settled_utc"])
        check(start <= stamp <= cutoff, "outside coverage")
        dated.append((stamp.astimezone(CT).date(), r))
    windows = {}
    stop = monday+timedelta(days=7)
    while stop <= end.date():
        for weeks in (1,4,8,12):
            lo = stop-timedelta(weeks=weeks)
            if lo >= monday:
                windows[f"{stop-timedelta(days=1)}/{weeks}w"] = summarize([r for d,r in dated if lo<=d<stop])
        stop += timedelta(days=7)
    # Calendar YTD (2026-12-22): only when coverage reaches back to January 1 Central of the cutoff's year.
    year_start = datetime(end.year, 1, 1, tzinfo=CT)
    if begin <= year_start:
        windows["ytd"] = summarize([r for d,r in dated if d >= year_start.date()])
    windows["to_date"] = summarize([r for _,r in dated])
    return windows


def reconcile(data, package):
    """Return validated private rows for reporting in memory only."""
    account = data/"accounts/accounts.sqlite"
    before = digest(account)
    m = json.loads((package/"MANIFEST.json").read_text())
    rec = m["reconciliation"]
    required = {"tickets.csv","ticket_sheet_links.csv","segment_pnl.csv","lookback_pnl.csv","unattributed.csv"}
    check(required <= m["files"].keys(), "missing package files")
    gates = {"ticket_ids_match","one_primary_link_per_ticket","stake_matches","settled_pnl_matches",
             "import_passed_dq_gates"}
    check(rec["balanced"] is True and gates <= rec["checks"].keys()
          and all(v is True for v in rec["checks"].values()), "weekly gates")
    for name, metadata in m["files"].items():
        check(digest(package/name) == metadata["sha256"], "package hash")
    with (package/"tickets.csv").open(encoding="utf-8-sig", newline="") as f:
        tickets = list(csv.DictReader(f))
    with closing(sqlite3.connect(account.resolve().as_uri()+"?mode=ro", uri=True)) as db:
        db.row_factory = sqlite3.Row
        db.execute("BEGIN")
        rid, raw = sl.load_tickets(account)
        run = db.execute("SELECT * FROM link_runs ORDER BY link_run_id DESC LIMIT 1").fetchone()
        check(rid == m["accounts_run_id"] == run["accounts_run_id"] and
              run["link_run_id"] == m["link_run_id"] and run["linker"] == m["linker"]
          and sl.current_linker(run["linker"]), "stale links")
        dq = db.execute("SELECT * FROM dq_runs WHERE run_id=?", (rid,)).fetchone()
        gates = [v for v in json.loads(dq["gates_json"]).values() if isinstance(v,dict) and "pass" in v]
        check(dq["status"] == "PASSED" and gates and all(g["pass"] for g in gates), "account gates")
        exports, through = [], None
        for r in db.execute("""SELECT c.*,e.unique_ids,f.file_name,f.sha256,f.content FROM coverage_windows c
                JOIN export_runs e USING(stem) JOIN export_files f USING(stem)
                WHERE c.covers=1 AND f.file_name=c.stem||'.json' ORDER BY c.from_utc"""):
            check(r["status"]=="COMPLETE" and sha256(r["content"]).hexdigest()==r["sha256"], "raw export")
            lo, hi = map(datetime.fromisoformat, (r["from_utc"],r["to_utc"]))
            check(lo < hi and (through is None or lo<=through), "coverage gap")
            through = max(hi, through or hi)
            exports.append({k:r[k] for k in ("file_name","sha256","unique_ids","from_utc","to_utc")})
        check(len(exports)==db.execute("SELECT count(*) FROM coverage_windows WHERE covers=1").fetchone()[0]
              and exports[0]["from_utc"] == m["export"]["from_utc"]
              and through == datetime.fromisoformat(m["export"]["cutoff_utc"]), "coverage boundary")
        recorded = [dict(r) for r in db.execute("SELECT * FROM latest_ticket_sheet_links ORDER BY link_no")]
    primary = [r for r in recorded if r["is_primary"]]
    check(verify_cash(raw,primary,tickets) == rec["ticket_ids_sha256"] and len(raw)==m["tickets"], "cash IDs")
    rows, seals = sl.load_sheet_rows(data/"gambling.sqlite", data, ("NFL",))
    first = {"NFL":min(sl._t(r["_started"]) for r in rows)}
    originals = {(r["_run_key"], r["_row_no"]):r for r in rows}
    nfl = [r for r in raw if r["sport"]=="NFL"]
    verified = []
    for ticket in nfl:
        saved = [r for r in recorded if r[REF]==ticket[REF]]
        replay = sl.classify(ticket, rows, first)
        check(len(saved)==len(replay), "link count drift")
        for i,(x,y) in enumerate(zip(saved,replay),1):
            check(x["link_no"]==i and x["is_primary"]==int(i==1), "link rank")
            check(all(x.get(k)==y.get(k) for k in sl.COLUMNS[4:] if k!="run_dir"), "link drift")
            if x["release_id"]:
                check(x["row_no"] is not None and (x["run_key"],x["row_no"]) in originals, "missing scored row")
            original = originals.get((x["run_key"],x["row_no"]), {})
            verified.append(dict(x, tier=original.get("original_tier"),
                                 original_status=original.get("status"),
                                 original_kelly={key:original.get(key) or None for key in (
                                     "full_kelly","full_kelly_basis","adjusted_kelly","adjusted_kelly_method",
                                     "adjusted_kelly_certification","adjusted_kelly_null_reason")},
                                 research_authorization=original.get("research_authorization"),
                                 release_authorized=original.get("release_wager_authorized")))
    check(len(verified) == sum(t["sport"]=="NFL" for t in recorded), "NFL link coverage")
    check(before == digest(account), "account changed")
    evidence = dict(scope="PRIVATE_NFL_ORIGINAL_PREBET", account_sha256=before, accounts_run=rid,
                link_run=run["link_run_id"], manifest_sha256=digest(package/"MANIFEST.json"),
                exports=exports, gates=len(gates), tickets_checked=len(raw), seals=dict(Counter(seals.values())),
                nfl_status=dict(Counter(t["ticket_status"] for t in nfl)), links_checked=len(verified))
    return evidence, verified, datetime.fromisoformat(exports[0]["from_utc"]), through


def evaluate(data, package):
    evidence, verified, start, through = reconcile(data, package)
    return dict(evidence, windows=rolling(verified, start, through))


def render(report):
    """No private ticket identifiers or external dependencies."""
    from html import escape
    fields = ("bets","wins","losses","pushes","stake_usd","pnl_usd","roi","pnl_per_bet_usd",
              "price_changes","expected_n","matched_expected_usd","matched_actual_usd")
    headings = ("Bets","W","L","P","Stake","P&L","ROI","P&L / bet","Repriced","EV pairs","Paired EV","Paired P&L")

    def table(items):
        body = []
        for title, values in items:
            cells = []
            for key in fields:
                v = values[key]
                if v is None:
                    text = "—"
                elif key.endswith("_usd"):
                    text = f"${v:,.2f}"
                elif key == "roi":
                    text = f"{v:.2%}"
                else:
                    text = str(v)
                cells.append("<td>"+escape(text)+"</td>")
            body.append("<tr><th>"+escape(title)+"</th>"+"".join(cells)+"</tr>")
        if not body:
            return "<p>No verified release observations in this window.</p>"
        return ('<div><table><thead><tr><th>Group</th>'+''.join(f'<th>{h}</th>' for h in headings)
                +'</tr></thead><tbody>'+''.join(body)+'</tbody></table></div>')

    options, sections = [], []
    for i,(name,w) in enumerate(reversed(list(report["windows"].items()))):
        label = ("Through export cutoff" if name=="to_date" else "Calendar year to cutoff" if name=="ytd"
                 else "Week ending "+name.replace("/", " · "))
        options.append(f'<option value="w{i}">{label}</option>')
        main = table([("All settled",w["all_settled"]),("Primary signals",w["primary_signals"]),
                      ("Other tickets",w["other"])])
        views = table([(" · ".join(str(r[k] or "—") for k in ("kind","release","role","market","tier","segment","signal_basis")),r)
                       for r in w["nonadditive_views"]])
        reasons = " · ".join(f"{k} {v}" for k,v in sorted(w["primary_reasons"].items()))
        hidden = " hidden" if i else ""
        sections.append(f'<section id="w{i}"{hidden}><h2>Unique tickets</h2>{main}<p>{escape(reasons)}</p>'
                        '<h2>Release views</h2><p>Kind · Release · Role · Market · Tier · Segment · Signal basis. '
                        'A ticket can appear in several views. Do not add across releases.</p>'+views+'</section>')
    stamps = [datetime.fromisoformat(e["to_utc"]).astimezone(CT) for e in report["exports"]]
    return """<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width">
<title>NFL | Settlement analysis</title><style>
body{font:16px system-ui;background:#f3f6f7;color:#18324b;margin:4%}small{color:#006452;font-weight:bold}
h1{margin:.25em 0}h2{margin-top:1.5em}select{padding:10px;font:inherit;border:1px solid #91a8b8;border-radius:6px}
div{overflow:auto}table{width:100%;background:white;border-collapse:collapse;font-size:14px}
thead{background:#123653;color:white}th,td{text-align:right;padding:12px 8px;border-bottom:1px solid #dde5e8}
th:first-child{text-align:left;min-width:145px;overflow-wrap:anywhere}td{white-space:nowrap;font-variant-numeric:tabular-nums}
p{line-height:1.55;color:#465d6a}tbody tr:hover{background:#e1f5ee}</style>
<small>PRIVATE &nbsp; / &nbsp; BOVADA &nbsp; / &nbsp; NFL</small><h1>Settlement analysis</h1>""" + (
        f'<p>Export through {max(stamps):%b %d, %Y · %I:%M %p} Central. Monday–Sunday windows use settlement time.</p>'
        '<label>Look-back &nbsp;<select onchange="document.querySelectorAll(\'section\').forEach(s=>s.hidden=s.id!==this.value)">'
        +''.join(options)+'</select></label>'+''.join(sections)+
        '<p>ROI uses settled stake. Paired EV and P&amp;L cover only tickets with unconditional expected value '
        'at the placed price. Dashes indicate unavailable amounts. Voids and incomplete placements are excluded.</p></html>')


if __name__ == "__main__":
    import sys
    root, source, destination = [Path(x).resolve() for x in sys.argv[1:]]
    check(not any((p/".git").exists() for p in destination.parents), "private destination required")
    check(destination.suffix == ".json", "JSON output required")
    page = destination.with_suffix(".html")
    check(not page.exists(), "report already exists")
    report = evaluate(root, source)
    report["generated_utc"] = datetime.now(timezone.utc).isoformat()
    with destination.open("x",encoding="utf-8") as f:
        json.dump(report,f,sort_keys=True,indent=2,allow_nan=False)
    with page.open("x",encoding="utf-8") as f:
        f.write(render(report))
