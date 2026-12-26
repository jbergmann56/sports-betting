"""betsheet_run_v1 row contract (migration step N2; see docs/betsheets/shared-contract.md).

One row per (quoted side x model release). The core is the 54-column shared sheet
(``gambling.scoring.sheet.COLUMNS``) plus a small set of additive columns; sport-specific diagnostics live in a
prefixed extension (``nba_*``). Nothing here re-scores, re-tiers or authorizes anything:

* ``original_tier`` / ``p_*`` / ``ev`` / ``full_kelly`` / ``adjusted_kelly`` stay exactly what the frozen scorer
  produced (D1). A side the frozen rule never evaluated keeps tier ``NONE``.
* The broad V3 probability a runtime may compute for every side is **research** (D3): ``research_*`` columns with
  their source named and ``research_authorization=RESEARCH_ONLY_NOT_AUTHORIZED``. It never feeds the tier, status
  or sizing.
* Adjusted Kelly has one certification vocabulary plus an explicit open-exposure status (D2).
* A start time that was not supplied stays unknown (D4 groundwork).

``merge_nba_runtime`` overlays the runtime workbook rows on the daily sheet rows. It refuses disagreement between
the two model computations and refuses any row that cannot be matched, rather than choosing silently.
"""
from __future__ import annotations

import re
from typing import Iterable, Mapping, Optional, Sequence

from gambling.scoring.sheet import COLUMNS as CORE_COLUMNS
from gambling.accounts.cash_windows import FIELDS as CASH_FIELDS

CONTRACT = "betsheet_run_v1"
RUNTIME_NOT_EVALUATED_REASON = "side not evaluated by frozen rule"

ADJUSTED_KELLY_CERTIFICATIONS = ("PORTFOLIO_CERTIFIED", "LEGACY_NOT_PORTFOLIO_CERTIFIED", "RELEASE_METHOD_AS_RECORDED")
EXPOSURE_STATUSES = ("OPEN_EXPOSURE_NOT_SUPPLIED", "OPEN_EXPOSURE_APPLIED", "UNKNOWN_TICKET_TIME", "UNKNOWN_COVERAGE")
START_TIME_STATUSES = ("KNOWN", "UNKNOWN_NOT_SUPPLIED")
RESEARCH_AUTHORIZATION = "RESEARCH_ONLY_NOT_AUTHORIZED"

# --- additive core columns (after the 54 shared columns) -------------------------------------------------------
ADDITIONS = [
    "start_time_status", "snapshot_label", "evidence_category", "verification_status", "contract_id",
    "adjusted_kelly_exposure_status",
    "research_probability_source", "research_release_id", "research_tier",
    "research_p_win", "research_p_push", "research_p_loss", "research_p_win_given_decisive",
    "research_ev", "research_full_kelly", "research_authorization",
    "source_history_sha256_16", "source_quotes_sha256_16",
    # N3-N5: intake provenance, run identity, cash P&L block and open exposure (accounts database only)
    "run_id", "source_kind", "quote_freshness", "start_time_source", "board_sha256",
    "cash_pnl", "cash_stake", "cash_n_bets", "cash_pnl_per_bet", "cash_coverage",
    "open_exposure_status", "open_exposure_count", "open_exposure_risk",
    # retrospective attribution under the current releases (never pre-bet evidence; never summed with cash_*)
    "cash_retro_pnl", "cash_retro_stake", "cash_retro_n_bets", "cash_retro_pnl_per_bet", "cash_retro_basis",
]
SOURCE_KINDS = ("USER_PASTED", "PUBLIC_FEED_CAPTURE", "ARCHIVED_CAPTURE")
QUOTE_FRESHNESS = ("CAPTURE_TIMESTAMPED", "USER_ASSERTED_PREGAME", "HISTORICAL_OR_UNVERIFIED")

