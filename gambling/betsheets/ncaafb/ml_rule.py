"""Original NCAAFB W8+ moneyline rule (release NCAAFB_ML_W8PLUS_RULE) with the internal-SRS gate.

Separate row beside R13; R13 itself is not modified and still withholds moneyline
probabilities. Authority: Oct 28 user-approved rule (reaffirmed 2026-12-10, D1). Gate change
approved by Berg 2026-12-22: the favorite's SRS is the engine's own point-in-time rating
(`internal_srs.py`), not a published value. The 10-point cutoff is unchanged and has NOT been
recalibrated on the internal scale (16 of 17 archived rows kept their tier under both).
Regular-season-calibrated rule applied to postseason games: research only, never a production
wager authorization.

Rule (arithmetic from legacy_models/ncaafb/score_both.py):
  eligible: underdog price +250..+400 and market total 45..55
  anchor  : no-vig implied probability of the underdog from the paired prices
  favorite SRS < 10  -> p = expit(logit(anchor) + 0.10), tier "A existing"
  favorite SRS >= 10 -> p = anchor, tier "B descriptive", Full Kelly 0
  favorite not in the engine (e.g. FCS) -> "Unscored: SRS gate" (nothing substituted)
Adjusted Kelly is unavailable (joint optimizer not recovered), never zero.
"""
import argparse, csv, hashlib, json, re
from datetime import datetime, timezone
from math import exp, isfinite
from pathlib import Path

RELEASE = "NCAAFB_ML_W8PLUS_RULE"
GATE_VERSION = "INTERNAL_SRS_GATE_20261222"
UPLIFT = 0.10
DOG_MIN, DOG_MAX, TOTAL_MIN, TOTAL_MAX, SRS_GATE = 250, 400, 45.0, 55.0, 10.0
RECEIPT_FIELDS = ["team", "srs", "source_url", "observed_utc", "as_of_description"]
ALIASES = {"miamiflorida": "miamifl", "miamioh": "miamiohio", "ullafayette": "louisiana",
           "ulmonroe": "louisianamonroe", "sandiegostate": "sandiegostate"}


def _norm(name):
    k = re.sub(r"[^a-z0-9]", "", re.sub(r"\(#\d+\)", "", str(name)).lower())
    return ALIASES.get(k, k)


