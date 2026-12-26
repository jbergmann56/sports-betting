"""Build V4-scorer-ready feature rows for NCAABB from a parsed Bovada board plus the
current/prior-season SRS ratings (``ncaabb_current_srs``).

This is item A of ``claude/2026-12-22-ncaabb-automated-betsheet-plan.md``: turn today's
board + today's ratings into the exact row shape
``legacy_models/ncaabb_v4/score_ncaabb_v4.py`` requires (see its own ``required`` column
list), the same way the frozen Nov-1-2026 golden fixture's
``tests/golden/fixtures/NCAABB_V4_20261101/inputs/prepare_and_score.py`` built
``V4_scoring_inputs.csv`` — but driven by the manual paste parser
(``gambling/betsheets/ncaabb_operational/bovada_paste.py``) instead of the raw Bovada API
JSON that fixture used, since that raw API isn't reachable from this session.

Calendar convention, not an original WEEK code: no NCAABB week source exists in this repo
for real production dates. ``season_week`` is ``1 + whole weeks since the current
season's first scheduled game date`` (Berg confirmed 2026-12-23, docs/sports/ncaabb.md),
computed by ``gambling.features.ncaabb_calendar`` -- the same arithmetic the manual
``daily_features`` path uses, anchored 2026-11-01 for 2027. It decides the week-8
early/late cutover in ``legacy_models/ncaabb_v4/ncaabb_models.py::week_early``.
"""
from __future__ import annotations

import re
import unicodedata
from dataclasses import dataclass
from datetime import date, datetime, timezone
from typing import Optional

import pandas as pd

from gambling.features.ncaabb_calendar import season_week as calendar_season_week
from gambling.features.ncaabb_current_srs import (
    SeasonRatings,
    d1_final_games,
    games_played_before,
    prior_and_current_ratings,
    season_end_ratings,
)

NAME_COLUMNS = ["location", "name", "display_name", "short_display_name", "abbreviation"]


def normalize_name(s: str) -> str:
    """Exact port of prepare_and_score.py::norm — same normalization, so the same
    Bovada team-name quirks (accents, "(#12)" ranking prefixes, punctuation) resolve
    the same way the frozen fixture already proved works."""
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode()
    s = re.sub(r"\s*\(#\d+\)", "", s).lower()
    return re.sub("[^a-z0-9]", "", s.replace("&", "and"))


def team_name_lookup(schedule: pd.DataFrame) -> dict[str, int]:
    """Build a normalized-name -> team_id lookup from every name field the schedule
    carries for both sides, so a Bovada name like "Illinois" or "Illinois Fighting
    Illini" matches the same team_id regardless of which name Bovada displays."""
    lookup: dict[str, int] = {}
    for side in ["away", "home"]:
        id_col = f"{side}_id"
        for col in NAME_COLUMNS:
            full = f"{side}_{col}"
            if full not in schedule:
                continue
            for name, team_id in zip(schedule[full], schedule[id_col]):
                if pd.isna(name) or pd.isna(team_id):
                    continue
                lookup[normalize_name(str(name))] = int(team_id)
    return lookup


def season_start_date(schedule: pd.DataFrame) -> date:
    """The current season's first scheduled game date (any status) — the anchor for
    the disclosed ``season_week`` convention, not a canonical source."""
    return schedule["game_date"].min().date()


def season_week_for(schedule: pd.DataFrame, as_of_date: date) -> tuple[int, str]:
    start = season_start_date(schedule)
    week = calendar_season_week(as_of_date, start)  # shared arithmetic; refuses pre-start dates
    reason = (
        f"Disclosed convention: 1 + weeks since the current season's first scheduled "
        f"game ({start.isoformat()}). No canonical NCAABB week code exists in this repo."
    )
    return week, reason


def schedule_lookup(schedule: pd.DataFrame) -> dict[frozenset, pd.Series]:
    """Every scheduled game (any status) keyed by its two team ids, for neutral-site
    and tip-time cross-checks — mirrors the fixture's ``schedule`` dict, built from the
    full schedule feed instead of two days of raw ESPN events."""
    out: dict[frozenset, pd.Series] = {}
    for _, row in schedule.iterrows():
        if pd.isna(row["away_id"]) or pd.isna(row["home_id"]):
            continue
        out[frozenset([int(row["away_id"]), int(row["home_id"])])] = row
    return out


@dataclass
class FeatureRowResult:
    board: pd.DataFrame
    inputs: pd.DataFrame
    exceptions: pd.DataFrame
    manifest: dict