NBA_EXTENSION_COLUMNS = [
    "nba_snapshot_label", "nba_betline", "nba_model_name", "nba_model_version", "nba_probability_framework",
    "nba_original_probability_basis", "nba_segment", "nba_segment_total_pnl", "nba_segment_pnl_per_bet",
    "nba_dunks_threes_ev", "nba_dunks_threes_status", "nba_espn_bpi_ev", "nba_espn_bpi_status",
    "nba_forecastcard_ev", "nba_forecastcard_status",
    "nba_actual_attributable_pnl", "nba_actual_attributable_pnl_per_bet", "nba_actual_wager_count",
    "nba_actual_attribution_basis", "nba_production_qualification", "nba_native_tier_check",
    "nba_same_opportunity_group", "nba_edge_metric", "nba_model_home_margin", "nba_model_total",
    "nba_structural_home_win_p", "nba_runtime_scored_utc", "nba_runtime_reason",
    # NBA betsheet authoritative fields (2026-12-08): three separate statuses, never conflated
    "nba_qualification", "nba_bet_status", "nba_signal_status",
    *("nba_cash_" + f for f in CASH_FIELDS),
    "nba_prior_line", "nba_prior_odds", "nba_prior_ev", "nba_prior_basis",
]
QUALIFICATIONS = ("Production-qualified", "Challenger", "Research", "Shadow", "Pass", "Not evaluated")
SIGNAL_STATUSES = ("NEW", "EXISTING", "CHANGED", "REMOVED", "NOT_A_SIGNAL", "NO_PREVIOUS_SHEET")

V1_COLUMNS = list(CORE_COLUMNS) + ADDITIONS + NBA_EXTENSION_COLUMNS

# NFL extension (step F3). One row per quoted side x release, as for NBA. The slate-cutoff releases are the decision
# columns; the stale (FROZEN_ASOF_FALLBACK) counterpart of each is attached as a comparison, never as authority.
NFL_FEATURE_CUTOFFS = ("SLATE_BOUNDARY", "FROZEN_ASOF_FALLBACK")
NFL_EXTENSION_COLUMNS = [
    "nfl_week", "nfl_feature_cutoff", "nfl_slate_boundary",
    "nfl_comparison_release_id", "nfl_comparison_tier", "nfl_comparison_status", "nfl_comparison_p_win",
    "nfl_comparison_ev", "nfl_comparison_full_kelly",
    "nfl_quote_freshness_game", "nfl_start_time_conflict",
    "nfl_baseline_source", "nfl_baseline_status", "nfl_baseline_p_win", "nfl_baseline_authorization",
    # three separate fields, never combined (claude/nba-authoritative-fields.md)
    "nfl_qualification", "nfl_bet_status", "nfl_signal_status",
    # nfl/5 (2026-12-22): sheet data points. Account fields (cash windows) and display fields are excluded from the
    # 93 model-only fields, so v4 archives and the research comparator are unchanged.
    *("nfl_cash_" + f for f in CASH_FIELDS),
    "nfl_baseline_ev",
    # opening price: first public Bovada pregame quote for the contract's event, market and side before the run
    "nfl_open_line", "nfl_open_odds", "nfl_open_as_of_utc", "nfl_open_line_change", "nfl_open_decimal_change",
]
NFL_DISPLAY_FIELDS = ("nfl_baseline_ev", "nfl_open_line", "nfl_open_odds", "nfl_open_as_of_utc",
                      "nfl_open_line_change", "nfl_open_decimal_change")
NFL_QUALIFICATIONS = ("Production-qualified", "Challenger", "Research", "Shadow", "Pass", "Not evaluated")
NFL_SIGNAL_STATUSES = ("NEW", "EXISTING", "CHANGED", "REMOVED", "NOT_A_SIGNAL", "NO_PREVIOUS_SHEET")
NFL_V1_COLUMNS = list(CORE_COLUMNS) + ADDITIONS + NFL_EXTENSION_COLUMNS
NFL_BASELINE_AUTHORIZATION = "EXTERNAL_BASELINE_NOT_AUTHORIZED"
MAP_KINDS = ("core", "research", "ext", "key", "check", "split", "structural", "derived", "removed")
# Runtime columns the user removed from the NBA betsheet on 2026-12-08: Hoops (provider unidentified) and the
# hypothetical-unit backtest/paper columns (the sheet reports actual cash only). Not copied into v1.
REMOVED_REASON = "removed by the user 2026-12-08 (docs/betsheets/nba-authoritative-fields.md)"


class ContractError(ValueError):
    """The inputs disagree or cannot be matched; the contract never resolves that silently."""


