"""Convert explicitly crosswalked R13 rows without granting wagering authority.

Unmapped contracts remain in the original complete ledger. No IDs or times
are generated here. The caller is responsible for authenticating crosswalks.
"""
from gambling.core.quotes import QuoteSide
from gambling.models.base import (
    ScoreRow, SCORED, CONDITIONAL_SCORED, EVALUATED, UNSCORED,
    UNCONDITIONAL, CONDITIONAL_DECISIVE, PUSH_UNKNOWN, PUSH_MODEL,
    PUSH_ZERO_BY_LINE, PASS, LEAN, RESEARCH_POSITIVE_EV, AK_RELEASE_METHOD,
)
from .r13_contract_audit import audit, contract_key, number, aware, FULL_GAME
from datetime import datetime

CHAMPION_LABEL = "NCAAFB-W8PLUS-SPREAD-PARTIAL-POOLING-V2-20261028"

RELEASES = {
    "FROZEN-CONTINUOUS-v1-20261023": ("NCAAFB_SPREAD_CONTINUOUS_V1_20261023", "CHALLENGER", "Spread"),
    "EXISTING-W8PLUS-ML-UNCHANGED": ("NCAAFB_ML_W8PLUS_RULE", "SHARED_COMPONENT", "Moneyline"),
    "EXISTING-OU-RESEARCH-UNCHANGED": ("NCAAFB_OU_RESEARCH", "SHARED_COMPONENT", "Total"),
    "NCAAFB-KEYAWARE-COHERENT-SLOPE-MLE-SHADOW-v3-20261119": (
        "NCAAFB-KEYAWARE-COHERENT-SLOPE-MLE-SHADOW-v3-20261119", "SHADOW", "Spread"),
}

def convert(rows, identities, *, champion_label=CHAMPION_LABEL):
    """Return (quotes, scores, extensions, preflight). Champion label must be
    supplied from verified frozen authority, not inferred from a substring.
    Extensions are keyed by release and actual quote ID.
    """
    rows, identities = list(rows), list(identities)
    report = audit(rows, identities)
    if champion_label != CHAMPION_LABEL:
        raise ValueError("Champion label must match the frozen R13 authority")
    releases = dict(RELEASES)
    releases[champion_label] = ("NCAAFB_SPREAD_PP_V2_20261028", "CHAMPION", "Spread")
    index = {contract_key(i): i for i in identities}
    quotes, scores, extensions, shared_keys = {}, [], {}, {}
    for r in rows:
        key = contract_key(r)
        i = index.get(key)
        if not i or r["period"].strip().lower() not in FULL_GAME:
            continue
        if not all(aware(i.get(k)) for k in ("start_utc", "quote_as_of_utc")):
            continue
        parse = lambda v: datetime.fromisoformat(v.replace("Z", "+00:00"))
        if parse(i["quote_as_of_utc"]) >= parse(i["start_utc"]):
            continue
        if r["model_version"] not in releases:
            raise ValueError("Unknown frozen model label")
        rid, role, market = releases[r["model_version"]]
        if market != r["market"]:
            raise ValueError("Release market mismatch")
        away, home = r["matchup"].split(" @ ", 1)
        odds, line = number(r["odds"]), number(r["line"])
        if odds is not None and (abs(odds) < 100 or odds != int(odds)):
            raise ValueError("Invalid American odds")
        q = QuoteSide("NCAAFB", i["event_id"], i["start_utc"], away, home,
                      market, r["side"], r["selection"], line, odds, i["quote_id"],
                      i["quote_as_of_utc"], "OFFERED_PREGAME" if odds is not None
                      else "NOT_OFFERED", "Bovada", r.get("quote_source", ""))
        if q.key in shared_keys and shared_keys[q.key] != q.quote_id:
            raise ValueError("Multiple contracts collapse to shared quote key")
        shared_keys[q.key] = q.quote_id
        quotes[q.quote_id] = q
        w, push, cond = [number(r.get(k)) for k in ("p_win", "p_push", "conditional_probability")]
        tier = r.get("tier") or None
        reason = r.get("status") or "R13 research only"
        ev = number(r.get("ev"))
        ak = number(r.get("adjusted_kelly"))
        args = dict(recorded_role=role, original_tier=tier, reason=reason,
                    legacy_ev=ev if cond is None else number(r.get("conditional_ev")),
                    legacy_full_kelly=number(r.get("full_kelly")),
                    adjusted_kelly_null_reason="ORIGINAL_ALLOCATION_NOT_CERTIFIED")
        if ak is not None:
            if rid != "NCAAFB_OU_RESEARCH" or ak != 0:
                raise ValueError("Uncertified allocation")
            args.update(adjusted_kelly=ak, adjusted_kelly_method="ZERO_NORMAL_ALLOCATION",
                        adjusted_kelly_certification=AK_RELEASE_METHOD,
                        adjusted_kelly_null_reason=None)
        action = LEAN if tier == "Lean" else PASS if tier == "Pass" else (
            RESEARCH_POSITIVE_EV if ev is not None and ev > 0 else None)
        if cond is not None:
            if w is not None or push is not None:
                raise ValueError("Mixed probability basis")
            s = ScoreRow(rid, q.quote_id, CONDITIONAL_SCORED,
                         p_win_given_decisive=cond, probability_basis=CONDITIONAL_DECISIVE,
                         push_probability_status=PUSH_UNKNOWN, action_class=action, **args)
        elif w is not None:
            if push is None:
                raise ValueError("Missing push probability")
            s = ScoreRow(rid, q.quote_id, SCORED, w, 1-w-push, push,
                         probability_basis=UNCONDITIONAL,
                         push_probability_status=PUSH_MODEL if role == "SHADOW" else PUSH_ZERO_BY_LINE,
                         action_class=action, **args)
        else:
            if push is not None:
                raise ValueError("Partial probability")
            s = ScoreRow(rid, q.quote_id, EVALUATED if tier == "Pass" else UNSCORED,
                         action_class=PASS if tier == "Pass" else None, **args)
        scores.append(s)
        extensions[(rid, q.quote_id)] = {k: r.get(k) for k in (
            "segment", "baseline_ev", "cash_bets", "cash_pnl", "cash_pnl_per_bet",
            "cash_coverage", "cash_attribution_status", "baseline_id", "baseline_forecast_id",
            "baseline_probability", "baseline_point_edge", "baseline_status", "baseline_source_url",
            "baseline_observed_utc", "feature_source", "quote_source", "period")}
    return list(quotes.values()), scores, extensions, report
