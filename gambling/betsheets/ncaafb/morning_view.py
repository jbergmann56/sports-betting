"""Standalone copy of the shared eight-column view for the daily NCAAFB archive."""
from html import escape
import json
from pathlib import Path
from zoneinfo import ZoneInfo

from ..chat_display import numeric
from ..ncaafb_display_adapter import MODELS
from .bowl_inputs import stamp
from .morning_challenger import TITLE
from .morning_report import CONSENSUS_FILES, headline
from . import cash_view
from .model_comparison import OVERRIDE_RECORD, champion, display_override, overridden, role as current_role

CENTRAL = ZoneInfo("America/Chicago")
TEMPLATE = Path(__file__).resolve().parents[3] / "docs/betsheets/all-sports-inline.html"
HEADER = """<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>NCAAFB daily research</title>
<style>
:root{--border:#d6e1e8;--background:white;--secondary:#eff5f8;--secondary-foreground:#25465b;
--green:#008665;--foreground:#132c3a;--muted-foreground:#516875}
body{margin:2vw auto;padding:0 2vw;max-width:1480px;color:var(--foreground);font:15px/1.45 system-ui}
h3{font-size:24px;margin:0 0 4px}.text-muted{color:var(--muted-foreground)}.text-small{font-size:13px}
select,button{background:white;border:1px solid var(--border);border-radius:6px;padding:7px;
cursor:pointer;color:var(--secondary-foreground);font:inherit}
select{display:block;width:100%;margin-top:4px}td button{border:0;padding:0;font-weight:600}
.grid{max-height:68vh;border:1px solid var(--border);border-radius:8px}
thead{position:sticky;top:0;z-index:2}.more{background:#f6f9fc}
.outlook{background:#f5f9fb;border-radius:8px;padding:10px 14px}
.outlook summary{cursor:pointer;font-weight:600;color:#25465b}
.outlook ul{padding:0;max-height:45vh;overflow:auto;list-style:none}
.outlook li{display:flex;justify-content:space-between;flex-wrap:wrap;gap:5px 12px;
padding:8px 0;border-bottom:1px solid var(--border);font-variant-numeric:tabular-nums}
</style><body>
"""


def board_row(r, prior, phases, record=None):
    line = numeric(r["line"])
    pick = r["selection"]
    if line is not None:
        pick += f" {line:+g}" if r["market"] == "Spread" else f" {line:g}"
    version = r["model_version"]
    label = (MODELS | phases)[version]
    role = "Research" if version in phases else label.split()[0]
    is_champion = champion(r)
    if overridden(r):
        role = "Champion" if is_champion else "Challenger"
    display = {"Model": label, "Tier": r["tier"], "Adj. Kelly": numeric(r["adjusted_kelly"])}
    display_override(r, display)
    probs = [numeric(r.get(k)) for k in ("p_win", "p_push", "p_loss")]
    probability = " / ".join("—" if x is None else f"{x:.2%}" for x in probs)
    details = [f"{version} · {r.get('segment') or r['tier']} · {r['numeric_score_status']}",
               f"Win / push / loss  {probability} · Original status {r['status_reason']}",
               f"Bovada event {r['event_id']} · quote {r['quote_id']} · {r['quote_as_of_utc']} · {r['quote_status']}"]
    if overridden(r):
        details.append(f"Role: {current_role(r)[0]} ({OVERRIDE_RECORD}). The sealed release record is unchanged"
                       + ("; no validated sizing, so Adjusted Kelly is unavailable" if is_champion else ""))
    if prior.get("previous_utc"):
        def previous(key, fmt):
            x = numeric(prior[key])
            return "—" if x is None else format(x, fmt)
        details.append(f"{prior['change']} {prior['signal']} · previous line {previous('old_line', 'g')} "
                       f"at {previous('old_odds', '+g')} · EV {previous('old_ev', '+.2%')} · {prior['previous_utc']}")
    external = None
    if r["market"] == "Moneyline" and r.get("published_spplus_ml_ev_status") == "RETROSPECTIVE_UNVERIFIED":
        external = numeric(r.get("published_spplus_ml_ev_research"))
        details.append("SP+ is retrospective. Publication time is unverified.")
    four, year = cash_view.cell(r, "four"), cash_view.cell(r, "year")
    if r.get(cash_view.CASH_STATUS):
        details.append(f"Cash coverage · {r[cash_view.CASH_STATUS]} · linked original pre-bet tickets only")
    return dict(utc=r["start_utc"], time=stamp(r["start_utc"]).astimezone(CENTRAL).strftime("%b %d · %I:%M %p"),
                game=r["matchup"], contract="|".join((r["event_id"], r["market"], r["side"])),
                bet=pick, market=r["market"], odds=numeric(r["odds"]), model=display["Model"], tier=display["Tier"],
                role=role, status=r["numeric_score_status"], signal=prior.get("signal") or "No signal",
                movement=prior.get("change", "No prior comparison"), betStatus=record["Bet Status"] if record else "Unknown",
                ev=numeric(r["ev"]), external=external, full=numeric(r["full_kelly"]),
                adjusted=display["Adj. Kelly"],
                diagnostic=version in phases and not is_champion and numeric(r["ev"]) is not None,
                four=four, year=year, details=details)


