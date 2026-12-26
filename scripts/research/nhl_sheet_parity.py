"""Compare a saved Week 8+ NHL chat export to an app V11 replay on identical lines.

Read-only. Identity includes the original model key, never its display alias.
This checks forecast transport, not account linkage, live capture or authorization.
"""
from collections import Counter
import csv
from datetime import datetime
import json
import math
from pathlib import Path
from zoneinfo import ZoneInfo

from gambling.betsheets.nhl.run_paste import verify_scores

CT = ZoneInfo("America/Chicago")
NUMBERS = {"ev": "internal_ev", "p_win": "p_win", "p_push": "p_push",
           "full_kelly": "full_kelly_diagnostic", "adjusted_kelly": "adjusted_kelly",
           "puckcast_ev": "puckcast_ev"}
TEXT = {"source_tier": "tier", "source_role": "role", "release": "forecast_version",
        "scoring_status": "scoring_status", "quote_status": "quote_status"}


def number(v):
    if v in (None, ""):
        return None
    if isinstance(v, bool) or not math.isfinite(float(v)):
        raise ValueError("invalid numeric value")
    return float(v)


def key(row, chat):
    game = row["game"]
    if chat and game == "Grand Salami":
        game = "Away Goals @ Home Goals"
    return (game, row["market"], row["selection"], number(row["line"]),
            number(row["odds" if chat else "american_odds"]), row["source_model" if chat else "model"])


def indexed(rows, chat):
    result = {key(r, chat): r for r in rows}
    if not rows or len(result) != len(rows):
        raise ValueError("empty or duplicate contract/model key")
    return result


def compare(data, native):
    counts = verify_scores(data["board"], data.get("grand_salami"), native)
    app, chat = indexed(native, False), indexed(data["all_rows"], True)
    if app.keys() != chat.keys():
        raise ValueError("contract, quote or source model mismatch")
    positive = [r for r in data["all_rows"] if (number(r["ev"]) or 0) > 0]
    if positive != data["positive"]:
        raise ValueError("positive view differs from all rows")
    diff = Counter()
    maxima = dict.fromkeys(NUMBERS, 0.0)
    for ident, r in app.items():
        c = chat[ident]
        when = datetime.fromisoformat(r["start_utc"].replace("Z", "+00:00"))
        if when.tzinfo is None or when.astimezone(CT).date().isoformat() != data["info"]["date"]:
            raise ValueError("missing or wrong slate date")
        if c["date"] != data["info"]["date"] or c["time_ct"] != when.astimezone(CT).strftime("%I:%M %p").lstrip("0"):
            diff["start_ct"] += 1
        if c["production_authorized"] is not False or number(r["authorized_stake_usd"]) != 0:
            raise ValueError("unexpected authorization")
        for field, name in TEXT.items():
            if (c[field] or "") != r[name]:
                diff[field] += 1
        for field, name in NUMBERS.items():
            a, b = number(c[field]), number(r[name])
            if a is None or b is None:
                if a != b:
                    diff[field] += 1
                continue
            maxima[field] = max(maxima[field], abs(a - b))
            if abs(a - b) > 1e-12:
                diff[field] += 1
        if ((number(c["ev"]) or 0) > 0) != ((number(r["internal_ev"]) or 0) > 0):
            diff["positive"] += 1
        gs = r["market"].startswith("GS ")
        role = "Research" if gs else "Champion" if r["model"] == "Week 8 Structural" else "Challenger"
        if c["role"] != role:
            diff["week8_display_role"] += 1
    return dict(counts, status="DIFFERENT" if diff else "SCORES_MATCH",
                numeric_rows=sum(number(r["internal_ev"]) is not None for r in native),
                distinct_positive=len({key(r, True)[:-1] for r in positive}),
                differences=dict(diff), max_absolute_differences=maxima)


def audit(chat_json, ledger_csv):
    data = json.loads(Path(chat_json).read_bytes())
    with Path(ledger_csv).open(encoding="utf-8-sig", newline="") as fh:
        return compare(data, list(csv.DictReader(fh, strict=True)))


def check_views(chat_json, scored_dir):
    """Check the saved active short sheet and the app's in-chat projection.

    Compare active rows by native contract ID. REMOVED rows are history.
    Report cash and display capabilities separately from forecast parity.
    """
    from gambling.betsheets.nhl import display_adapter, master_sheet

    base = Path(scored_dir)
    data = json.loads(Path(chat_json).read_bytes())
    native = master_sheet.read_rows(base / "betsheet_v1.csv")
    result = compare(data, native)
    chat = indexed(data["all_rows"], True)
    shown = display_adapter.native_display(native, slate_date=data["info"]["date"])
    wants = {key(r, True) for r in data["positive"]}
    if {key(r, False) for r in shown["rows"]} != wants or shown["total_signals"] != len(wants):
        raise ValueError("app display selection mismatch")
    ids = {master_sheet.contract_id(r): key(r, False) for r in native}
    short = master_sheet.read_rows(base / "master_betsheet_pos_ev.csv")
    active = [r for r in short if r["Signal Status"] != "REMOVED"]
    if len(ids) != len(native) or len(active) != len(wants) or {ids[r["Contract ID"]] for r in active} != wants:
        raise ValueError("master selection mismatch")
    roles = 0
    for r in active:
        ident = ids[r["Contract ID"]]
        other = chat[ident]
        if (r["Matchup"], r["Market"], r["Selection"], number(None if r["Line"] == "—" else r["Line"]),
                number(r["American Odds"]), r["Model"]) != (
                ident[0], master_sheet.MARKETS.get(ident[1], ident[1]), *ident[2:]):
            raise ValueError("master quote mismatch")
        if r["Model Role"] != other["source_role"] or r["Segment/Tier"] != (other["source_tier"] or "—"):
            raise ValueError("master source role or tier mismatch")
        roles += (r["Model Role"].lower() != other["role"].lower())
        for column, name in (("EV", "ev"), ("Full Kelly", "full_kelly"), ("Adjusted Kelly", "adjusted_kelly"),
                             ("External baseline EV (PuckCast)", "puckcast_ev"), ("P(win)", "p_win"),
                             ("P(push)", "p_push")):
            a = number(None if r[column] == "—" else r[column])
            b = number(other[name])
            if a != b and (a is None or b is None or abs(a - b) > 1e-12):
                raise ValueError("master value mismatch in " + column)
    return dict(result, master_active=len(active), display_signals=shown["total_signals"],
                differing_role_labels=roles, cash_parity="NOT_TESTED", deployment="NOT_TESTED")