# --- runtime (66 NBA columns) -> v1 map ----------------------------------------------------------------------------
# kind: core/research/ext = copied into that v1 column; key = row identity; check = must agree with the daily
# (core) value; split = depends on the runtime row class (see _SPLIT); structural = selects/merges rows; derived =
# recomputable from kept fields (verified in tests) and therefore not stored.
RUNTIME_COLUMN_MAP: dict[str, tuple[str, str]] = {
    "Snapshot": ("ext", "nba_snapshot_label"),
    "Evidence Category": ("core", "evidence_category"),
    "Tip CT": ("check", "start_time_ct"),
    "Game": ("check", "away,home"),
    "Betline": ("ext", "nba_betline"),
    "Model Name": ("ext", "nba_model_name"),
    "Release ID": ("key", "model_release_id"),
    "Registry Role": ("check", "release_role"),
    "Segment": ("ext", "nba_segment"),
    "Total Profit/Loss": ("ext", "nba_segment_total_pnl"),
    "Profit/Loss per Bet": ("ext", "nba_segment_pnl_per_bet"),
    "Model Role": ("check", "recorded_role"),
    "Signal Class": ("structural", "selects the original-tier row or the broad-research row"),
    "Original Tier": ("split", "original_tier|research_tier"),
    "Market": ("key", "market"),
    "Side": ("key", "side"),
    "Line": ("check", "line"),
    "American Odds": ("check", "american_odds"),
    "Probability Basis": ("split", "nba_original_probability_basis|research_probability_source"),
    "P(Win)": ("split", "p_win|research_p_win"),
    "P(Push)": ("split", "p_push|research_p_push"),
    "P(Loss)": ("split", "p_loss|research_p_loss"),
    "P(Win|Decisive)": ("split", "p_win_given_decisive|research_p_win_given_decisive"),
    "Break-even P(Win|Decisive)": ("derived", "1/(1+b)"),
    "Probability Edge": ("derived", "P(Win|Decisive) - break-even"),
    "EV (per 1u risked)": ("split", "ev|research_ev"),
    "EV Basis": ("derived", "constant UNCONDITIONAL_PUSH_AWARE"),
    "EV | Decisive (conditional)": ("derived", "b*P(Win|Decisive) - (1 - P(Win|Decisive))"),
    "Frozen Scorer EV (cond. non-push)": ("check", "legacy_ev"),
    "Full Kelly": ("split", "full_kelly|research_full_kelly"),
    "Adjusted Kelly": ("check", "adjusted_kelly"),
    "Adjusted Kelly Status": ("core", "adjusted_kelly_exposure_status"),
    "Dunks & Threes EV": ("ext", "nba_dunks_threes_ev"),
    "Dunks & Threes Status": ("ext", "nba_dunks_threes_status"),
    "Forecast Card EV": ("ext", "nba_forecastcard_ev"),
    "Forecast Card Status": ("ext", "nba_forecastcard_status"),
    "Hoops EV": ("removed", REMOVED_REASON),
    "Hoops Status": ("removed", REMOVED_REASON),
    "Historical Sample Size": ("removed", REMOVED_REASON),
    "Historical Backtest Cash P&L ($)": ("removed", REMOVED_REASON),
    "Historical Backtest Cash P&L per Bet ($)": ("removed", REMOVED_REASON),
    "Historical Hypothetical Bet Count": ("removed", REMOVED_REASON),
    "Historical Evidence Basis": ("removed", REMOVED_REASON),
    "Prospective Paper Bets (settled)": ("removed", REMOVED_REASON),
    "Prospective Paper Cash P&L ($)": ("removed", REMOVED_REASON),
    "Prospective Paper Basis": ("removed", REMOVED_REASON),
    "Actual Attributable P&L ($)": ("ext", "nba_actual_attributable_pnl"),
    "Actual Attributable P&L per Bet ($)": ("ext", "nba_actual_attributable_pnl_per_bet"),
    "Actual Wager Count": ("ext", "nba_actual_wager_count"),
    "Actual Attribution Basis": ("ext", "nba_actual_attribution_basis"),
    "Production Qualification": ("ext", "nba_production_qualification"),
    "Verification Status": ("core", "verification_status"),
    "Native Tier Check": ("ext", "nba_native_tier_check"),
    "Same-Opportunity Group": ("ext", "nba_same_opportunity_group"),
    "Edge Metric": ("ext", "nba_edge_metric"),
    "Model Home Margin": ("ext", "nba_model_home_margin"),
    "Model Total": ("ext", "nba_model_total"),
    "Structural Home Win P": ("ext", "nba_structural_home_win_p"),
    "Event ID": ("check", "event_id"),
    "Price ID": ("key", "quote_id"),
    "Contract ID": ("core", "contract_id"),
    "Quote As-Of UTC": ("check", "quote_as_of_utc"),
    "Scored UTC": ("ext", "nba_runtime_scored_utc"),
    "Model Version": ("ext", "nba_model_version"),
    "Probability Framework": ("ext", "nba_probability_framework"),
    "History SHA-256": ("core", "source_history_sha256_16"),
    "Quotes SHA-256": ("core", "source_quotes_sha256_16"),
    "Reason": ("ext", "nba_runtime_reason"),
}
# Runtime columns that only some runs write (nba_fullmarket.OPTIONAL): absent -> null, never a missing-column error.
OPTIONAL_RUNTIME_COLUMN_MAP = {
    "ESPN BPI EV": ("ext", "nba_espn_bpi_ev"),
    "ESPN BPI Status": ("ext", "nba_espn_bpi_status"),
}
ORIGINAL, BROAD = "Original production tier", "Broad-market research"
_SPLIT = {  # runtime column -> (original-row destination or None=check only, broad-row destination)
    "Original Tier": (None, "research_tier"),
    "Probability Basis": ("nba_original_probability_basis", "research_probability_source"),
    "P(Win)": (None, "research_p_win"), "P(Push)": (None, "research_p_push"), "P(Loss)": (None, "research_p_loss"),
    "P(Win|Decisive)": (None, "research_p_win_given_decisive"),
    "EV (per 1u risked)": (None, "research_ev"), "Full Kelly": (None, "research_full_kelly"),
}
_ORIGINAL_CHECKS = {  # original-row runtime column -> daily/core column that must agree
    "Original Tier": "original_tier", "P(Win)": "p_win", "P(Push)": "p_push", "P(Loss)": "p_loss",
    "EV (per 1u risked)": "ev", "Full Kelly": "full_kelly",
    "Frozen Scorer EV (cond. non-push)": "legacy_ev", "Adjusted Kelly": "adjusted_kelly",
}
_NUMERIC_TOL = 1e-12
_UNAVAILABLE = ("UNAVAILABLE",)