def outlook(game):
    if game["Away win"] is None:
        return game["Source status"].replace("_", " ").capitalize()
    return (f"Away win {game['Away win']:.2%} · Home win {game['Home win']:.2%} · "
            f"Away margin {game['Away margin']:+.2f} pts")


def panel(games, info, title=TITLE):
    items = []
    for g in games:
        when = stamp(g["Time CT"]).astimezone(CENTRAL).strftime("%b %d · %I:%M %p CT")
        items.append(f"<li><span>{when} · {escape(g['Matchup'])}</span><strong>{escape(outlook(g))}</strong></li>")
    return (f'<details class="outlook"><summary>{title} · {info["forecasts"]} of {len(games)} games'
            '</summary><p>Frozen win probabilities and away team margin in points. '
            'Positive margins favor the away team. Eligible moneyline EV appears in the table. This panel covers all listings.</p>'
            f'<ul>{"".join(items)}</ul><small>{info["release"]} · '
            f'Sealed {info.get("sealed_utc", "unverified")}</small></details>')


def write_board(dest, rows, changes, summary, phases, forecasts, consensus, projected):
    history = {(c["event_id"], c["market"], c["side"], c["model"]): c for c in changes}
    board = [board_row(r, history.get((r["event_id"], r["market"], r["side"], r["model_version"]), {}), phases, record)
             for r, record in zip(rows, projected, strict=True)]
    for source, item, record in zip(rows, board, projected, strict=True):
        if record["Qualification"]:
            if not overridden(source):
                item["role"] = record["Model Role"]
            item["signal"] = record["Signal Status"]
            item["details"].append(
                f'{record["Model Role"]} · {record["Qualification"]} · {item["signal"]} · {item["betStatus"]}')
            if record["Adjusted Kelly Basis"]:
                item["details"].append(f'Portfolio Adjusted Kelly · {record["Adjusted Kelly Basis"]}')
    title = "Postseason champion" if summary.get("postseason_champion") else TITLE
    by_event = {g["event_id"]: g for g in forecasts}
    for r, item in zip(rows, board):
        item["details"].append(f"{title} · {outlook(by_event[r['event_id']])} · Moneylines only")
    for i in consensus:
        board[i]["consensus"] = True
    when = stamp(summary["selection_utc"]).astimezone(CENTRAL).strftime("%b %d, %Y · %I:%M %p CT")
    override = (" Postseason champion: the W8 postseason model (moneyline), with the regular-season models as "
                f"challengers ({OVERRIDE_RECORD}); its Adjusted Kelly is unavailable."
                if any(overridden(r) for r in rows) else "")
    data = dict(title="NCAAFB · Combined morning betsheet", benchmark="SP+", rows=board,
                subtitle=f"{when} · {summary['listed_events']} games · {summary['contracts']} market sides · "
                         f"Original models, Phase 6, Phase 7 and {title.lower()} · " + headline(summary["positive_ev_summary"]),
                note="* Research models have diagnostic Full Kelly and zero allocation. "
                     "SP+ is retrospective moneyline evidence with unverified timing. "
                     "Dashes indicate unavailable data, including unverified cash history." + override)
    template = TEMPLATE.read_text(encoding="utf-8").replace("sports-board", "ncaafb-daily")

    def publish(name, root_id, view, extra):
        payload = json.dumps(view, allow_nan=False, separators=(",", ":")).replace("<", "\\u003c")
        page = template.replace("ncaafb-daily", root_id).replace("</header>", "</header>" + extra, 1)
        (dest / name).write_text(HEADER + page.replace("__PAYLOAD__", payload) + "</body></html>", encoding="utf-8")

    data["showRole"] = True
    count = summary["consensus_selections"]
    label = "Three-model moneyline consensus"
    link = f'<a href="{CONSENSUS_FILES[1]}">{label} · {count} selections</a>'
    publish("betsheet.html", "ncaafb-daily", dict(data, consensusLabel=label),
            link + panel(forecasts, summary[TITLE], title))
    subset = dict(data, title="NCAAFB · " + label, rows=[board[i] for i in consensus],
                  subtitle=f"{when} · {count} selections · {len(consensus)} model rows · "
                           f"Positive EV from Phase 6, Phase 7 and the {title.lower()} at the same price")
    publish(CONSENSUS_FILES[1], "ncaafb-moneyline-consensus", subset,
            '<a href="betsheet.html">Full combined betsheet</a>')
