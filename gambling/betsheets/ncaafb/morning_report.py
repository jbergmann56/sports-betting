"""Publish the combined view from sealed evidence without touching either ledger."""
from collections import Counter
import hashlib
import json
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
    w8 = counts["models"].get(TITLE)
    coverage = (f"{w8['scored']} moneylines scored. Diagnostic Full Kelly only. No spread or total pricing."
                if w8 else "Outlooks only. No challenger prices on this snapshot.")
    lines = [
        "# NCAAFB combined morning betsheet", "",
        f"Board selected {local:%B %d, %Y at %I:%M:%S %p CT} · {summary['listed_events']} listed games",
        "", "[Open the combined betsheet](betsheet.html) · [Excel](standardized_betsheet.xlsx) · "
        f"[Positive EV CSV](positive_ev.csv) · [All model rows]({ledger})", "",
        "## Positive EV", "", f"**{headline(counts)}.**",
        f"Phase 6 and Phase 7 both show positive EV on {counts['both_phases']} of those sides.",
        "", "| Model | Scored EV | Positive | Moneyline | Spread | Total |",
        "|---|---:|---:|---:|---:|---:|",
    ]
    for name, g in counts["models"].items():
        lines.append(f"| {name} | {g['scored']} | {g['positive']} | "
                     f"{g['Moneyline']} | {g['Spread']} | {g['Total']} |")
    lines.extend([
        "", "The market columns count positive signals. Each model can flag the same side. "
        "Only unconditional EV above zero qualifies. Research only, with zero allocation.",
        "", "## Coverage", "",
        f"{summary['model_rows']} rows across {summary['contracts']} market sides. "
        f"{summary.get('SCORED_CONDITIONAL_EV', 0)} conditional only, "
        f"{summary.get('EVALUATED_NO_PROBABILITY', 0)} evaluated without probability and "
        f"{summary.get('UNSCORED', 0)} unscored.",
        f"Postseason challenger · {outlook['forecasts']} frozen outlooks and {outlook['blocked']} blocked. "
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
    save(dest / "primary_receipt.json", dict(daily_sha256=sha(daily / "receipt.json"),
         parent_sha256=summary["parent_sha256"], files=files, positive_ev_summary=counts,
         implementation=sha(Path(__file__)), source=relative(daily), selection_utc=summary["selection_utc"]))
    return dict(output=str(dest), interactive=str(dest / "betsheet.html"),
                workbook=str(dest / "standardized_betsheet.xlsx"), report=str(dest / "analysis_report.md"),
                positive_ev=str(dest / "positive_ev.csv"), ledger=str(daily / "all.csv"),
                headline=headline(counts), positive_ev_summary=counts, original_r13=str(original))