# --- helpers -------------------------------------------------------------------------------------------------------
def _blank(v) -> bool:
    return v is None or v == ""


def _num(v) -> Optional[float]:
    return None if _blank(v) else float(v)


def _same(a, b, tol=_NUMERIC_TOL) -> bool:
    if _blank(a) and _blank(b):
        return True
    if _blank(a) or _blank(b):
        return False
    try:
        return abs(float(a) - float(b)) <= tol
    except (TypeError, ValueError):
        return str(a) == str(b)


# the runtime's placeholder when no D&T input was given; v1 replaces it with nba_v1.DUNKS_NOT_SUPPLIED
_DEFAULT_BASELINE_STATUS = "UNAVAILABLE: no contemporaneous Dunks & Threes forecast"


def _clean(v):
    """Runtime sentinels: blank and the text UNAVAILABLE (a stated absence) both become null."""
    if _blank(v) or (isinstance(v, str) and v.startswith(_UNAVAILABLE)):
        return None
    return v


def parse_runtime_adjusted_kelly_status(text: str) -> tuple[Optional[str], Optional[str]]:
    """(certification, exposure_status) from the runtime's free-text Adjusted Kelly status (D2)."""
    if _blank(text) or text.startswith("UNAVAILABLE"):
        return None, None
    if text.startswith("SHADOW_ONLY") and "not certified" in text:
        exposure = "OPEN_EXPOSURE_NOT_SUPPLIED" if "existing open exposure NOT SUPPLIED" in text else None
        if exposure is None:
            raise ContractError(f"Adjusted Kelly status has no recognized exposure statement: {text!r}")
        return "LEGACY_NOT_PORTFOLIO_CERTIFIED", exposure
    raise ContractError(f"unrecognized Adjusted Kelly status text: {text!r}")


