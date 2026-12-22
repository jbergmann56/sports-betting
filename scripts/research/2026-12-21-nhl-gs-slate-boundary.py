"""P2 retrospective schedule linkage and synthetic sensitivity, no entry point.

Pass original bytes by key from SOURCES and the unchanged #94 research validator
as gate. The synthetic comparisons measure membership and cutoff only.
"""
import csv
import hashlib
import io
import json
from copy import deepcopy
from datetime import datetime
from itertools import combinations
from zoneinfo import ZoneInfo

HEADS = {
    "80": "1ffee99ea41be6f223fbd86646c5934fc4232cc3",
    "94": "e92c252156ac6f1ad700a0e6769a6176e31ff35f",
    "99": "2e4eb6309e3e46e4b15250faefe0e5741acbaa5a"
}
SOURCES = {
    "sched": {
        "pr": 80,
        "path": "docs/research/reproduction/nhl-2026-12-04/dec21_native_totals_schedule.csv",
        "sha256": "7e1ecff2f75fa9bf352850d1911ad80cc9d8c7e348b8f50b4c027a53a27e380e"
    },
    "native": {
        "pr": 80,
        "path": "docs/research/results/2026-12-21-nhl-native-first-pairs.json",
        "sha256": "111b1042cb74951109b93f6b0607e4971dd5e28f230804c64cf48616b25b7733"
    },
    "st0": {
        "pr": 80,
        "path": "docs/research/decisions/2026-12-21-nhl-wsh-tor-start.md",
        "sha256": "cba9f4c88a23a4d205a43404ccb22210c703fe0794fce1dcc00c9eda833efbcf"
    },
    "st1": {
        "pr": 80,
        "path": "docs/research/decisions/2026-12-22-nhl-eastern-starts.md",
        "sha256": "38f14027b14e490c6c64e93985e2b2ddd2efa14f98d917164081f10c989aa883"
    },
    "st2": {
        "pr": 80,
        "path": "docs/research/decisions/2026-12-22-nhl-utah-vancouver-start.md",
        "sha256": "1229c117d3c77738d5f2440cd6a9c0c4f46fbdf01668c0b8dae464533e2f5e9d"
    },
    "new80": {
        "pr": 80,
        "path": "docs/research/decisions/2026-12-22-nhl-vegas-start-stl-final.md",
        "sha256": "c8632e550153d102b776ded0737017b3dc4bd512ada7d3c37c3d26f653023a07"
    },
    "slate": {
        "pr": 94,
        "path": "docs/research/results/2026-12-21-nhl-gs-slate-audit.json",
        "sha256": "f6c78ea85d44ad2623bbea1cba78e75b3a4d9b8a8abe17fb023a9c5c964c7021"
    },
    "prot": {
        "pr": 94,
        "path": "docs/research/plans/2026-12-04-nhl-grand-salami-paired-cohort.md",
        "sha256": "9ec24c219d985c06536f4f8924664b4c9e3d43abc064efd576745274bf729812"
    },
    "val": {
        "pr": 94,
        "path": "scripts/research/nhl_gs_protocol_manifest_gate_20261221.py",
        "sha256": "d618ba3c5ccdb271f5c86af219e453a9d98a3b14918488bfeab0675d84955f30"
    },
    "delta": {
        "pr": 94,
        "path": "docs/research/results/2026-12-21-nhl-gs-night-delta.json",
        "sha256": "b0c9ed10067b296e0c4ffd6e3219cd1aebba34b21923338bee064e779fafbde6"
    },
    "handoff": {
        "pr": 99,
        "path": "docs/research/decisions/2026-12-21-nhl-plan-a-consolidated.md",
        "sha256": "8312bd6dafa43bcba6a0e1d5d354b14f0f23ad52f3ee5c45afcdfd238b9f0450"
    }
}

# UTC start minutes transcribed from the four pinned research notes.
STARTS = {
    "2026020585": ("st0", "2026-12-21T19:08Z"),
    "2026020586": ("st1", "2026-12-22T00:09Z"),
    "2026020587": ("st1", "2026-12-22T00:08Z"),
    "2026020588": ("st2", "2026-12-22T02:12Z"),
    "2026020589": ("new80", "2026-12-22T03:08Z"),
}


