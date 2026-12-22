"""Explain original December coverage from archived model inputs, without rescoring."""
from collections import Counter
from contextlib import closing
import json
from pathlib import Path
import sqlite3

from gambling.pipeline.run_archive import verify
from scripts.research.nfl_phase6 import ID, december_coverage, digest, load_csv, require

CORE = "997e8b0d704b099644b8b2367fc854eaca365558f7b6351604471825f5791e88"
LAST_RUN = "20261221T001606Z"
COEFFICIENTS = "326e78b15462bcd00c38182356a86eb659bea7a8a374510abe5e63a1675dc8bc"
SEGMENTS = "641829bcff9d707cfcaaa947df8d599a95b6ab3e5f47d39eb77b857bf32f05d8"


def reason(market, row):
    """Check the recorded side against the frozen W8 masks in sequence."""
    if market == "Total":
        return "no_selected_rule"
    require(market in ("Moneyline", "Spread"), "unknown market")
    if market == "Moneyline" and float(row["odds"]) < 400:
        return "below_plus_400"
    if market == "Spread" and float(row["line"]) <= 0:
        return "not_underdog"
    slope = float(row["rel"])
    require(-float("inf") < slope < float("inf"), "missing slope")
    return "eligible" if slope > 0 else "nonpositive_slope"


def champion_gate(market, row):
    """Signed gap is from the side's own perspective in the archived model inputs."""
    if market == "Moneyline":
        return 250 <= float(row["odds"]) < 400 and float(row["gap"]) < -5
    if market == "Spread":
        return 5 <= float(row["gap"]) < 7
    require(market == "Total", "unknown market")
    return row["selection"] == "Under" and 4 <= float(row["gap"]) < 12


def rules(folder):
    model = folder / "work/slate_boundary/scoring/model"
    file = model / "results/primary2018__reconstructed__frozen_models.json"
    segments = model/"src/segments.py"
    require(digest(model/"src/core.py") == CORE, "champion code changed")
    require(digest(file) == COEFFICIENTS and digest(segments) == SEGMENTS, "rules changed")
    settings = json.loads(file.read_bytes())
    for market, context in (("Spread", "underdog"), ("Moneyline", "dog_large"), ("Total", None)):
        selected = settings[market]["selected_rules"]
        require(selected == (["relative_positive__"+context] if context else []), "selected rule")
        for key in selected:
            require(settings[market]["models"][key]["rule"] == dict(
                name=key, base="relative_positive", context=context, magnitude=0), "rule details")


def review(data):
    data = Path(data).resolve()
    boards, seen, sources = [], set(), {}
    causes, unique, active = Counter(), Counter(), Counter()
    with closing(sqlite3.connect((data/"gambling.sqlite").as_uri()+"?mode=ro", uri=True)) as db:
        db.execute("BEGIN")
        artifacts = set(db.execute("SELECT artifact_role,sha256 FROM model_release_artifacts WHERE release_id=?",
                                   (ID["CHALLENGER"],)))
        require({("CODE", SEGMENTS), ("COEFFICIENTS", COEFFICIENTS)} <= artifacts, "registry")
        require(db.execute("SELECT 1 FROM model_release_artifacts WHERE release_id=? AND artifact_role='CODE' AND sha256=?",
                           (ID["CHAMPION"], CORE)).fetchone(), "champion registry")
        for key, run, week, sheet, cap in db.execute(
                """SELECT run_key,run_id,slate_date,betsheet_sha256,capture_sha256 FROM pipeline_runs
                WHERE sport='NFL' AND slate_date IN ('2026-W14','2026-W15') AND run_id<=? ORDER BY run_id""",
                (LAST_RUN,)):
            folder = data/"daily/NFL"/week/run
            manifest = json.loads((folder/"manifest.json").read_bytes())
            if manifest["inputs"]["board"]["source_kind"] != "PUBLIC_FEED_CAPTURE":
                continue
            require(verify(folder)["status"] == "INTACT" and digest(folder/"betsheet.csv") == sheet
                    and digest(folder/"inputs/board_raw.csv") == cap, "archive")
            rules(folder)
            rows = load_csv(folder/"betsheet.csv")
            require(rows == [json.loads(j) for j, in db.execute(
                "SELECT row_json FROM pipeline_sheet_rows WHERE run_key=? ORDER BY row_no", (key,))], "ledger")
            boards.append(rows)
            inputs = folder/"model_inputs_slate_boundary.csv"
            sources[run] = dict(sheet=sheet, capture=cap, inputs=digest(inputs))
            observed = load_csv(inputs)
            index = {(q["away"], q["home"], q["market"], q["selection"]): q for q in observed}
            require(len(index) == len(observed), "duplicate model input")
            for r in rows:
                role = r["release_role"]
                if role not in ID or r["quote_status"] != "OFFERED_PREGAME":
                    continue
                require(r["model_release_id"] == ID[role], "wrong role")
                market = r["market"]
                q = index[r["away"], r["home"], market, r["selection"]]
                require(float(r["american_odds"]) == float(q["odds"]) and
                        float(r["line"] or 0) == float(q["line"] or 0), "side mismatch")
                gate = reason(market, q)
                scored = bool(r["p_win"] or r["p_win_given_decisive"])
                if role == "CHALLENGER":
                    require(scored == (gate == "eligible"), "W8 selection mismatch")
                else:
                    require(scored == champion_gate(market, q), "REV2 selection mismatch " + market)
                if scored:
                    active[role+"/"+market] += 1
                    if role == "CHAMPION":
                        causes[market+"/"+gate] += 1
                        if cap not in seen:
                            unique[market+"/"+gate] += 1
            seen.add(cap)
    require(LAST_RUN in sources and len(sources) == 27, "run inventory")
    return dict(through=LAST_RUN, sources=sources, coverage=december_coverage(boards),
                scored=dict(active), champion_sides=dict(causes), once_per_capture=dict(unique),
                prospective_admitted=0, authority_change=False)
