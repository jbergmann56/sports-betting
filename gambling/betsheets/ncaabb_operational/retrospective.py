"""Phase 3 retrospective V4/V5 cash comparisons for unattributed NCAABB tickets.

Research-only. Pure and read-only: never mutates inputs, never links tickets to
models and never touches verified original attribution. Every returned value is
reconstructed from validated account cash (``history['rows']``); the packet only
supplies retrospective model EV/segment labels from separate research code.
"""

import math
import re

MARKETS = {
    "Spread": ("Away", "Home"),
    "Moneyline": ("Away", "Home"),
    "Total": ("Over", "Under"),
}
MODELS = ("V4", "V5")
REGIMES = ("Early", "Established")
TICKET_KEYS = {"ref", "market", "side", "line", "odds", "regime", *MODELS}
# Decisions that are not unmatched single pregame model-market tickets.
EXCLUDED = {
    "Live ticket",
    "Multiple legs",
    "Outside scope",
    "Leg conflict",
    "No line",
    "Verified original",
    "Verified historical",
}


def _fail(message):
    raise ValueError("Retrospective packet rejected: " + message)


def _real(x):
    return isinstance(x, (int, float)) and not isinstance(x, bool) and math.isfinite(x)


def _sign(x):
    return (x > 0) - (x < 0)


def _bucket(market, line, odds):
    """Similar-ticket key beyond model/market/side: spread line sign, ML price sign."""
    value = line if market == "Spread" else odds if market == "Moneyline" else 0
    return _sign(value) if _real(value) else "missing"  # missing never matches a ticket


def _regime(segment):
    found = {r for r in REGIMES if re.search(r"\b" + r + r"\b", segment or "", re.I)}
    return found.pop() if len(found) == 1 else None


def _tickets(history, packet):
    if not isinstance(packet, dict) or set(packet) != {"fingerprint", "tickets"}:
        _fail("unknown packet shape")
    if (
        not history.get("fingerprint")
        or packet["fingerprint"] != history["fingerprint"]
    ):
        _fail("stale fingerprint")
    rows = {}
    for r in history["rows"]:
        if r["ref"] in rows:
            _fail("duplicate history ref")
        rows[r["ref"]] = r
    out, seen = [], set()
    for t in packet["tickets"]:
        if not isinstance(t, dict) or set(t) != TICKET_KEYS:
            _fail("unknown ticket fields")
        ref, market, side = t["ref"], t["market"], t["side"]
        if ref in seen:
            _fail("duplicate ref " + str(ref))
        seen.add(ref)
        r = rows.get(ref)
        if r is None:
            _fail("unknown ref " + str(ref))
        if r["segment"] or r["decision"] in EXCLUDED or r["state"] != "SETTLED":
            _fail(
                "ref is verified, live or not an unmatched settled pregame single "
                + ref
            )
        if (
            market not in MARKETS
            or side not in MARKETS[market]
            or t["regime"] not in REGIMES
        ):
            _fail("unknown market, side or regime " + ref)
        if r["market"] != market:
            _fail("conflicting market " + ref)
        if not _real(t["odds"]) or abs(t["odds"]) < 100:
            _fail("invalid odds " + ref)
        if (t["line"] is not None) if market == "Moneyline" else not _real(t["line"]):
            _fail("invalid line " + ref)
        if not isinstance(r["net"], int) or isinstance(r["net"], bool):
            _fail("net cents not integer " + ref)
        labels = {}
        for m in MODELS:
            v = t[m]
            if not isinstance(v, dict) or set(v) != {"ev", "segment"}:
                _fail("unknown model fields " + ref)
            if v["ev"] is not None and not _real(v["ev"]):
                _fail("invalid EV " + ref)
            if not isinstance(v["segment"], str):
                _fail("invalid segment " + ref)
            if (
                v["ev"] is not None and v["ev"] > 0
            ):  # only finite positive EV is supported
                labels[m] = v["segment"].strip()
        out.append(
            dict(
                labels=labels,
                market=market,
                side=side,
                regime=t["regime"],
                bucket=_bucket(market, t["line"], t["odds"]),
                net=r["net"],
                four=bool(r["four"]),
                year=r["year"],
            )
        )
    return out


def _cash(group, complete):
    def window(key):
        hits = [x["net"] for x in group if x[key]]
        return [len(hits), sum(hits) / 100] if hits else [None, None]

    year = window("year") if complete else [None, None]
    return window("four") + year


def compare(rows, history, packet, board_regime=None):
    """Return one 8-value list per ``allContracts`` row, in the same order.

    ``[exact 4W bets, exact 4W P&L $, exact YTD bets, exact YTD P&L $,
    similar 4W bets, similar 4W P&L $, similar YTD bets, similar YTD P&L $]``.
    Exact = same model, market, nonblank segment and board regime. Similar = same
    model, market, side and spread-line / moneyline-price sign (regime ignored).
    Unscored or blocked contracts and empty cohorts are ``None``, never zero.
    ``board_regime`` may be a string or a ``{game_id: regime}`` mapping; otherwise
    each game's regime is inferred from its V4 segments.
    """
    tickets = _tickets(history, packet)
    span = history.get("span")
    complete = bool(span[4]) if span else all(t["year"] is not None for t in tickets)
    inferred = {}
    for x in rows:
        if x[7] == "V4" and x[17]:
            inferred.setdefault(x[24], set()).add(_regime(x[17]))
    out = []
    for x in rows:
        market, side, line, odds, model, ev, status, seg, game = (
            x[2],
            x[3],
            x[5],
            x[6],
            x[7],
            x[11],
            x[15],
            x[17],
            x[24],
        )
        if not _real(ev) or str(status or "").upper().startswith(
            ("UNSCORED", "BLOCKED")
        ):
            out.append([None] * 8)
            continue
        regime = (
            board_regime.get(game) if isinstance(board_regime, dict) else board_regime
        )
        if regime is None:
            found = inferred.get(game, set())
            regime = next(iter(found)) if len(found) == 1 else None
        seg = (seg or "").strip()
        own = [t for t in tickets if model in t["labels"] and t["market"] == market]
        exact = [
            t
            for t in own
            if seg and regime and t["labels"][model] == seg and t["regime"] == regime
        ]
        key = _bucket(market, line, odds)
        similar = [t for t in own if t["side"] == side and t["bucket"] == key]
        out.append(_cash(exact, complete) + _cash(similar, complete))
    return out
