"""NBA migration N7: dual run of ``daily NBA`` against ChatGPT's own recorded NBA runs (V4.14 live platform).

For one ChatGPT run folder (``QUOTES.csv`` = the exact Bovada board it scored, with event/outcome ids and receipt
time; ``HISTORY_ASOF.csv`` = the history it used; ``PREDICTIONS.csv`` = every row it produced):

1. the board is converted to the capture layout (no price, line or time is changed);
2. ``daily NBA`` scores it twice: with ChatGPT's own history (isolates the scoring code) and with this repo's
   history (frozen base + recorded ESPN finals; tests the operational chronology);
3. every ChatGPT prediction is matched to one v1 row by (model, market, side, line, price) and basis
   (``Original tier`` -> frozen-scorer columns; ``Broad`` -> ``research_*``), and P(win/push/loss), EV, Full Kelly
   and tier are compared.

Nothing is changed in either system; the report lists every difference.
"""
from __future__ import annotations

import argparse
import csv
import json
import tempfile
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional

TOL = 1e-9
HIST_COLS = ["game_key", "date", "season", "away", "home", "away_score", "home_score", "source", "original_game_id",
             "holdout_flag", "market_model_eligible"]
SIDE = {"away": "Away", "home": "Home", "over": "Over", "under": "Under"}
MODEL_RELEASE = {"R4 champion": "NBA_R4_V27_20261030", "R3 challenger": "NBA_R3_20261029"}