def _row_key(r: Mapping) -> tuple:
    return (r.get("quote_id"), r.get("model_release_id"))


# --- validation ------------------------------------------------------------------------------------------------------
def validate_v1(rows: Sequence[Mapping]) -> list[str]:
    """Contract violations (empty list = clean). Reports every problem; fixes nothing."""
    problems, seen = [], set()
    for r in rows:
        k = _row_key(r)
        if k in seen:
            problems.append(f"DUPLICATE_ROW_KEY {k}")
        seen.add(k)
        if r.get("model_status") == "NOT_EVALUATED_BY_MODEL":
            if r.get("original_tier") != "NONE":
                problems.append(f"NOT_EVALUATED_TIER {k}: original_tier={r.get('original_tier')!r}")
            if not all(_blank(r.get(x)) for x in ("p_win", "p_loss", "ev", "full_kelly", "adjusted_kelly")):
                problems.append(f"NOT_EVALUATED_PRICED {k}")
        research = [x for x in ("research_p_win", "research_ev", "research_full_kelly") if not _blank(r.get(x))]
        if research and _blank(r.get("research_probability_source")):
            problems.append(f"RESEARCH_WITHOUT_SOURCE {k}")
        if research and r.get("research_authorization") not in (None, "", RESEARCH_AUTHORIZATION):
            problems.append(f"RESEARCH_AUTHORIZATION {k}: {r.get('research_authorization')!r}")
        if not _blank(r.get("adjusted_kelly")):
            if _blank(r.get("adjusted_kelly_certification")) or _blank(r.get("adjusted_kelly_exposure_status")):
                problems.append(f"ADJUSTED_KELLY_UNLABELLED {k}")
            elif r["adjusted_kelly_certification"] not in ADJUSTED_KELLY_CERTIFICATIONS:
                problems.append(f"ADJUSTED_KELLY_VOCABULARY {k}: {r['adjusted_kelly_certification']!r}")
            elif r["adjusted_kelly_exposure_status"] not in EXPOSURE_STATUSES:
                problems.append(f"ADJUSTED_KELLY_VOCABULARY {k}: {r['adjusted_kelly_exposure_status']!r}")
        if r.get("start_time_status") == "UNKNOWN_NOT_SUPPLIED" and not _blank(r.get("start_time_utc")):
            problems.append(f"START_TIME_INVENTED {k}")
        if not _blank(r.get("source_kind")) and r["source_kind"] not in SOURCE_KINDS:
            problems.append(f"SOURCE_KIND_VOCABULARY {k}: {r['source_kind']!r}")
        if not _blank(r.get("quote_freshness")) and r["quote_freshness"] not in QUOTE_FRESHNESS:
            problems.append(f"QUOTE_FRESHNESS_VOCABULARY {k}: {r['quote_freshness']!r}")
        cash = [x for x in ("cash_pnl", "cash_stake", "cash_n_bets") if not _blank(r.get(x))]
        if cash and _blank(r.get("cash_coverage")):
            problems.append(f"CASH_WITHOUT_COVERAGE {k}")
        if not _blank(r.get("cash_retro_pnl")) and not str(r.get("cash_retro_basis") or "").startswith("RETROSPECTIVE_CURRENT_AUTHORITY"):
            problems.append(f"RETRO_CASH_UNLABELLED {k}")
        if not _blank(r.get("open_exposure_count")) and r.get("open_exposure_status") != "COVERED":
            problems.append(f"EXPOSURE_WITHOUT_COVERAGE {k}")
        if not _blank(r.get("nfl_feature_cutoff")) and r["nfl_feature_cutoff"] not in NFL_FEATURE_CUTOFFS:
            problems.append(f"NFL_FEATURE_CUTOFF_VOCABULARY {k}: {r['nfl_feature_cutoff']!r}")
        if not _blank(r.get("nfl_baseline_p_win")) and r.get("nfl_baseline_authorization") != NFL_BASELINE_AUTHORIZATION:
            problems.append(f"BASELINE_AUTHORIZATION {k}: {r.get('nfl_baseline_authorization')!r}")
        if r.get("model_status") == "UNSCORED" and not all(_blank(r.get(x)) for x in ("p_win", "ev", "full_kelly")):
            problems.append(f"UNSCORED_PRICED {k}")
        if not _blank(r.get("nba_qualification")) and r["nba_qualification"] not in QUALIFICATIONS:
            problems.append(f"QUALIFICATION_VOCABULARY {k}: {r['nba_qualification']!r}")
        if not _blank(r.get("nba_signal_status")) and r["nba_signal_status"] not in SIGNAL_STATUSES:
            problems.append(f"SIGNAL_STATUS_VOCABULARY {k}: {r['nba_signal_status']!r}")
        for ext in ("nba_dunks_threes", "nba_espn_bpi", "nba_forecastcard"):
            if not _blank(r.get(f"{ext}_ev")) and _blank(r.get(f"{ext}_status")):
                problems.append(f"BASELINE_EV_WITHOUT_STATUS {k}: {ext}")
    return problems


