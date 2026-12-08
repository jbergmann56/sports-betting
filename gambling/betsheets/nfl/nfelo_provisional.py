"""Provisional nfelo comparison for manual odds, separate from canonical EV.
Caller-approved forecast hashes do not authenticate bookmaker receipts.
No model fitting, wager actions, or changes to the frozen scoring authority.
"""
from datetime import datetime
from decimal import Decimal
from zoneinfo import ZoneInfo
try:
    from .nfelo_guard import checked_csv, forecast_check, utc, number, quote_identity
except ImportError:
    from nfelo_guard import checked_csv, forecast_check, utc, number, quote_identity

def compare(quotes, forecast_path, *, forecast_sha256, approved_commit, cutoff, max_age_seconds):
    """Return one provisional record per supplied quote, without mutating inputs.
    The age threshold is an explicit caller policy, not a calibrated parameter.
    """
    t = utc(cutoff)
    if not isinstance(max_age_seconds, int) or isinstance(max_age_seconds, bool) or max_age_seconds <= 0:
        raise ValueError("Explicit positive forecast age limit required")
    forecasts = checked_csv(forecast_path, forecast_sha256)
    by_game = {f["game_key"]: f for f in forecasts}
    if len(by_game) != len(forecasts):
        raise ValueError("DUPLICATE_FORECAST_GAME")
    results = []
    for q in quotes:
        row = dict(q, nfelo_provisional_ev=None, nfelo_provisional_binary_ml_ev=None,
                   nfelo_provisional_status="NO_MATCHING_FORECAST",
                   nfelo_provisional_source_commit=None, nfelo_provisional_observed_utc=None)
        results.append(row)
        if q["market"] == "Total":
            row["nfelo_provisional_status"] = "UNSUPPORTED_TOTAL"
            continue
        f = by_game.get(q["game_key"])
        if f is None:
            continue
        try:
            forecast_check(f, approved_commit)
            # Validate selection and price using a local comparison context only.
            # Do not preserve or represent the cutoff as a quote receipt.
            quote_identity(dict(q, quote_observed_utc=cutoff))
            start = utc(f["start_utc"])
            tip = datetime.strptime(q["tip_ct"], "%Y-%m-%d %H:%M CT").replace(tzinfo=ZoneInfo("America/Chicago"))
            observed = utc(f["forecast_observed_utc"])
            if start != tip:
                raise ValueError("KICKOFF_MISMATCH")
            if not observed <= t < start:
                raise ValueError("INVALID_COMPARISON_CHRONOLOGY")
            if (t-observed).total_seconds() > max_age_seconds:
                raise ValueError("STALE_FORECAST")
            o = number(q["odds"])
            b = o/100 if o > 0 else -Decimal(100)/o
            side = q["side"].lower()
            if q["market"] == "Spread":
                home = number(f["home_line_close"])
                if number(q["line"]) != (home if side == "home" else -home):
                    raise ValueError("HANDICAP_MISMATCH")
                win = number(f["nfelo_"+side+"_cover_prob_close"])
                loss = number(f["nfelo_"+side+"_loss_prob_close"])
                row["nfelo_provisional_ev"] = float(win*b-loss)
            else:
                home = number(f["nfelo_home_probability_close"])
                win = home if side == "home" else 1-home
                row["nfelo_provisional_binary_ml_ev"] = float(win*b-(1-win))
            row.update(nfelo_provisional_status="PROVISIONAL_MANUAL_QUOTE_RECEIPT_UNVERIFIED",
                       nfelo_provisional_source_commit=approved_commit,
                       nfelo_provisional_observed_utc=f["forecast_observed_utc"])
        except (ValueError, KeyError, TypeError, ArithmeticError) as exc:
            row["nfelo_provisional_status"] = str(exc)
    return results