def build_feature_rows(
    parsed_board: list[dict],
    current_schedule: pd.DataFrame,
    prior_schedule: pd.DataFrame,
    as_of_date: date,
    captured_utc: datetime,
    current_season_label: int,
    prior_season_label: int,
) -> FeatureRowResult:
    """``parsed_board``: ``bovada_paste.parse()`` output (away_team, home_team,
    tip_local, away_spread, home_spread, spread_away_odds, spread_home_odds,
    away_moneyline, home_moneyline, total_line, over_odds, under_odds).
    ``current_schedule`` / ``prior_schedule``: full sportsdataverse schedule frames
    (``ncaabb_current_srs.load_schedule`` output) for the current and prior seasons.
    """
    current = prior_and_current_ratings(prior_schedule, current_schedule, as_of_date)
    prior_only = season_end_ratings(prior_schedule)
    games_before = games_played_before(current_schedule, as_of_date)
    names = team_name_lookup(current_schedule)
    schedule_by_teams = schedule_lookup(current_schedule)
    g_current = d1_final_games(current_schedule, before=datetime(as_of_date.year, as_of_date.month, as_of_date.day, tzinfo=timezone.utc))
    rating_max_result_date = g_current["game_date"].max().date().isoformat() if len(g_current) else None
    season_week, week_reason = season_week_for(current_schedule, as_of_date)

    board_rows: list[dict] = []
    ready_rows: list[dict] = []
    exception_rows: list[dict] = []

    for i, b in enumerate(parsed_board):
        away_name, home_name = b["away_team"], b["home_team"]
        aid = names.get(normalize_name(away_name))
        hid = names.get(normalize_name(home_name))
        _raw_tip = pd.to_datetime(b["tip_local"]) if b.get("tip_local") else None
        if _raw_tip is None:
            tip = None
        elif _raw_tip.tzinfo is None:
            # bovada_paste.py gives a naive Central wall-clock string.
            tip = _raw_tip.tz_localize("America/Chicago").tz_convert(timezone.utc)
        else:
            # a live capture's QuoteSide.start_utc is already tz-aware (UTC).
            tip = _raw_tip.tz_convert(timezone.utc)

        reasons: list[str] = []
        if aid is None:
            reasons.append(f"Away team not matched to a team_id: {away_name!r}")
        if hid is None:
            reasons.append(f"Home team not matched to a team_id: {home_name!r}")
        if tip is None:
            reasons.append("No tip time parsed for this block")

        d1 = aid is not None and hid is not None and aid in current.ratings and hid in current.ratings
        if (aid is not None and hid is not None) and not d1:
            reasons.append("Missing current-season rating for one or both teams (not D1-rated)")
        if aid is not None and aid not in prior_only.ratings:
            reasons.append(f"No prior-season rating for away team_id {aid} (new D1 program?)")
        if hid is not None and hid not in prior_only.ratings:
            reasons.append(f"No prior-season rating for home team_id {hid} (new D1 program?)")

        game_date = tip.date().isoformat() if tip else None
        if tip is not None and tip <= captured_utc:
            reasons.append("Captured after scheduled tip / not a pregame quote")

        event_id = b.get("event_id")
        row: dict = {
            "game_id": f"BOVADA_{event_id}" if event_id else f"BOVADA_PASTE_{i:04d}",
            "season": current_season_label,
            "game_date": game_date,
            "start_time_utc": None,  # filled in below once tip is finalized (paste or schedule fallback)
            "away_id": aid,
            "home_id": hid,
            "away_team": away_name,
            "home_team": home_name,
            "quote_captured_utc": captured_utc.isoformat(),
            "season_week": season_week,
            "model_week_source": week_reason,
            "model_srs_snapshot_season": prior_season_label,
            "away_games_before": games_before.get(aid, 0) if aid is not None else None,
            "home_games_before": games_before.get(hid, 0) if hid is not None else None,
            "away_score": None, "home_score": None,
            "actual_away_margin": None, "actual_total": None,
            "away_win": None, "home_win": None,
            "rating_asof_date": as_of_date.isoformat(),
            "rating_max_result_date": rating_max_result_date,
            "pregame_no_future_results": True,
            "prior_scoring_baseline_per_team": current.baseline_per_team,
            "rating_method": (
                "Original ridge graph v1 (ridge weight=5); current-season pregame layer "
                "via gambling.features.ncaabb_current_srs.prior_and_current_ratings, "
                "point-in-time"
            ),
            "d1_vs_d1": bool(d1),
            "away_srs_slope_28d": None,
            "home_srs_slope_28d": None,
            "neutral_site": False,
        }

        match = schedule_by_teams.get(frozenset([t for t in (aid, hid) if t is not None]))
        tip_source = "bovada_paste"
        if match is not None:
            row["neutral_site"] = bool(match.get("neutral_site", False))
            if tip is not None and pd.notna(match.get("game_date")):
                sched_tip = match["game_date"]
                if abs((sched_tip - tip).total_seconds()) > 3600:
                    reasons.append("Schedule start mismatch >1h")
            elif tip is None and pd.notna(match.get("game_date")):
                # Bovada's paste groups consecutive same-time games under one shared
                # time header; a copy that starts mid-group can clip that header off
                # the first game in it. Recover the real tip from the schedule feed
                # instead of blocking the row -- disclosed via tip_time_source, not
                # silently treated as if Bovada itself gave us this time.
                tip = match["game_date"]
                tip_source = "schedule_fallback (tip missing from paste; recovered by team-name match)"
                reasons = [r for r in reasons if r != "No tip time parsed for this block"]
                # The pregame check above ran before the tip was known; apply it now.
                if tip <= captured_utc:
                    reasons.append("Captured after scheduled tip / not a pregame quote")
        else:
            reasons.append("No matching scheduled game found for cross-check")
        row["tip_time_source"] = tip_source
        row["start_time_utc"] = tip.isoformat() if tip is not None else None
        row["game_date"] = tip.date().isoformat() if tip is not None else row["game_date"]

        for side, team_id in [("away", aid), ("home", hid)]:
            if team_id is not None and team_id in current.ratings:
                r = current.ratings[team_id]
                row[f"{side}_srs_pregame"] = r.srs
                row[f"{side}_osrs_pregame"] = r.osrs
                row[f"{side}_def_allowance_pregame"] = r.def_allowance
            if team_id is not None and team_id in prior_only.ratings:
                r = prior_only.ratings[team_id]
                row[f"{side}_prior_srs"] = r.srs
                row[f"{side}_prior_osrs"] = r.osrs
                row[f"{side}_prior_def_allowance"] = r.def_allowance

        for market_field in [
            "away_spread", "home_spread", "spread_away_odds", "spread_home_odds",
            "away_moneyline", "home_moneyline", "total_line", "over_odds", "under_odds",
        ]:
            row[market_field] = b.get(market_field)
        for market, status_key in [("spread", "spread_time_status"), ("total", "total_time_status"), ("moneyline", "moneyline_time_status")]:
            if market == "moneyline" and (row.get("away_moneyline") is None or row.get("home_moneyline") is None):
                row[status_key] = "Missing"
            elif tip is not None and tip > captured_utc:
                row[status_key] = "Verified before scheduled tip"
            else:
                row[status_key] = "Captured after scheduled tip" if tip is not None else "Missing"
            row[f"{market}_snapshot_utc"] = captured_utc.isoformat()
            row[f"{market}_source"] = b.get("source") or "Manual Bovada paste (bovada_paste.py)"

        row["input_status"] = "BLOCKED: " + "; ".join(reasons) if reasons else "Ready"
        board_rows.append(row)
        if reasons:
            exception_rows.append({k: row.get(k) for k in ["game_id", "away_team", "home_team", "input_status"]})
        else:
            ready_rows.append(row)

    manifest = {
        "captured_utc": captured_utc.isoformat(),
        "rating_asof_date": as_of_date.isoformat(),
        "rating_max_result_date": rating_max_result_date,
        "events": len(board_rows),
        "ready": len(ready_rows),
        "blocked": len(exception_rows),
        "season_week": season_week,
        "season_week_source": week_reason,
        "model": "Authoritative V4 through-2025 production bundle; no model refit",
        "rating_source": "Original V1 ridge-graph reconstruction, extended to the current season",
        "rating_source_url": "https://github.com/sportsdataverse/sportsdataverse-data/releases/download/espn_mens_college_basketball_schedules/mbb_schedule_{season}.csv",
        "rating_prior_weight": 5,
        "baseline_current": current.baseline_per_team,
        "baseline_prior": prior_only.baseline_per_team,
        "known_gap": "srs_slope_28d not computed; prior-season anchor for the PRIOR season itself is a zero-prior bootstrap, not the original historical reconstruction",
        "sizing": "Original V4 evidence-factor Adjusted Kelly; not joint portfolio Kelly",
        "cash_wagers_submitted": 0,
    }

    return FeatureRowResult(
        board=pd.DataFrame(board_rows),
        inputs=pd.DataFrame(ready_rows),
        exceptions=pd.DataFrame(exception_rows),
        manifest=manifest,
    )