# --- positive-EV view ------------------------------------------------------------------------------------------------
def positive_ev_view(rows: Iterable[Mapping]) -> list[dict]:
    """Filter over the same rows (never a separate computation). A row appears once: ORIGINAL_MODEL when the frozen
    scorer's EV is positive, else RESEARCH_BROAD_V3 when only the research EV is. Rows are copies; input is unchanged."""
    out = []
    for r in rows:
        ev, rev = _num(r.get("ev")), _num(r.get("research_ev"))
        basis = "ORIGINAL_MODEL" if ev is not None and ev > 0 else \
            "RESEARCH_BROAD_V3" if rev is not None and rev > 0 else None
        if basis:
            out.append({**r, "ev_signal_basis": basis})
    return out


# --- merge: daily sheet (core) + runtime workbook rows (research + NBA extension) ------------------------------
def _runtime_index(runtime_rows: Sequence[Mapping]) -> dict:
    by: dict[tuple, dict] = {}
    for r in runtime_rows:
        cls = r["Signal Class"]
        if cls not in (ORIGINAL, BROAD):
            raise ContractError(f"unknown runtime Signal Class {cls!r}")
        ident = (r["Game"], r["Market"], r["Side"], r["Release ID"], _num(r["Line"]), _num(r["American Odds"]))
        slot = by.setdefault(ident, {})
        if cls in slot:
            raise ContractError(f"duplicate runtime {cls} row for {ident}")
        slot[cls] = r
    return by


