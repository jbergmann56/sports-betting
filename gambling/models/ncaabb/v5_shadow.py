"""V5 shadow output mapping; never authorizes wagering or supplies a V4 push proxy."""
from datetime import datetime
from math import isfinite
from gambling.models.base import (ScoreRow, BLOCKED, UNSCORED, LEAN, PASS,
    binary_probability_row, push_possible)

RELEASE = "NCAABB_V5_PROSPECTIVE_SHADOW"

def timestamp(value):
    try:
        t = datetime.fromisoformat(str(value).replace("Z", "+00:00"))
        return t if t.utcoffset() is not None else None
    except (TypeError, ValueError):
        return None

def number(value):
    try:
        x = float(value)
        return x if isfinite(x) else None
    except (TypeError, ValueError):
        return None

def american_odds(value):
    """Valid American odds (finite, |odds| >= 100) or None."""
    x = number(value)
    return x if x is not None and abs(x) >= 100 else None

def market_line(value):
    """A spread/total line on a whole or half point, or None."""
    x = number(value)
    return x if x is not None and abs(x * 2 - round(x * 2)) < 1e-9 else None

def unique(rows, fields):
    result = {}
    for r in rows:
        key = tuple(r[f] for f in fields)
        if key in result:
            raise ValueError(f"Duplicate V5 record: {key}")
        result[key] = r
    return result

def adapt(predictions, opportunities, quotes, event_to_game, snapshot_id):
    """Map one explicit capture cohort. event_to_game maps Bovada IDs to scorer IDs.
    Predictions and opportunities must come from the same trusted frozen scorer run.
    """
    pred = unique(predictions, ("snapshot_id", "game_id", "market"))
    opp = unique(opportunities, ("snapshot_id", "game_id", "market", "side"))
    if any(k[0] != snapshot_id for k in (*pred, *opp)):
        raise ValueError("Mixed V5 snapshots")
    if len(set(event_to_game.values())) != len(event_to_game):
        raise ValueError("Ambiguous event mapping")
    out = []
    seen = set()
    for q in quotes:
        if q.sport != "NCAABB":
            continue
        if q.quote_id in seen:
            raise ValueError("Duplicate quote ID")
        seen.add(q.quote_id)
        def missing(status, reason):
            return ScoreRow(RELEASE, q.quote_id, status, reason=reason, recorded_role="SHADOW")
        if not q.offered:
            out.append(missing(BLOCKED, "QUOTE_NOT_OFFERED_PREGAME"))
            continue
        key = (snapshot_id, event_to_game.get(q.event_id), q.market)
        p, o = pred.get(key), opp.get((*key, q.side))
        if p is None or o is None:
            out.append(missing(UNSCORED, "V5_MATCHED_OUTPUT_MISSING"))
            continue
        quote, start, cutoff = map(timestamp, (q.quote_as_of_utc, q.start_utc, p.get("data_cutoff_timestamp_utc")))
        if (None in (quote, start, cutoff) or quote >= start or cutoff > quote
                or timestamp(p.get("quote_timestamp_utc")) != quote
                or timestamp(p.get("start_time_utc")) != start):
            out.append(missing(BLOCKED, "V5_POINT_IN_TIME_PROVENANCE_UNVERIFIED"))
            continue
        # scored by the frozen run after its data cutoff and the quote, before tip
        scored = timestamp(p.get("scored_timestamp_utc"))
        if scored is None or scored < cutoff or scored < quote or scored >= start:
            out.append(missing(BLOCKED, "V5_SCORING_TIMESTAMP_INVALID"))
            continue
        price = american_odds(o.get("offered_odds"))
        if price is None or american_odds(q.american_odds) is None:
            out.append(missing(BLOCKED, "V5_INVALID_AMERICAN_ODDS"))
            continue
        if q.market == "Moneyline":
            line = None
        else:
            line = market_line(p.get("market_line"))
            if line is None or market_line(q.line) is None:
                out.append(missing(BLOCKED, "V5_SPREAD_OR_TOTAL_LINE_MISSING"))
                continue
            if q.market == "Spread" and q.side == "Home":
                line = -line
        if price != q.american_odds or line != q.line:
            out.append(missing(BLOCKED, "V5_QUOTE_LINE_OR_PRICE_MISMATCH"))
            continue
        prob = number(o.get("shadow_p"))
        if prob is None or not 0 <= prob <= 1:
            out.append(missing(UNSCORED, "V5_PROBABILITY_UNAVAILABLE"))
            continue
        tier = o.get("shadow_research_tier")
        if tier not in ("Lean", "Pass"):
            raise ValueError(f"Unknown V5 original tier: {tier}")
        out.append(binary_probability_row(release_id=RELEASE, quote_id=q.quote_id,
            p_win=prob, push_possible=push_possible(q.market, q.line),
            recorded_role="SHADOW", original_tier=tier, action_class=LEAN if tier=="Lean" else PASS,
            model_action="SHADOW_ONLY", legacy_ev=number(o.get("shadow_ev")),
            legacy_full_kelly=number(o.get("shadow_full_kelly")),
            adjusted_kelly_null_reason="V5 joint portfolio Kelly unavailable",
            score_as_of_utc=scored.isoformat(),
            diagnostics={"snapshot_id":snapshot_id,"matched_side_segment_ids":o.get("matched_side_segment_ids"),
                         "data_cutoff_timestamp_utc":p.get("data_cutoff_timestamp_utc")}))
    return out
