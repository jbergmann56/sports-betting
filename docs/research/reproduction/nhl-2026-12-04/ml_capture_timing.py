"""Timing of the locked Bovada home moneylines on matched NHL dates."""
from datetime import datetime, timezone
from statistics import mean, median

from edition_24h import PINS, editions, utc
from ml_start_groups import CONTRACTS, HERE, local, records, sample, schedule, table

PLAN = "50f5f14c359437db6a8035f816ac834fd75fac444a9a16d429ef080852216184"
MATCH = "4d1064475e05149e459c0336446a698c625cb20e0b6d0f03257fec30b2be5d83"
BOARD = "727bd8b32f8e38233c3afaae25e840be0a63bb94e1253436a30634e40a10b5a1"
FIELDS = ("spacing_s", "capture_delta_s", "lead_delta_s")
GROUPS = ("first", "later")


def clock(q, first):
    cap = utc(q["capture_utc"])
    start, cutoff = (datetime.fromisoformat(q[k]) for k in ("start_utc", "cutoff_utc"))
    book = datetime.fromtimestamp(int(q["book_start_ms"])/1000, timezone.utc)
    if start < first or cutoff not in (first, start) or cap >= min(cutoff, start, book):
        raise ValueError("Invalid deadline or capture")
    return dict(group="first" if first == start else "later", before_first=int(cap < first),
                start_lead_s=int((start-cap).total_seconds()), first_lead_s=int((first-cap).total_seconds()),
                cutoff_lead_s=int((cutoff-cap).total_seconds()), spacing_s=int((start-first).total_seconds()))


def daily(rows):
    groups = {k: [r for r in rows if r["group"] == k] for k in GROUPS}
    if not all(groups.values()) or sum(map(len, groups.values())) != len(rows):
        raise ValueError("Require both start groups")
    if len(rows) != len({r["game_id"] for r in rows}):
        raise ValueError("Duplicate game")
    out = {}
    for k in ("date", "season", "phase", "first_utc"):
        out[k], = {r[k] for r in rows}
    stamps = {r["capture_utc"] for r in rows}
    hashes = {r["response_sha256"] for r in rows}
    out.update(captures=len(stamps), responses=len(hashes), earliest=min(stamps), latest=max(stamps),
               common=int(len(stamps) == len(hashes) == 1),
               after_or_at_first=sum(1-r["before_first"] for r in rows))
    for label, group in groups.items():
        out[label+"_n"] = len(group)
        out[label+"_lead_s"] = mean(r["start_lead_s"] for r in group)
    out["spacing_s"] = mean(r["spacing_s"] for r in groups["later"])
    # Capture offsets are relative to the first scheduled start to avoid epoch rounding.
    out["capture_delta_s"] = (mean(r["first_lead_s"] for r in groups["first"]) -
                              mean(r["first_lead_s"] for r in groups["later"]))
    out["lead_delta_s"] = out["later_lead_s"]-out["first_lead_s"]
    assert abs(out["lead_delta_s"]-out["spacing_s"]+out["capture_delta_s"]) < 1e-9
    return out


def summary(days, games):
    dates = {d["date"] for d in days}
    assert len(dates) == len(days) and dates == {r["date"] for r in games}
    out = dict(dates=len(days), games=len(games), common=sum(d["common"] for d in days),
               responses=len({r["response_sha256"] for r in games}),
               before_first=sum(r["before_first"] for r in games))
    for k in FIELDS:
        out[k] = mean(d[k] for d in days)
    assert abs(out["lead_delta_s"]-out["spacing_s"]+out["capture_delta_s"]) < 1e-9
    for label in GROUPS:
        leads = [g["start_lead_s"] for g in games if g["group"] == label]
        out[label+"_n"] = len(leads)
        for stat in (min, median, max):
            out[label+"_"+stat.__name__+"_s"] = stat(leads)
    return out


def reports(root):
    if not __debug__:
        raise RuntimeError("Assertions required")
    local(HERE/"../../decisions/2027-01-01-nhl-ml-playoff-influence.md", PLAN)
    ledger = schedule(root, sample(root))
    assert table(ledger).encode() == local(HERE/"ml_start_groups_schedule.csv", BOARD)
    matched = {r["date"]: r for r in records(local(HERE/"ml_matched_starts_days.csv", MATCH))
               if r["model"] == "anchor" and r["status"] == "MATCHED"}
    editions.check_raw(root)
    boards = editions.build()
    assert table(boards).encode() == local(HERE/"edition_market_pairs.csv", PINS["edition_market_pairs"])
    selected = {r["game_id"]: r for r in boards if r["market"] == "ML" and r["edition"] == "selected"}
    quotes = {r["game_id"]: r for r in records(local(HERE/"anchor_market_pairs.csv", CONTRACTS))
              if r["market"] == "ML" and r["date"] in matched}
    fields = ("game_id", "date", "phase", "season", "role", "away", "home", "capture_utc", "start_utc",
              "cutoff_utc", "book_start_ms", "response_sha256", "event_id", "market_id", "outcome_id",
              "price_id", "other_outcome_id", "other_price_id")
    detail, days, rollup = [], [], []
    for day, ref in sorted(matched.items()):
        slate = [r for r in ledger if r["date"] == day]
        first = min(datetime.fromisoformat(r["start_utc"]) for r in slate)
        group = []
        for g in slate:
            if not g["verified"]:
                continue
            q = quotes.pop(g["game_id"])
            original = selected[q["game_id"]]
            for k in (*fields, "original_url", "replay_url", "request_utc", "retrieved_utc",
                      "american", "other_american", "side", "other"):
                if k == "phase":
                    assert q[k] == g[k] == ref[k]
                else:
                    assert q[k] == original[k]
            row = {k: q[k] for k in fields}
            row.update(first_utc=first.isoformat(), **clock(q, first))
            assert row["group"] == g["group"]
            group.append(row)
        detail.extend(group)
        d = daily(group)
        assert all(d[k+"_n"] == int(ref[k+"_n"]) for k in GROUPS)
        days.append(d)
    assert len(days) == 19 and len(detail) == 133 and not quotes
    for season in ("2023-24", "2024-25", "all"):
        for phase in ("R", "P", "all"):
            chosen = [d for d in days if season in ("all", d["season"]) and phase in ("all", d["phase"])]
            dates = {d["date"] for d in chosen}
            rollup.append(dict(season=season, phase=phase,
                               **summary(chosen, [r for r in detail if r["date"] in dates])))
    return {"ml_capture_timing": table(rollup), "ml_capture_timing_days": table(days),
            "ml_capture_timing_games": table(detail)}
