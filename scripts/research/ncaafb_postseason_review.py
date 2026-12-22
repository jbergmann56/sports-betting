"""Independently grade first appearances. No writes to the Phase 7 validation."""
from collections import Counter, defaultdict
from pathlib import Path
import json
import os
import sys

from .ncaafb_postseason import BOARD, LOCK, MODELS, VERSION, load, now, read, require, save, sha, stamp, summarize, write
from .ncaafb_p7_forward import FEED, final_state


def resolve(observations):
    if not observations:
        return "AWAITING_NEW_SNAPSHOT", None, None
    seen = sorted(observations, key=lambda o: o[0])
    finals = {score for _, state, score, _ in seen if state == "FINAL"}
    _, status, score, source = seen[-1]
    if len(finals) > 1 or (finals and status != "FINAL"):
        return "FINAL_CONFLICT", None, source
    if any(s == "IDENTITY_OR_START_CHANGED" for _, s, _, _ in seen):
        return "IDENTITY_OR_START_CHANGED", None, source
    return status, score if status == "FINAL" else None, source


def review(root, study, digest, out):
    receipt = load(study / "receipt.json", digest)
    require(receipt["version"] == VERSION and receipt["production"] == "NO" and
            receipt["source"] == BOARD and receipt["phase7_lock"] == LOCK, "Invalid study")
    for name, expected in receipt["files"].items():
        require(sha(study / name) == expected, "Study changed")
    rows = read(study / "forward.csv")
    sealed = receipt["sealed"]
    require(len(rows) == len({r["espn_id"] for r in rows}) == 31 and
            all(stamp(sealed) < stamp(r["start_utc"]) for r in rows), "Late or incomplete cohort")
    observations, sources = defaultdict(list), []
    for path in sorted(root.glob("????-??-??/2*/run_receipt.json")):
        rec = json.loads(path.read_bytes())
        if rec.get("mode") != "RESEARCH_REFRESH" or stamp(rec["score_utc"]) <= stamp(sealed):
            continue
        def evidence(name):
            return load(path.parent / name, rec["files"][name])
        src = evidence("sources.json")["espn_bowls.json"]
        observed = src["observed"]
        if stamp(observed) <= stamp(sealed):
            continue
        require(src["url"] == FEED and src["sha256"] == rec["files"]["espn_bowls.json"]
                and stamp(observed) <= stamp(rec["score_utc"]) <= stamp(now()), "Invalid ESPN evidence")
        games = evidence("espn_bowls.json")["events"]
        index = {e["id"]: e for e in games}
        require(len(games) == len(index), "Duplicate ESPN event")
        sources.append(dict(src, receipt=sha(path), run=path.parent.name))
        for r in rows:
            key = r["espn_id"]
            state, score = final_state(r, index.get(key), observed, sealed)
            observations[key].append((stamp(observed), state, score, path.parent.name))
    progress, grades = [], []
    for r in rows:
        status, score, source = resolve(observations[r["espn_id"]])
        progress.append(dict(espn_id=r["espn_id"], matchup=r["matchup"], state=status, source=source))
        if status == "FINAL":
            scores = {k: float(r[k]) for k in r if k.endswith(("_win", "_margin"))}
            grades.append(dict(espn_id=r["espn_id"], matchup=r["matchup"], margin=score[0], source=source, **scores))
    out.mkdir(exist_ok=False)
    write(out / "games.csv", progress)
    if grades:
        write(out / "grades.csv", grades)
    report = dict(version=VERSION, checked=now(), study=digest, production="NO", sources=sources,
                  states=dict(Counter(g["state"] for g in progress)), verified=len(grades),
                  metrics=summarize(grades, MODELS + ("book",)) if grades else None,
                  files={p.name: sha(p) for p in out.iterdir()})
    save(out / "review.json", report)
    return report


if __name__ == "__main__":
    data = Path(os.environ["NCAAFB_DATA"]).resolve()
    output = Path(sys.argv[3]).resolve()
    require(not output.is_relative_to(data) or output.parent == data / "daily/NCAAFB", "Use a separate output")
    print(review(data / "daily/NCAAFB", Path(sys.argv[1]), sys.argv[2], output))
