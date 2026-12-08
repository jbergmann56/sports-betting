"""Read-only normalization of native V11 CSV records for shared display."""
from datetime import date
from gambling.betsheets.display import display_view, number


def normalize(rows, *, slate_date):
    day = date.fromisoformat(slate_date).isoformat()
    result = []
    for native in rows:
        r = dict(native)
        market = r["market"]
        game = r["game"]
        model = r["model"]
        version = r.get("forecast_version")
        status = r.get("scoring_status") or ""
        ev = number(r.get("internal_ev"))
        blocked = status.startswith(("BLOCKED", "UNSCORED"))
        if blocked and ev is not None:
            raise ValueError("Blocked native row has EV")
        # Native labels are not asserted to be registry IDs.
        release = model + (" / " + version if version else "")
        r.update(sport="NHL", event_id=f"NHL:{day}:{game}",
                 side=r["selection"], start_time_utc=r.get("start_utc"),
                 start_time_ct=r.get("tip_ct"), model_release_id=release,
                 model_status="SCORED" if ev is not None else "BLOCKED" if blocked else "UNSCORED",
                 release_role=r.get("role"), original_tier=r.get("tier"),
                 ev=ev, baseline_ev=number(r.get("puckcast_ev")),
                 baseline_name="PuckCast", momentum_comparison_ev=number(r.get("momentum_ev")),
                 full_kelly=number(r.get("full_kelly_diagnostic")),
                 adjusted_kelly=number(r.get("adjusted_kelly")),
                 actual_segment_pnl=number(r.get("actual_pnl_usd")),
                 actual_segment_pnl_per_bet=number(r.get("actual_pnl_per_bet")),
                 paper_segment_pnl_units=number(r.get("paper_pnl_units")),
                 confirmed_new=False, change_status="UNVERIFIED CHANGE",
                 evidence_status="PROVISIONAL")
        result.append(r)
    return result


def native_display(rows, *, slate_date, **options):
    return display_view(normalize(rows, slate_date=slate_date), **options)