def merge_nba_runtime(daily_rows: Sequence[Mapping], runtime_rows: Sequence[Mapping]) -> list[dict]:
    """v1 rows: core from the daily sheet (unchanged), research + extension from the runtime rows.

    Raises ``ContractError`` if the runtime's original-tier row disagrees with the daily sheet, if the two paths
    disagree on whether the frozen rule evaluated a side, or if any runtime row has no daily counterpart.
    """
    index = _runtime_index(runtime_rows)
    used, out = set(), []
    for d in daily_rows:
        ident = (f"{d['away']} @ {d['home']}", d["market"], d["side"], d["model_release_id"], _num(d["line"]),
                 _num(d["american_odds"]))
        slot = index.get(ident)
        row = dict.fromkeys(V1_COLUMNS)
        row.update({k: d[k] for k in CORE_COLUMNS})
        for k in CORE_COLUMNS:
            if row[k] == "":
                row[k] = None
        row["start_time_status"] = "KNOWN" if not _blank(row["start_time_utc"]) else "UNKNOWN_NOT_SUPPLIED"
        if slot is None:
            row["research_authorization"] = None
            out.append(row)
            continue
        used.add(ident)
        if BROAD not in slot:
            raise ContractError(f"runtime has no broad-market row for {ident}")
        broad, original = slot[BROAD], slot.get(ORIGINAL)
        for r in (broad, original):   # a pasted board carries a synthetic MANUAL: event id, never a real one
            if r is not None and not str(r["Event ID"]).startswith("MANUAL:") and str(r["Event ID"]) != str(d["event_id"]):
                raise ContractError(f"event id disagrees for {ident}: {r['Event ID']!r} vs {d['event_id']!r}")
        _check_agreement(d, broad, original, ident)
        primary = original or broad
        for col, (kind, dest) in RUNTIME_COLUMN_MAP.items():
            if kind in ("core", "ext"):
                val = _clean(primary[col])
                if col in ("Adjusted Kelly Status",):
                    cert, exposure = parse_runtime_adjusted_kelly_status(primary[col])
                    if cert and not _blank(d["adjusted_kelly"]) and d["adjusted_kelly_certification"] != cert:
                        raise ContractError(f"Adjusted Kelly certification disagrees for {ident}")
                    row[dest] = exposure
                elif kind == "ext" and col.endswith("Status") and not _blank(primary[col]) \
                        and not str(primary[col]).startswith(_DEFAULT_BASELINE_STATUS):
                    row[dest] = primary[col]   # a specific D&T reason (locked, not pregame, no conversion) is kept
                else:
                    row[dest] = val
        for col, (_kind, dest) in OPTIONAL_RUNTIME_COLUMN_MAP.items():
            v = primary.get(col)
            row[dest] = v if col.endswith("Status") and not _blank(v) else _clean(v)
        for col, (orig_dest, broad_dest) in _SPLIT.items():
            if orig_dest and original is not None:
                row[orig_dest] = _clean(original[col])
            if broad_dest != "research_probability_source":
                row[broad_dest] = _clean(broad[col])
        row["research_probability_source"] = _research_source(broad["Probability Basis"])
        row["research_release_id"] = _release_id_from_framework(broad["Probability Framework"])
        row["research_authorization"] = RESEARCH_AUTHORIZATION
        row["nba_snapshot_label"] = primary["Snapshot"]
        row["snapshot_label"] = primary["Snapshot"]
        out.append(row)
    unmatched = [k for k in index if k not in used]
    if unmatched:
        raise ContractError(f"{len(unmatched)} runtime row group(s) have no daily-sheet counterpart, e.g. {unmatched[0]}")
    return out


def _research_source(basis: str) -> str:
    """Controlled source name for the runtime's broad-market probability basis (free text in the runtime)."""
    if (basis or "").startswith("BROAD_V3:"):
        return "BROAD_V3_CALIBRATED"
    raise ContractError(f"unrecognized research probability basis: {basis!r}")


def _release_id_from_framework(text: str) -> Optional[str]:
    m = re.search(r"\(([A-Z0-9_]+)\)\s*$", text or "")
    return m.group(1) if m else None


def _check_agreement(d: Mapping, broad: Mapping, original: Optional[Mapping], ident: tuple) -> None:
    """The two model computations must agree wherever they overlap (N1 proved they do on the golden board)."""
    not_eval_daily = d["model_status"] == "NOT_EVALUATED_BY_MODEL"
    not_eval_runtime = broad["Reason"] == RUNTIME_NOT_EVALUATED_REASON
    if not_eval_daily != not_eval_runtime:
        raise ContractError(f"daily and runtime disagree on whether the frozen rule evaluated {ident}")
    if not_eval_daily and original is not None:
        raise ContractError(f"runtime has an original-tier row for a side the daily sheet marks not evaluated: {ident}")
    if original is None:
        if not _blank(d["p_win"]) or not _blank(d["p_win_given_decisive"]):
            raise ContractError(f"daily sheet has a frozen probability but runtime has no original-tier row: {ident}")
        if not not_eval_daily and d["original_tier"] != broad["Original Tier"]:
            raise ContractError(f"tier disagrees for evaluated side {ident}: {d['original_tier']!r} vs "
                                f"{broad['Original Tier']!r}")
        return
    pw, pl = _num(original["P(Win)"]), _num(original["P(Loss)"])
    if pw is not None and pw + pl > 0 and not _same(original["P(Win|Decisive)"], pw / (pw + pl)):
        raise ContractError(f"P(Win|Decisive) is not P(Win)/(P(Win)+P(Loss)) for {ident}")
    for col, core in _ORIGINAL_CHECKS.items():
        if not _same(_clean(original[col]), d[core]):
            raise ContractError(f"{col} disagrees with daily {core} for {ident}: {original[col]!r} vs {d[core]!r}")