def load_srs_receipt(path):
    """team -> dict. Every row needs a source URL and a timezone-aware observation time."""
    out = {}
    with Path(path).open(encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        if reader.fieldnames is None or not set(RECEIPT_FIELDS) <= set(reader.fieldnames):
            raise ValueError("SRS receipt needs columns: " + ",".join(RECEIPT_FIELDS))
        for r in reader:
            key = _norm(r["team"])
            if key in out:
                raise ValueError("Duplicate SRS receipt team: " + r["team"])
            srs = float(r["srs"])
            if not isfinite(srs):
                raise ValueError("Invalid SRS for " + r["team"])
            if not r["source_url"].strip():
                raise ValueError("SRS receipt row lacks source_url: " + r["team"])
            ts = datetime.fromisoformat(r["observed_utc"].replace("Z", "+00:00"))
            if ts.tzinfo is None:
                raise ValueError("SRS observed_utc must be timezone-aware: " + r["team"])
            out[key] = {"srs": srs, "source_url": r["source_url"], "observed_utc": r["observed_utc"]}
    return out


def _unscored(status, **extra):
    return {"release": RELEASE, "status": status, "tier": None, "p": None, "ev": None,
            "full_kelly": None, "adjusted_kelly": None, "adjusted_kelly_status": "UNAVAILABLE",
            "production": "NO"} | extra


def score_game(away_ml, home_ml, total, favorite_srs):
    """Pure arithmetic. favorite_srs None => SRS gate unscored. Prices are American ints/floats."""
    if None in (away_ml, home_ml, total):
        return _unscored("UNSCORED_MISSING_PRICE")
    a, h, t = float(away_ml), float(home_ml), float(total)
    if not all(isfinite(v) for v in (a, h, t)) or min(abs(a), abs(h)) < 100 or (a > 0 and h > 0):
        # American prices have |price| >= 100; two plus prices cannot be a market pair
        # (two minus prices, e.g. -117/-103, are a legitimate near pick'em and are never eligible)
        raise ValueError("Invalid paired American moneylines")
    dog_is_away = a > h
    dog, fav = max(a, h), min(a, h)
    if not (DOG_MIN <= dog <= DOG_MAX and TOTAL_MIN <= t <= TOTAL_MAX):
        return _unscored("NOT_MODEL_SELECTED", underdog_side="away" if dog_is_away else "home")
    side = "away" if dog_is_away else "home"
    ip_dog, ip_fav = 100 / (100 + dog), -fav / (100 - fav)
    anchor = ip_dog / (ip_dog + ip_fav)
    if favorite_srs is None:
        hyp = anchor / (anchor + (1 - anchor) * exp(-UPLIFT))
        return _unscored("UNSCORED_SRS_GATE", tier="Unscored: SRS gate", underdog_side=side,
                         underdog_odds=dog, anchor=anchor,
                         conditional_if_srs_below_10_p=hyp,
                         conditional_if_srs_below_10_ev=hyp * (1 + dog / 100) - 1)
    srs = float(favorite_srs)
    if not isfinite(srs):
        raise ValueError("Invalid SRS")
    below = srs < SRS_GATE
    p = anchor / (anchor + (1 - anchor) * exp(-UPLIFT)) if below else anchor
    b = dog / 100
    ev = p * (1 + b) - 1
    return {"release": RELEASE, "status": "SCORED", "tier": "A existing" if below else "B descriptive",
            "underdog_side": side, "underdog_odds": dog, "anchor": anchor, "p": p, "ev": ev,
            "full_kelly": max(0.0, ev / b) if below else 0.0,
            "adjusted_kelly": None, "adjusted_kelly_status": "UNAVAILABLE",
            "favorite_srs": srs, "production": "NO"}


def load_internal_srs(path):
    """Engine (point-in-time) SRS: columns team,srs[,week]. Diagnostic only; never the default gate."""
    out = {}
    with Path(path).open(encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            key = _norm(r["team"])
            if key in out:
                raise ValueError("Duplicate internal SRS team: " + r["team"])
            v = float(r["srs"])
            if not isfinite(v):
                raise ValueError("Invalid internal SRS for " + r["team"])
            out[key] = v
    return out


def load_board(path):
    """Bovada board as a list of dicts: paste_board CSV or a run's board_input.json."""
    path = Path(path)
    if path.suffix.lower() == ".json":
        rows = json.loads(path.read_text(encoding="utf-8"))
        return [{"date": str(r["tip"])[:10], "tip": r["tip"], "period": r.get("period", "Full game"),
                 "away": r["away"], "home": r["home"], "away_ml": r.get("away_ml"),
                 "home_ml": r.get("home_ml"), "total": r.get("total"),
                 "reference_id": r.get("reference_id")} for r in rows]
    with path.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def score_board(board, internal_ratings, published=None):
    """One row per full-game price pair. internal_ratings: {engine team key: SRS}.
    published (optional receipt dict) is a diagnostic only and never fills a missing rating."""
    ratings = {_norm(k): v for k, v in internal_ratings.items()}
    published = {_norm(k): v for k, v in (published or {}).items()}
    num = lambda v: float(v) if v not in (None, "") else None
    rows = []
    for g in load_board(board) if not isinstance(board, list) else board:
        if str(g.get("period", "Full game")).lower() != "full game":
            continue
        am, hm, tot = num(g.get("away_ml")), num(g.get("home_ml")), num(g.get("total"))
        fav, srs = None, None
        if None not in (am, hm):
            fav = g["home"] if hm < am else g["away"]
            srs = ratings.get(_norm(fav))
        r = score_game(am, hm, tot, srs)
        pub = published.get(_norm(fav)) if fav else None
        r |= {"date": g.get("date"), "tip": g.get("tip", ""), "away": g["away"], "home": g["home"],
              "reference_id": g.get("reference_id"), "market_total": tot, "favorite": fav,
              "gate_version": GATE_VERSION, "srs_source": "INTERNAL_ENGINE_SRS",
              "favorite_srs_published_diagnostic": pub["srs"] if pub else None}
        if srs is None and r["status"] == "UNSCORED_SRS_GATE":
            r["reason"] = "Favorite has no engine rating (not an FBS team in the schedule); nothing substituted"
        rows.append(r)
    return rows


def main(argv=None):
    ap = argparse.ArgumentParser(prog="python -m gambling.betsheets.ncaafb.ml_rule",
                                 description="Original NCAAFB ML rule with the internal-SRS gate")
    ap.add_argument("--board", required=True, help="board_input.json or paste_board CSV")
    ap.add_argument("--schedule", required=True, help="R13-schema schedule CSV (completed games only are used)")
    ap.add_argument("--published-srs", help="optional diagnostic receipt CSV: " + ",".join(RECEIPT_FIELDS))
    ap.add_argument("--output", required=True, help="JSON path (must not exist)")
    a = ap.parse_args(argv)
    from .internal_srs import latest_ratings
    ratings, week, games = latest_ratings(a.schedule)
    pub = load_srs_receipt(a.published_srs) if a.published_srs else None
    rows = score_board(a.board, ratings, pub)
    sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
    payload = {"release": RELEASE, "gate_version": GATE_VERSION, "production": "NO",
               "generated_utc": datetime.now(timezone.utc).isoformat(),
               "board_sha256": sha(a.board), "schedule_sha256": sha(a.schedule),
               "rating_through_week": week, "completed_games_used": games,
               "published_receipt_sha256": sha(a.published_srs) if a.published_srs else None, "rows": rows}
    with Path(a.output).open("x", encoding="utf-8") as f:
        json.dump(payload, f, indent=2, allow_nan=False)
    print(json.dumps({"games": len(rows), "scored": sum(r["status"] == "SCORED" for r in rows),
                      "srs_gate_unscored": sum(r["status"] == "UNSCORED_SRS_GATE" for r in rows),
                      "rating_through_week": week, "output": a.output}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