def analyze(raw, gate):
    for key, meta in SOURCES.items():
        if hashlib.sha256(raw[key]).hexdigest() != meta["sha256"]:
            raise ValueError("source mismatch " + key)
    slate, ledger = (json.loads(raw[k]) for k in ("slate", "native"))
    schedule = list(csv.DictReader(io.StringIO(raw["sched"].decode())))
    ids = tuple(g["game_id"] for g in schedule)
    if len(ids) != 5 or set(ids) != set(STARTS) or sorted(ids) != sorted(slate["ids"]):
        raise ValueError("membership mismatch")
    if not (ledger["schedule_sha256"] == slate["schedule_sha256"] == SOURCES["sched"]["sha256"]
            and ledger["source"] == slate["constituents"]
            and ledger["duplicate_individual_snapshot"] == slate["source"]):
        raise ValueError("snapshot mismatch")
    times = {}
    lag_minutes = {}
    parse = datetime.fromisoformat
    for g in schedule:
        game = g["game_id"]
        times[game] = parse(g["scheduled_start_utc"])
        if times[game].astimezone(ZoneInfo("America/Chicago")).date().isoformat() != "2026-12-21":
            raise ValueError("wrong slate date")
        key, start = STARTS[game]
        note = raw[key].decode()
        if "GS" + game[-6:] + ".HTM" not in note or start[11:16] not in note:
            raise ValueError("check transcription " + game)
        lag_minutes[game] = (parse(start) - times[game]).total_seconds() / 60
    keys = set()
    for r in ledger["rows"]:
        if r["market"] != "OU":
            continue
        identity = (r["id"], r["market"], r["line"], r["release"], ledger["source"]["sha256"])
        if identity in keys or parse(r["scheduled_utc"]) != times[r["id"]]:
            raise ValueError("duplicate or timing mismatch")
        keys.add(identity)
    if len(keys) != 15 or {x[0] for x in keys} != set(ids):
        raise ValueError("unexpected cross-reference coverage")
    first = min(times.values())
    leads = {k: (first - parse(slate[k]["timestamp"])).total_seconds()
             for k in ("source", "constituents")}

    # Hold all synthetic fields fixed except membership declarations and first start.
    def probe(group, claimed, stamp):
        m = gate.baseline_manifest()
        m["official_games"] = [{"game_id": i} for i in claimed]
        m["captured_game_ids"] = list(group)
        m["first_puck_utc"] = min(times[i] for i in claimed).isoformat()
        m["feature_cutoff_utc"] = "2026-12-21T16:00:00Z"
        m["direct_gs"]["capture_utc"] = stamp
        template = m["constituents"][0]
        m["constituents"] = [dict(deepcopy(template), game_id=i, capture_utc=stamp)
                             for i in group]
        return gate.validate_manifest(m)

    early = "2026-12-21T18:59:00Z"
    late = "2026-12-21T19:01:00Z"
    matrix = []
    for size in range(1, len(ids) + 1):
        groups = list(combinations(ids, size))
        matrix.append({
            "members": size, "cases": len(groups),
            "internal_pass_before": sum(probe(g, g, early)["eligible"] for g in groups),
            "schedule_pass_before": sum(probe(g, ids, early)["eligible"] for g in groups),
            "internal_pass_after": sum(probe(g, g, late)["eligible"] for g in groups),
            "schedule_pass_after": sum(probe(g, ids, late)["eligible"] for g in groups),
        })
    return {
        "task": "nhl-gs|2026-12-21|pr94|a1-a2", "slot": "2026-12-21T23:00:00-06:00",
        "heads": HEADS, "sources": SOURCES, "starts_utc_to_minute": STARTS,
        "start_minus_schedule_minutes": lag_minutes, "scheduled_cutoff_exclusive": first.isoformat(),
        "storage_lead_seconds": leads, "constituent_identity_keys": len(keys),
        "feature_history_through": slate["feature_history_through"],
        "original_quote_times": slate["original_quote_times"], "unverified": slate["unverified"],
        "primary_dates_added": 0, "outcomes_scored": 0,
        "synthetic_only": {"before_utc": early, "after_utc": late, "paired_subsets": matrix},
        "decision": "Require external schedule equality and earliest scheduled cutoff. Preserve Dec 21 exclusion."
    }
