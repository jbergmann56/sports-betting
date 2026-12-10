"""Original NCAAFB W8+ moneyline rule (release NCAAFB_ML_W8PLUS_RULE), scored from a
pasted board plus an explicit published-SRS receipt.

Separate release row beside R13; R13 itself is not modified and still withholds
moneyline probabilities. Authority: Oct 28 user-approved rule, reaffirmed by
Berg 2026-12-10 (docs/research/decisions/2026-12-10-ncaafb-ml-authority-and-workbook.md).
Regular-season FBS games only. Not a production wager authorization.

Rule (frozen arithmetic from legacy_models/ncaafb/score_both.py):
  eligible: underdog price +250..+400 and market total 45..55
  anchor  : no-vig implied probability of the underdog from the paired prices
  favorite published SRS < 10 -> p = expit(logit(anchor) + 0.10), tier "A existing"
  favorite published SRS >= 10 -> p = anchor, tier "B descriptive", Full Kelly 0
  favorite SRS not supplied   -> "Unscored: SRS gate" (no stale or inferred SRS)
Adjusted Kelly is unavailable (joint optimizer not recovered), never zero.
"""
import argparse, csv, hashlib, json, re
from datetime import datetime, timezone
from math import exp, isfinite
from pathlib import Path

RELEASE = "NCAAFB_ML_W8PLUS_RULE"
UPLIFT = 0.10
DOG_MIN, DOG_MAX, TOTAL_MIN, TOTAL_MAX, SRS_GATE = 250, 400, 45.0, 55.0, 10.0
RECEIPT_FIELDS = ["team", "srs", "source_url", "observed_utc", "as_of_description"]


def _norm(name):
    return re.sub(r"[^a-z0-9]", "", re.sub(r"\(#\d+\)", "", str(name)).lower())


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
    if not all(isfinite(v) for v in (a, h, t)) or max(a, h) < 100 or min(a, h) > -100:
        # a priced pair must be one underdog (>=+100) and one favorite (<=-100)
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


def score_board(board_csv, srs_receipt, internal_srs=None):
    """One output row per board game with a full-game price pair. Board = paste_board CSV.

    internal_srs (optional CSV): adds `internal_*` diagnostics and `gate_disagreement`;
    the published-SRS result stays the scored row."""
    receipt = load_srs_receipt(srs_receipt) if srs_receipt else {}
    internal = load_internal_srs(internal_srs) if internal_srs else {}
    rows = []
    with Path(board_csv).open(encoding="utf-8-sig", newline="") as f:
        for g in csv.DictReader(f):
            if g.get("period", "Full game") != "Full game":
                continue
            num = lambda k: float(g[k]) if g.get(k) not in (None, "") else None
            am, hm, tot = num("away_ml"), num("home_ml"), num("total")
            fav_team, srs_row = None, None
            if None not in (am, hm):
                fav_team = g["home"] if hm < am else g["away"]
                srs_row = receipt.get(_norm(fav_team))
            r = score_game(am, hm, tot, srs_row["srs"] if srs_row else None)
            if internal and fav_team is not None:
                iv = internal.get(_norm(fav_team))
                ir = score_game(am, hm, tot, iv)
                pub_tier, int_tier = r.get("tier"), ir.get("tier")
                r |= {"internal_favorite_srs": iv, "internal_tier": int_tier, "internal_p": ir["p"],
                      "internal_ev": ir["ev"],
                      "gate_disagreement": bool(r["status"] == "SCORED"
                                                and ir["status"] == "SCORED" and pub_tier != int_tier),
                      "published_srs_missing_internal_available": bool(
                          r["status"] == "UNSCORED_SRS_GATE" and ir["status"] == "SCORED")}
            r |= {"date": g["date"], "tip": g.get("tip", ""), "away": g["away"], "home": g["home"],
                  "market_total": tot, "favorite": fav_team,
                  "srs_source_url": srs_row["source_url"] if srs_row else None,
                  "srs_observed_utc": srs_row["observed_utc"] if srs_row else None}
            rows.append(r)
    return rows


def main(argv=None):
    ap = argparse.ArgumentParser(prog="python -m gambling ncaafb ml",
                                 description="Score the original NCAAFB ML rule from a board CSV + SRS receipt")
    ap.add_argument("--board", required=True)
    ap.add_argument("--srs-receipt", required=False, help="CSV: " + ",".join(RECEIPT_FIELDS))
    ap.add_argument("--internal-srs", help="optional diagnostic CSV: team,srs (engine point-in-time SRS)")
    ap.add_argument("--output", required=True, help="JSON path (must not exist)")
    a = ap.parse_args(argv)
    rows = score_board(a.board, a.srs_receipt, a.internal_srs)
    payload = {"release": RELEASE, "generated_utc": datetime.now(timezone.utc).isoformat(),
               "board_sha256": hashlib.sha256(Path(a.board).read_bytes()).hexdigest(),
               "srs_receipt_sha256": hashlib.sha256(Path(a.srs_receipt).read_bytes()).hexdigest()
               if a.srs_receipt else None, "production": "NO", "rows": rows}
    with Path(a.output).open("x", encoding="utf-8") as f:
        json.dump(payload, f, indent=2, allow_nan=False)
    scored = sum(r["status"] == "SCORED" for r in rows)
    gate = sum(r["status"] == "UNSCORED_SRS_GATE" for r in rows)
    print(json.dumps({"games": len(rows), "scored": scored, "srs_gate_unscored": gate, "output": a.output}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
