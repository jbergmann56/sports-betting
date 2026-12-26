"""NFL weekly model-health notes: descriptive counts only (report, no model change).

What it reports, for the scheduled NFL runs recorded in gambling.sqlite and the latest account link run:
  * signals: distinct positive-EV contracts (event, market, side) per release, role, market and original tier, with the
    first and latest run that showed them and the EV at each;
  * linked cash: the latest link run's primary NFL tickets by attribution class, and for tickets linked to a sheet row,
    count, stake, net cash P&L and mean EV at the placed price, per release, role and segment.

It does not grade models, compare them with outcomes or recommend anything: model evaluation stays with ChatGPT
(docs/handoff/RESEARCH_TO_DEVELOPMENT.md). Both databases are opened read-only. Output: JSON on stdout, and with --out a
Markdown file (keep it under data/reports/, which is not in Git: it holds account figures).

    python -m scripts.research.nfl_weekly_health --scoring data/gambling.sqlite \
        --accounts data/accounts/accounts.sqlite --since 2026-12-24 --out data/reports/nfl-health/2026-12-29.md
"""
import argparse
import json
import sqlite3
from collections import defaultdict
from pathlib import Path


def _ro(path):
    return sqlite3.connect(f"file:{Path(path).resolve().as_posix()}?mode=ro", uri=True)


def signals(scoring, since=None):
    """Distinct positive-EV contracts across the scheduled NFL runs (run_id >= since, YYYY-MM-DD)."""
    con = _ro(scoring)
    try:
        runs = con.execute("SELECT run_key, run_id, pipeline FROM pipeline_runs WHERE sport='NFL' ORDER BY run_id").fetchall()
        if since:
            stamp = since.replace("-", "")
            runs = [r for r in runs if r[1] >= stamp]
        seen = {}
        for key, run_id, pipeline in runs:
            for eid, away, home, market, side, release, role, tier, ev in con.execute(
                    "SELECT event_id, away, home, market, side, model_release_id, release_role, original_tier, ev "
                    "FROM pipeline_sheet_rows WHERE run_key=? AND ev IS NOT NULL AND ev > 0", (key,)):
                k = (release or "", role or "", market or "", tier or "", eid, side)
                first = seen.setdefault(k, dict(matchup=f"{away} @ {home}", side=side, first_run=run_id, first_ev=ev))
                first.update(latest_run=run_id, latest_ev=ev, runs=first.get("runs", 0) + 1)
    finally:
        con.close()
    groups = defaultdict(list)
    for (release, role, market, tier, _eid, _side), v in seen.items():
        groups[(release, role, market, tier)].append(v)
    out = [dict(release=r, role=ro, market=m, tier=t, contracts=len(v),
                mean_first_ev=round(sum(x["first_ev"] for x in v) / len(v), 4), contracts_detail=sorted(
                    v, key=lambda x: (x["first_run"], x["matchup"])))
           for (r, ro, m, t), v in sorted(groups.items())]
    return dict(runs=len(runs), first_run=runs[0][1] if runs else None, last_run=runs[-1][1] if runs else None,
                pipelines=sorted({r[2] for r in runs}), groups=out)


