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


def check_delivery(folder):
    """Replay the saved display against the manifest. Never certify a live run."""
    from gambling.betsheets.nhl import delivery, display_delivery, master_sheet

    base = Path(folder).resolve()
    plan, receipt, _ = delivery.load_verified(base)
    source = plan["all_rows_path"]
    digest = plan["inputs"][source]
    native = master_sheet.read_rows(delivery.safe(base, source))
    if native != master_sheet.read_rows(delivery.safe(base, "betsheet_v1.csv")):
        raise ValueError("all-row export differs from verified source")
    expected = display_delivery.payload(native, slate_date=receipt["date"], source_path=source,
                                        source_sha256=digest, counts=plan["counts"])
    shown = json.loads(delivery.safe(base, display_delivery.FILENAME).read_bytes())
    if any(shown.get(k) != v for k, v in expected.items()):
        raise ValueError("saved display differs from verified source")
    notes = json.loads(delivery.safe(base, "master_betsheet_notes.json").read_bytes())
    short = master_sheet.read_rows(delivery.safe(base, "master_betsheet_pos_ev.csv"))
    active = [r for r in short if r["Signal Status"] != "REMOVED"]
    reference = master_sheet.build(native)
    fields = ("Contract ID", "Date", "Game Time CT", "Matchup", "Selection", "Market",
              "Model", "Segment/Tier", "EV", "External baseline EV (PuckCast)", "P(win)",
              "P(push)", "Full Kelly", "Adjusted Kelly", "Line", "American Odds")
    def projection(rows):
        return Counter(tuple(str(r[k]) for k in fields) for r in rows)
    if projection(reference) != projection(active):
        raise ValueError("master forecast differs from verified source")
    starts = {master_sheet.contract_id(r): datetime.fromisoformat(r["start_utc"].replace("Z", "+00:00"))
              for r in master_sheet.positive(native)}
    order = [starts[r["Contract ID"]] for r in active]
    gaps = identity_gaps(shown, notes, digest)
    return dict(rows=len(native), positive=len(active), chronological=order == sorted(order),
                identity_gaps=gaps, live_certified=False)


def identity_gaps(shown, notes, digest):
    """Check agreement of the two exports. Independent host verification is still required."""
    gaps = []
    for name in ("run_id", "source_sha256", "renderer_commit"):
        values = [obj.get(name) for obj in (shown, notes)]
        if name == "source_sha256" and any(v and v != digest for v in values):
            raise ValueError("ledger digest mismatch")
        if not all(isinstance(v, str) and v.strip() for v in values):
            gaps.append(name)
        elif values[0] != values[1]:
            raise ValueError("mixed delivery " + name)
    return gaps


def history_sensitivity(data, links):
    """Count affected model rows, holding historical attribution fixed. No verified cash claim."""
    from datetime import date, timedelta

    end = date.fromisoformat(data["all_rows"][0]["cash_cutoff"])
    if any(r["cash_cutoff"] != end.isoformat() for r in data["all_rows"]):
        raise ValueError("inconsistent cash cutoff")
    rolling = date.fromisoformat(data["info"].get("four_week_start", (end - timedelta(days=27)).isoformat()))
    if end - rolling != timedelta(days=27):
        raise ValueError("expected a rolling 28-day archive")
    sunday = end - timedelta(days=(end.weekday() + 1) % 7)
    monday = sunday - timedelta(days=27)
    if monday < date(2026, 9, 19):
        raise ValueError("outside tracked history")
    cohorts = {}
    for item in links:
        ident = (item["model"], item["tier"], item["market"])
        cohorts.setdefault(ident, []).append(item)

    def totals(group, lo, hi):
        tickets = {}
        for x in group:
            if lo <= date.fromisoformat(x["settled_ct"]) <= hi:
                cents = int(x["net_cents"])
                if not x["ticket"] or tickets.setdefault(x["ticket"], cents) != cents:
                    raise ValueError("ambiguous settlement")
        return len(tickets), sum(tickets.values()) if tickets else None

    all_rows, positive = Counter(), Counter()
    for r in data["all_rows"]:
        market = r["market"]
        broad = cohorts.get((r["source_model"], r["tier"], market), [])
        exact = [x for x in broad if
                 (market != "OU" or (x["selection"] == r["selection"] and number(x["line"]) == number(r["line"])))
                 and (not market.startswith("GS ") or x["selection"] == r["selection"])]
        original = totals(exact, rolling, end)
        if original != (r["four_week_bets"], None if r["four_week_cash"] is None
                        else round(100 * r["four_week_cash"])):
            raise ValueError("archive cash does not reproduce")
        for name, alt in (("completed_weeks", totals(exact, monday, sunday)),
                          ("pooled_sides_lines", totals(broad, rolling, end)),
                          ("dated_only", totals([x for x in exact if x["dated_only"] == "True"], rolling, end))):
            if alt != original:
                all_rows[name] += 1
                if (number(r["ev"]) or 0) > 0:
                    positive[name] += 1
    return dict(start=monday.isoformat(), end=sunday.isoformat(), affected=dict(all_rows),
                affected_positive=dict(positive), verified_cash=False)
