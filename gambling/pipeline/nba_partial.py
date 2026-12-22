"""Paired pregame markets for frozen V3 research. Never create native decisions."""
import csv
from collections import Counter, defaultdict
from datetime import datetime
from .common import central_date


def paired(rows, slate, exclude=()):
    events = defaultdict(list)
    for q in rows:
        if q["sport"] == "NBA" and q["description"] not in exclude:
            events[q["event_id"]].append(q)
    for event in events.values():
        if len({(q["description"], q["start_utc"]) for q in event}) != 1:
            continue
        game, tip = event[0]["description"], event[0]["start_utc"]
        if not tip or central_date(tip) != slate:
            continue
        by = {(q["market"], q["side"]): q for q in event}
        if len(by) != len(event) or any(str(q.get("live")).lower() in ("1", "true")
                                        or str(q.get("physical_game")).lower() in ("0", "false") for q in event):
            continue
        cap = []
        away, home = game.split(" @ ")
        g = [slate, game, away, home] + [None] * 8
        for market, sides, offset in (("Spread", ("Away", "Home"), 5), ("Moneyline", ("Away", "Home"), 7),
                                      ("Total", ("Over", "Under"), 10)):
            a, b = (by.get((market, side)) for side in sides)
            if not all(q and q["quote_status"] == "OFFERED_PREGAME" and q.get("odds_american")
                       and q.get("snapshot_as_of_utc") for q in (a, b)):
                continue
            try:
                start = datetime.fromisoformat(tip)
                observed = [datetime.fromisoformat(q["snapshot_as_of_utc"]) for q in (a, b)]
                if not start.tzinfo or not observed[0].tzinfo or observed[0] != observed[1] or observed[0] >= start:
                    continue
                prices = [float(q["odds_american"]) for q in (a, b)]
                if not all(p.is_integer() and abs(p) >= 100 for p in prices):
                    continue
                if market != "Moneyline":
                    x, y = float(a["line"]), float(b["line"])
                    if not (2 * x).is_integer() or (x != -y if market == "Spread" else x != y or x <= 0):
                        continue
                    g[offset - 1] = x
            except (TypeError, ValueError):
                continue
            g[offset:offset + 2] = prices
            cap.extend(dict(q, quote_status="AVAILABLE_PARTIAL_RESEARCH") for q in (a, b))
        if 0 < len(cap) < 6:
            yield g, cap


def research(rows, slate, history, exclude, scored_utc, shas):
    from gambling.models.nba import fullmarket as fm
    from . import nba_fullmarket as fmp
    pairs = list(paired(rows, slate, exclude))
    if not pairs:
        return []
    # A disputed matchup must not suppress other games or join two event IDs.
    with history.open(newline="", encoding="utf-8") as f:
        known = {r[k] for r in csv.DictReader(f) for k in ("away", "home")}
    counts = Counter(g[1] for g, _ in pairs)
    pairs = [(g, cap) for g, cap in pairs if counts[g[1]] == 1 and g[2] != g[3] and set(g[2:4]) <= known]
    if not pairs:
        return []
    v3, cfg = fm.load_v3()
    games = [g for g, _ in pairs]
    fc = fm.structural_forecasts("R4", history, [(slate, g[2], g[3]) for g in games])
    snap = dict(shas=shas, games=games, forecasts={"R4": fc}, capture=[q for _, cap in pairs for q in cap])
    result, _ = fmp.build_rows(snap, "A", "PROVISIONAL", "Paired prices only; incomplete board",
                               v3, cfg, {}, None, None, scored_utc, partial=True)
    broad = [r for r in result if r["Signal Class"] == "Broad-market research"]
    for r in broad:
        r["Original Tier"] = None
        r["Reason"] = "PARTIAL_BOARD_RESEARCH_ONLY"
    return broad
