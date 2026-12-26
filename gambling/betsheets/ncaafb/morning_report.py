"""Publish the combined view from sealed evidence without touching either ledger."""
from collections import Counter, defaultdict
import hashlib
import json
import math
import os
from pathlib import Path

from scripts.research.ncaafb_p6 import VERSION as P6, read, sha
from scripts.research.ncaafb_p7 import VERSION as P7
from scripts.research.ncaafb_p6_report import key, number

from .bowl_inputs import CENTRAL, save, stamp
from .morning_challenger import TITLE, VERSION as W8

PHASES = {P6: "Phase 6", P7: "Phase 7"}
RESEARCH = {**PHASES, W8: TITLE}
MARKETS = ("Moneyline", "Spread", "Total")
CONSENSUS_MODELS = (P6, P7, W8)
CONSENSUS_FILES = ("three_model_moneylines.csv", "three_model_moneylines.html")
QUOTE_FIELDS = ("event_id", "start_utc", "side", "selection", "market_id", "outcome_id", "quote_id",
                "source_attempt_id", "quote_source", "quote_as_of_utc", "received_utc")


def consensus_indices(rows):
    """Select complete triples in ledger order. Never join across offers or borrow a probability."""
    groups = defaultdict(list)
    for i, row in enumerate(rows):
        if (row["model_version"] in CONSENSUS_MODELS and row["market"] == "Moneyline"
                and row["period"] == "Full Game"):
            groups[key(row)].append(i)
    selected = []
    for indices in groups.values():
        versions = {rows[i]["model_version"] for i in indices}
        if len(indices) != len(CONSENSUS_MODELS) or versions != set(CONSENSUS_MODELS):
            continue
        offers = set()
        for i in indices:
            row = rows[i]
            identity = tuple(row[field] for field in QUOTE_FIELDS)
            ev, odds = number(row["ev"]), number(row["odds"])
            if (not all(identity) or row["side"] not in ("Away", "Home") or row["line"] not in (None, "")
                    or row["production"] != "NO" or row["numeric_score_status"] != "SCORED_EV"
                    or row["quote_status"] != "OFFERED_PREGAME"
                    or ev is None or not math.isfinite(ev) or ev <= 0
                    or odds is None or not math.isfinite(odds) or abs(odds) < 100):
                break
            offers.add((identity, odds))
        else:
            if len(offers) == 1:
                selected.extend(indices)
    return selected


def positive_summary(rows, phases):
    """Count positive model rows separately from unique games and quoted sides."""
    models = {**phases, W8: TITLE} if any(r["model_version"] == W8 for r in rows) else phases
    groups = {label: Counter() for label in ("Original R13", *models.values())}
    signals = {version: set() for version in phases}
    contracts = set()
    for row in rows:
        ev = number(row["ev"])
        if ev is None:
            continue
        model = row["model_version"]
        counts = groups[models.get(model, "Original R13")]
        counts["scored"] += 1
        if ev > 0:
            contract = key(row)
            contracts.add(contract)
            if model in signals:
                signals[model].add(contract)
            counts[row["market"]] += 1
            counts["positive"] += 1
    shared = set.intersection(*signals.values())
    return dict(positive_rows=sum(g["positive"] for g in groups.values()),
                positive_contracts=len(contracts), positive_games=len({k[0] for k in contracts}),
                both_phases=len(shared),
                models={label: {field: g[field] for field in ("scored", "positive", *MARKETS)}
                        for label, g in groups.items()})


def headline(counts):
    return (f"{counts['positive_rows']} positive EV signals on {counts['positive_contracts']} "
            f"distinct market sides across {counts['positive_games']} games")


def report_text(summary, parent, reference, ledger):
    counts = summary["positive_ev_summary"]
    local = stamp(summary["selection_utc"]).astimezone(CENTRAL)
    outlook = summary[TITLE]
    title = "Postseason champion" if summary.get("postseason_champion") else TITLE
    w8 = counts["models"].get(TITLE)
    coverage = (f"{w8['scored']} moneylines scored. Adjusted Kelly unavailable for portfolio sizing. No spread or total pricing."
                if w8 else "Outlooks only. No challenger prices on this snapshot.")
    lines = [
        "# NCAAFB combined morning betsheet", "",
        f"Board selected {local:%B %d, %Y at %I:%M:%S %p CT} · {summary['listed_events']} listed games",
        "", "[Open the combined betsheet](betsheet.html) · [Excel](standardized_betsheet.xlsx) · "
        f"[Positive EV CSV](positive_ev.csv) · [All model rows]({ledger})", "",
        "## Positive EV", "", f"**{headline(counts)}.**",
        f"Phase 6 and Phase 7 both show positive EV on {counts['both_phases']} of those sides.",
    ]
    if "master_betsheet_pos_ev.csv" in summary.get("files", {}):
        lines.extend(["", "[Master positive EV CSV](master_betsheet_pos_ev.csv)"])
    if "consensus_selections" in summary:
        count = summary["consensus_selections"]
        lines.extend(["", "## Three-model moneyline consensus", "",
                      f"{count} selections · {count * len(CONSENSUS_MODELS)} model rows. "
                      f"Requires positive EV from Phase 6, Phase 7 and the {title.lower()} at the same price.",
                      "[Open consensus](three_model_moneylines.html) · [Consensus CSV](three_model_moneylines.csv)",
                      "", "## Breakdown by model", ""])
    lines.extend(["", "| Model | Scored EV | Positive | Moneyline | Spread | Total |",
                  "|---|---:|---:|---:|---:|---:|"])
    for name, g in counts["models"].items():
        lines.append(f"| {title if name == TITLE else name} | {g['scored']} | {g['positive']} | "
                     f"{g['Moneyline']} | {g['Spread']} | {g['Total']} |")
    lines.extend([
        "", "The market columns count positive signals. Each model can flag the same side. "
        "Only unconditional EV above zero qualifies. Consensus does not change model authority or sizing.",
        "", "## Coverage", "",
        f"{summary['model_rows']} rows across {summary['contracts']} market sides. "
        f"{summary.get('SCORED_CONDITIONAL_EV', 0)} conditional only, "
        f"{summary.get('EVALUATED_NO_PROBABILITY', 0)} evaluated without probability and "
        f"{summary.get('UNSCORED', 0)} unscored.",
        f"{title} · {outlook['forecasts']} frozen outlooks and {outlook['blocked']} blocked. "
        f"{coverage}",
        "", f"Bovada capture `{summary['capture']}`. Quote window from {parent['first_quote_utc']} "
        f"to {parent['last_quote_utc']}. Feature cutoff {summary['feature_cutoff']}. "
        f"Combined scoring {summary['score_utc']}.",
        "", "## Original R13 reference", "",
        f"[Original workbook]({reference}/standardized_betsheet.xlsx) · "
        f"[Original coverage, movement, paper results and account history]({reference}/analysis_report.md)",
        "", "The reference covers the original models only. No cash results are attributed to the new forecasts.",
    ])
    return "\n".join(lines) + "\n"