def linked_cash(accounts):
    """The latest link run's primary NFL tickets: by attribution class, and sheet-linked tickets per release."""
    con = _ro(accounts)
    try:
        link = con.execute("SELECT link_run_id, accounts_run_id, created_utc, linker FROM link_runs "
                           "ORDER BY link_run_id DESC LIMIT 1").fetchone()
        if not link:
            return dict(status="NO_LINK_RUN")
        rows = con.execute(
            "SELECT attribution_class, release_id, release_role, segment, risk_cents, net_pnl_cents, ev_placed, result "
            "FROM ticket_sheet_links WHERE link_run_id=? AND sport='NFL' AND is_primary=1", (link[0],)).fetchall()
    finally:
        con.close()
    classes = defaultdict(lambda: dict(tickets=0, net_pnl=0.0))
    linked = defaultdict(lambda: dict(tickets=0, stake=0.0, net_pnl=0.0, evs=[], results=defaultdict(int)))
    for cls, release, role, segment, risk, net, ev, result in rows:
        classes[cls]["tickets"] += 1
        classes[cls]["net_pnl"] = round(classes[cls]["net_pnl"] + (net or 0) / 100, 2)
        if cls and cls.startswith("SHEET_SIGNAL"):
            g = linked[(release or "", role or "", segment or "")]
            g["tickets"] += 1
            g["stake"] = round(g["stake"] + (risk or 0) / 100, 2)
            g["net_pnl"] = round(g["net_pnl"] + (net or 0) / 100, 2)
            if ev is not None:
                g["evs"].append(ev)
            g["results"][result or "UNKNOWN"] += 1
    out = []
    for (release, role, segment), g in sorted(linked.items()):
        out.append(dict(release=release, role=role, segment=segment, tickets=g["tickets"], stake=g["stake"],
                        net_pnl=g["net_pnl"], mean_ev_placed=round(sum(g["evs"]) / len(g["evs"]), 4) if g["evs"] else None,
                        results=dict(sorted(g["results"].items()))))
    return dict(status="OK", link_run=link[0], accounts_run=link[1], link_created_utc=link[2], linker=link[3],
                by_class={k: v for k, v in sorted(classes.items(), key=lambda kv: str(kv[0]))}, sheet_linked=out)


def markdown(report):
    s, c = report["signals"], report["linked_cash"]
    lines = ["# NFL model-health notes (descriptive only)", "",
             f"Scheduled runs: {s['runs']} ({s['first_run']} to {s['last_run']}; {', '.join(s['pipelines'])}).",
             "Counts only. No grading, outcome comparison or recommendation: model evaluation stays with ChatGPT.", "",
             "## Positive-EV contracts", "", "| Release | Role | Market | Tier | Contracts | Mean EV when first shown |",
             "|---|---|---|---|---|---|"]
    lines += [f"| {g['release']} | {g['role']} | {g['market']} | {g['tier'] or '—'} | {g['contracts']} | {g['mean_first_ev']:+.4f} |"
              for g in s["groups"]] or ["| — | | | | 0 | |"]
    lines += ["", "## Linked cash (latest link run)", ""]
    if c.get("status") != "OK":
        lines.append(f"Unavailable: {c.get('status')}.")
    else:
        lines += [f"Link run {c['link_run']} (accounts import {c['accounts_run']}, {c['link_created_utc']}).", "",
                  "| Attribution class | Primary NFL tickets | Net cash P&L |", "|---|---|---|"]
        lines += [f"| {k} | {v['tickets']} | ${v['net_pnl']:,.2f} |" for k, v in c["by_class"].items()]
        lines += ["", "| Release | Role | Segment | Tickets | Stake | Net cash P&L | Mean EV at placed price | Results |",
                  "|---|---|---|---|---|---|---|---|"]
        lines += [f"| {g['release'] or '—'} | {g['role'] or '—'} | {g['segment'] or '—'} | {g['tickets']} | ${g['stake']:,.2f} | "
                  f"${g['net_pnl']:,.2f} | {'—' if g['mean_ev_placed'] is None else format(g['mean_ev_placed'], '+.4f')} | "
                  f"{', '.join(f'{k} {v}' for k, v in g['results'].items())} |" for g in c["sheet_linked"]] or ["| — | | | 0 | | | | |"]
        lines += ["", "Small counts: these figures describe what happened and say nothing about model quality."]
    return "\n".join(lines) + "\n"


def main():
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--scoring", type=Path, required=True)
    p.add_argument("--accounts", type=Path, required=True)
    p.add_argument("--since", help="first run date YYYY-MM-DD (default: all NFL runs)")
    p.add_argument("--out", type=Path, help="write the Markdown notes here")
    a = p.parse_args()
    report = dict(signals=signals(a.scoring, a.since), linked_cash=linked_cash(a.accounts))
    if a.out:
        a.out.parent.mkdir(parents=True, exist_ok=True)
        a.out.write_text(markdown(report), encoding="utf-8")
    print(json.dumps(report, indent=2, default=str))


if __name__ == "__main__":
    main()