def _read(p: Path) -> list[dict]:
    with open(p, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def convert_quotes(src: Path, dest: Path) -> str:
    """ChatGPT QUOTES.csv -> capture quotes.csv; returns the slate date."""
    from gambling.pipeline.nba_board import CAPTURE_FIELDS
    rows, dates = [], set()
    for q in _read(src):
        side = SIDE[q["side"]]
        sel = (q["away"] if side == "Away" else q["home"]) if q["market"] != "Total" else side
        o = float(q["odds"])
        rows.append({**dict.fromkeys(CAPTURE_FIELDS, ""), "sport": "NBA", "event_id": q["event_id"],
                     "description": f"{q['away']} @ {q['home']}", "start_utc": q["start_utc"], "live": "0",
                     "physical_game": "1", "market": q["market"], "side": side, "selection": sel,
                     "line": "" if q["line"] in ("", None) else f"{float(q['line']):.1f}", "odds_american": f"{o:g}",
                     "odds_decimal": f"{1 + (o / 100 if o > 0 else 100 / -o):.6f}", "quote_status": "OFFERED_PREGAME",
                     "market_id": q["market_id"], "outcome_id": q["outcome_id"], "price_id": q["outcome_id"],
                     "snapshot_as_of_utc": q["quote_received_utc"], "source_attempt_id": "CHATGPT_V414",
                     "source_variant": f"chatgpt_v414_receipt_{q['receipt_sha256'][:12]}"})
        dates.add(q["date"])
    if len(dates) != 1:
        raise ValueError(f"board spans {sorted(dates)}")
    with open(dest, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=CAPTURE_FIELDS, lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    return dates.pop()


def convert_history(src: Path, dest: Path) -> None:
    with open(dest, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=HIST_COLS, lineterminator="\n", extrasaction="ignore")
        w.writeheader()
        for r in _read(src):
            w.writerow({**dict.fromkeys(HIST_COLS, ""), **{k: r[k] for k in HIST_COLS if k in r}})


def _f(v) -> Optional[float]:
    return None if v in (None, "", "None") else float(v)


def compare(predictions: list[dict], v1: list[dict]) -> dict:
    index = {}
    for r in v1:
        key = (r["away"], r["home"], r["model_release_id"], r["market"], r["side"], _f(r["line"]), _f(r["american_odds"]))
        if key in index:
            raise ValueError(f"duplicate v1 row for {key}")
        index[key] = r
    out, unmatched = [], []
    for p in predictions:
        side = SIDE[p["side"]]
        line = _f(p["line"])
        k = (p["away"], p["home"], MODEL_RELEASE[p["model"]], p["market"], side, line, _f(p["odds"]))
        r = index.get(k)
        if r is None:
            unmatched.append(k)
            continue
        orig = p["basis"] == "Original tier"
        pre = "" if orig else "research_"
        ours = dict(p_win=_f(r[pre + "p_win"]), p_push=_f(r[pre + "p_push"]), p_loss=_f(r[pre + "p_loss"]),
                    ev=_f(r[pre + "ev"]), full_kelly=_f(r[pre + "full_kelly"]),
                    tier=r["original_tier"] if orig else r["research_tier"])
        theirs = dict(p_win=_f(p["p_win"]), p_push=_f(p["p_push"]), p_loss=_f(p["p_loss"]), ev=_f(p["ev"]),
                      full_kelly=_f(p["full_kelly"]), tier=p["tier"])
        diffs = {}
        for f in ("p_win", "p_push", "p_loss", "ev", "full_kelly"):
            a, b = ours[f], theirs[f]
            if (a is None) != (b is None) or (a is not None and abs(a - b) > TOL):
                diffs[f] = (b, a)
        if ours["tier"] != theirs["tier"]:
            diffs["tier"] = (theirs["tier"], ours["tier"])
        out.append(dict(model=p["model"], basis=p["basis"], game=f"{p['away']} @ {p['home']}", market=p["market"],
                        side=side, line=line, odds=_f(p["odds"]), chatgpt_tier=theirs["tier"], app_tier=ours["tier"],
                        chatgpt_ev=theirs["ev"], app_ev=ours["ev"], chatgpt_full_kelly=theirs["full_kelly"],
                        app_full_kelly=ours["full_kelly"],
                        max_abs_diff=max((abs((x or 0) - (y or 0)) for f, (x, y) in diffs.items() if f != "tier"),
                                         default=0.0),
                        verdict="MATCH" if not diffs else "DIFF: " + ", ".join(sorted(diffs))))
    pos_c = {(o["model"], o["basis"], o["game"], o["market"], o["side"]) for o in out if (o["chatgpt_ev"] or 0) > 0}
    pos_a = {(o["model"], o["basis"], o["game"], o["market"], o["side"]) for o in out if (o["app_ev"] or 0) > 0}
    return dict(rows=out, unmatched=unmatched, n=len(out), matches=sum(o["verdict"] == "MATCH" for o in out),
                max_abs_diff=max((o["max_abs_diff"] for o in out), default=0.0),
                tier_differences=sum("tier" in o["verdict"] for o in out),
                positive_ev_chatgpt=len(pos_c), positive_ev_app=len(pos_a),
                positive_ev_only_chatgpt=sorted(pos_c - pos_a), positive_ev_only_app=sorted(pos_a - pos_c))


def dual_run(run_folder: Path, out: Path, scoring_db: Optional[Path], authority=None,
             variants=("same_history", "repo_history")) -> dict:
    from gambling.pipeline.nba import run_nba_daily
    run_folder, out = Path(run_folder), Path(out)
    out.mkdir(parents=True, exist_ok=False)
    man = json.loads((run_folder / "RUN_MANIFEST.json").read_text(encoding="utf-8"))
    quotes = out / "quotes.csv"
    slate = convert_quotes(run_folder / "QUOTES.csv", quotes)
    preds = _read(run_folder / "PREDICTIONS.csv")
    hist = out / "chatgpt_history.csv"
    convert_history(run_folder / "HISTORY_ASOF.csv", hist)
    now = datetime.now(timezone.utc)
    report = dict(chatgpt_batch=man["batch_id"], receipt_sha256=man["source_receipt"]["sha256"],
                  received_utc=man["source_receipt"]["received_utc"], slate=slate, predictions=len(preds))
    for label, kwargs in (("same_history", dict(base_history=hist, scoring_db=None)),
                          ("repo_history", dict(scoring_db=scoring_db))):
        if label not in variants:
            continue
        m = run_nba_daily(slate, quotes, out / label, kwargs.pop("scoring_db"), authority=authority, now=now,
                          compare_previous=False, **kwargs)
        v1 = _read(Path(m["run_dir"]) / "betsheet_v1.csv")
        cmp = compare(preds, v1)
        with open(out / f"comparison_{label}.csv", "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=list(cmp["rows"][0]), lineterminator="\n")
            w.writeheader()
            w.writerows(cmp["rows"])
        report[label] = {k: v for k, v in cmp.items() if k != "rows"} | dict(
            run_dir=m["run_dir"], history=m["inputs"]["history"])
    (out / "dual_run_report.json").write_text(json.dumps(report, indent=2, default=str), encoding="utf-8")
    return report


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("run_folder", nargs="+")
    ap.add_argument("--out", required=True)
    ap.add_argument("--scoring-db")
    a = ap.parse_args(argv)
    for rf in a.run_folder:
        rep = dual_run(Path(rf), Path(a.out) / Path(rf).name, Path(a.scoring_db) if a.scoring_db else None)
        print(json.dumps({k: rep[k] for k in ("chatgpt_batch", "slate", "predictions")}
                         | {k: {x: rep[k][x] for x in ("n", "matches", "max_abs_diff", "tier_differences",
                                                          "positive_ev_chatgpt", "positive_ev_app", "unmatched")}
                            for k in ("same_history", "repo_history")}, default=str))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
