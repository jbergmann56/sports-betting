"""Consume an explicitly requested, pinned research packet. No scoring or DB writes."""

import hashlib
import json
from contextlib import closing

from gambling.accounts.ncaabb_attribution import read, require_current

if __package__:
    from .retrospective import compare
else:
    from retrospective import compare

RELEASES = {
    "V4": "0f5f198fdc448755fd4dd0be48e32434097d14635aa9b868f093d1c402e4fd90",
    "V5": "59e68d1af7a74378dcda6a132ca7362d1119e6373a5352993ff1c01b2f16d7e2",
}


def validate_terms(ticket, source):
    market = ticket["market"]
    line = None if market == "Moneyline" else float(source["selection"].split()[-1])
    if (ticket["market"], ticket["side"], ticket["line"], ticket["odds"]) != (
        source["market"],
        source["direction"],
        line,
        source["price_american"],
    ):
        raise ValueError("Research ticket differs from the account terms")


def classify(t):
    evs = [t[m]["ev"] for m in ("V4", "V5")]
    if None in evs:
        if evs != [None, None]:
            raise ValueError("Partial comparison requires review")
        return "Unresolved"
    return ("Neither", "V5 only", "V4 only", "Both")[
        2 * int(evs[0] > 0) + int(evs[1] > 0)
    ]


def summarize(tickets, history):
    groups = {k: [] for k in ("V4 only", "V5 only", "Both", "Neither", "Unresolved")}
    account = {r["ref"]: r for r in history["rows"]}
    for t in tickets:
        groups[classify(t)].append(account[t["ref"]])
    out = []
    for k, group in groups.items():
        row = [k]
        for window in ("four", "year"):
            values = [r["net"] for r in group if r[window]]
            if window == "year" and not history["span"][4]:
                row.extend([None, None])
            else:
                row.extend([len(values), sum(values) / 100 if values else None])
        out.append(row)
    return out


def attach(payload, history, manifest, config):
    """Bind model comparison labels to this exact account revision and actual terms."""
    raw = manifest.read_bytes()
    meta = json.loads(raw)
    if meta["releases"] != RELEASES or meta["schema"] != "ncaabb-retro-v1":
        raise ValueError("Unexpected comparison release or format")
    for filename in ("packet.json", "decisions.json", "variants.csv", "retro.csv"):
        data = (manifest.parent / filename).read_bytes()
        if hashlib.sha256(data).hexdigest() != meta["sha256"][filename]:
            raise ValueError("Research input changed: " + filename)
        if filename == "packet.json":
            packet = json.loads(data)
    values = compare(payload["allContracts"], history, packet)
    selected = {t["ref"]: t for t in packet["tickets"]}
    expected = {
        r["ref"]
        for r in history["rows"]
        if r["state"] == "SETTLED"
        and not r["segment"]
        and r["decision"] != "Live ticket"
    }
    if selected.keys() != expected:
        raise ValueError("Incomplete research inventory")
    with closing(
        read(json.loads(config.read_text(encoding="utf-8-sig"))["accounts"])
    ) as db:
        if require_current(db) != history["dq"]:
            raise ValueError("Account revision changed")
        checked = set()
        for row in db.execute(
            """select bovada_reference,market,direction,selection,price_american from c_raw_tickets
           where sport='NCAABB' and ticket_status='SETTLED' and is_live=0 and legs=1 and run_id=?""",
            (history["dq"],),
        ):
            ref = row["bovada_reference"]
            if ref in selected:
                validate_terms(selected[ref], row)
                checked.add(ref)
        if checked != expected:
            raise ValueError("Missing account terms")
    payload["retroSummary"] = summarize(packet["tickets"], history)
    payload["comparisons"] = values
    payload["comparisonHeaders"] = [
        group + " " + field
        for group in ("Retro segment", "Similar")
        for field in payload["headers"][26:30]
    ]
    payload["provenance"].extend(
        [
            ["Comparison manifest SHA-256", hashlib.sha256(raw).hexdigest()],
            [
                "Retrospective comparison",
                "Unlinked settled singles only. Positive ticket-side EV under frozen V4 or V5. Overlap counted once within each model. No original authorization.",
            ],
            [
                "Coverage",
                "Includes comparisons using historical boards with unknown quote times. Unstable or unsupported classifications excluded.",
            ],
            [
                "Retro segment",
                "Same release, market, season stage and structural segment. Blank segments never match.",
            ],
            [
                "Similar",
                "Same model, market and side. Compare spread line sign or moneyline price sign across season stages. Never add rows or models.",
            ],
            [
                "Original columns",
                "4W and YTD columns before the comparisons retain verified original V4 history.",
            ],
        ]
    )