def publish_primary(run, dest):
    """Use the run directory for new refreshes and a fresh sibling for historical exports."""
    daily = run / "daily_betsheet"
    parent = json.loads((run / "run_receipt.json").read_bytes())
    summary = json.loads((daily / "receipt.json").read_bytes())
    if (summary["parent_sha256"] != sha(run / "run_receipt.json")
            or summary["capture"] != parent["capture"] or summary["mode"] != "DAILY_RESEARCH"
            or summary["production"] != "NO"):
        raise ValueError("Combined report and original run do not match")
    for folder, receipt in ((run, parent), (daily, summary)):
        if any(sha(folder / f) != digest for f, digest in receipt["files"].items()):
            raise ValueError("Changed morning evidence")
    rows = read(daily / "all.csv")
    counts = positive_summary(rows, PHASES)
    if (len(rows) != summary["model_rows"] or counts["positive_rows"] != summary["positive_rows"]
            or counts["positive_contracts"] != summary["positive_contracts"]
            or counts != summary.get("positive_ev_summary", counts)
            or read(daily / "positive_ev.csv") != [r for r in rows if (number(r["ev"]) or 0) > 0]):
        raise ValueError("Positive EV ledger mismatch")
    summary["positive_ev_summary"] = counts
    original = run / "original_r13" if "original_r13/analysis_report.md" in parent["files"] else run

    def relative(path):
        return Path(os.path.relpath(path, dest)).as_posix()

    report = report_text(summary, parent, relative(original), relative(daily / "all.csv"))
    names = ("standardized_betsheet.xlsx", "positive_ev.csv", "coverage.csv", "betsheet.html",
             "chat_display.html", "all_records_display.html", "chat_display.json",
             "all_records_display.json", "complete_export.json", "presentation_receipt.json")
    if "master_betsheet_pos_ev.csv" in summary["files"]:
        names += ("master_betsheet_pos_ev.csv",)
    consensus_paths = {}
    consensus_counts = {}
    if "consensus_selections" in summary:
        indices = consensus_indices(rows)
        if (len(indices) != summary["consensus_selections"] * len(CONSENSUS_MODELS)
                or read(daily / CONSENSUS_FILES[0]) != [rows[i] for i in indices]):
            raise ValueError("Three-model moneyline consensus mismatch")
        names += CONSENSUS_FILES
        consensus_counts["consensus_selections"] = summary["consensus_selections"]
        consensus_paths = dict(consensus_csv=str(dest / CONSENSUS_FILES[0]),
                               consensus_html=str(dest / CONSENSUS_FILES[1]))
    if dest != run:
        dest.mkdir()
    if any((dest / name).exists() for name in (*names, "analysis_report.md", "primary_receipt.json")):
        raise FileExistsError("Primary output already exists")
    files = {}
    for name in names:
        data = (daily / name).read_bytes()
        digest = hashlib.sha256(data).hexdigest()
        if digest != summary["files"][name]:
            raise ValueError("Changed daily export")
        with (dest / name).open("xb") as f:
            f.write(data)
        files[name] = digest
    with (dest / "analysis_report.md").open("x", encoding="utf-8") as f:
        f.write(report)
    files["analysis_report.md"] = sha(dest / "analysis_report.md")
    save(dest / "primary_receipt.json", dict(**consensus_counts, daily_sha256=sha(daily / "receipt.json"),
         parent_sha256=summary["parent_sha256"], files=files, positive_ev_summary=counts,
         implementation=sha(Path(__file__)), source=relative(daily), selection_utc=summary["selection_utc"]))
    return dict(**consensus_counts, **consensus_paths, output=str(dest), interactive=str(dest / "betsheet.html"),
                workbook=str(dest / "standardized_betsheet.xlsx"), report=str(dest / "analysis_report.md"),
                positive_ev=str(dest / "positive_ev.csv"), ledger=str(daily / "all.csv"),
                headline=headline(counts), positive_ev_summary=counts, original_r13=str(original))
