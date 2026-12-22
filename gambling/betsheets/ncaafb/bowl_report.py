"""Snapshot-specific local-only analysis and comparison tables."""

from collections import Counter

from .bowl_inputs import CENTRAL, stamp


def spplus_view(rows):
    for row in rows:
        if row["market"] != "Moneyline" or row["matchup_status"] != "CONFIRMED":
            continue
        p = row["published_spplus_board_second_probability"]
        yield {
            "Kickoff CT": row["tip"],
            "Matchup": row["matchup"],
            "Team": row["selection"],
            "Price": row["odds"],
            "SP+ win": None if p is None else p if row["side"] == "Home" else 1 - p,
            "SP+ ML EV": row["published_spplus_ml_ev_research"],
            "Source status": row["published_spplus_ml_ev_status"],
        }


def report(out, summary, schedule, rows, tracking, account):
    def local(clock):
        return stamp(clock).astimezone(CENTRAL).strftime("%Y-%m-%d %I:%M:%S %p CT")

    title = "# NCAAFB original R13 reference" if out.name == "original_r13" else "# NCAAFB postseason research"
    lines = [
        title if rows else "# NCAAFB results update",
        "",
        f"Board cutoff {local(summary['selection_utc'])}. Capture {summary['capture']}.",
        "Research only. Regular-season R13 extrapolation with retrospective inputs, no production authority.",
        "The feature cutoff is December 15 at 22:18:26 UTC. Target outcomes are masked. "
        "The release uses the original 48-game population with a separate calculation for late CFP pairings.",
        "",
        "## Coverage",
        "",
        f"{sum(g['status'] == 'STATUS_FINAL' for g in schedule)} confirmed postseason finals.",
    ]
    if not rows:
        lines.append("No pregame board was scored. A positive EV summary is unavailable.")
    if rows:
        lines.extend(
            [
                f"{len(rows)} model rows and {sum(r['ev'] is not None for r in rows)} unconditional EV estimates. "
                f"{sum(r['ev'] is not None and r['ev'] > 0 for r in rows)} positive estimates.",
                f"{summary['scheduled_games']} confirmed matchups out of {summary['listed_events']} listings. "
                f"{summary['price_or_line_moves']} market sides moved and {summary['new_positive']} model rows became positive.",
                f"SP+ matched {summary['spplus_games']} games. Published ML comparisons are unverified. "
                "No margin-to-probability conversion. See spplus_source.json for retrieval evidence.",
                "",
                "| Model | EV | Conditional | Pass without probability | Unscored |",
                "|---|---:|---:|---:|---:|",
            ]
        )
        for name in sorted({r["model_version"] for r in rows}):
            counts = Counter(r["numeric_score_status"] for r in rows if r["model_version"] == name)
            lines.append(
                f"| {name} | {counts['SCORED_EV']} | {counts['SCORED_CONDITIONAL_EV']} | "
                f"{counts['EVALUATED_NO_PROBABILITY']} | {counts['UNSCORED']} |"
            )
        lines.extend(
            [
                "",
                "See coverage.csv for per-game reasons and positive_ev.csv for the unconditional positive set.",
            ]
        )
    lines.extend(
        [
            "",
            "## Hypothetical performance",
            "",
            "One latest pregame observation per game, side and model. Both sides are dependent. "
            "Brier score measures win versus non-win. Conditional groups omit pushes. "
            "Returns are diagnostics with no staking or portfolio interpretation.",
        ]
    )
    for r in tracking.get("paper_performance", []):
        lines.append(
            f"- {r['model']} / {r['segment'] or 'No segment'} / {r['cohort']} "
            f"across {r['games']} games and {r['rows']} sides. Win Brier {r['win_brier']:.4f}, "
            f"flat return {r['flat_roi']:+.2%}, total {r['paper_units']:+.3f} units."
        )
    lines.extend(
        [
            "",
            "## Reconciled account history",
            "",
            f"Account check {account.get('status', 'UNAVAILABLE')}. "
            f"Export through {account.get('as_of', 'unknown')}. "
            f"Attribution {account.get('model_link', 'unavailable')}.",
            "Pregame settled main-market singles. Cash combines locked and unlocked funds. "
            "Bonus-wallet changes are separate. Repeated historical model references are non-additive.",
        ]
    )
    for r in account.get("summary", []):
        lines.append(
            f"- {r['market']} across {r['tickets']} tickets. Cash {r['cash_pnl']:+.2f} USD, "
            f"{r['cash_per_ticket']:+.2f} USD per ticket and {r['bonus_pnl']:+.2f} bonus units."
        )
    lines.extend(
        [
            "",
            "Source clocks and digests are in sources.json, the Bovada capture, account_summary.json "
            "and run_receipt.json. Results are descriptive. Rerun after opponent or price changes.",
        ]
    )
    with (out / "analysis_report.md").open("x", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
