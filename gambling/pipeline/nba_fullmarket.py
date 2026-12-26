"""NBA full-market betsheet: R4 champion + R3 challenger, original-tier and V3 broad bases, Excel output.

Input: one or more NBA daily run folders written by ``python -m gambling daily NBA`` (each holds the
capture-derived scorer quotes, the history file, the R4 forecasts and, when R3 verified, ``forecasts_r3.csv``).
The daily pipeline itself calls ``build_rows`` for its ``fullmarket.csv``, so both paths share the frozen
artifacts, the launcher (``fullmarket.run_frozen``), the pricing convention and the release identities.
For every run this module

1. re-runs the frozen R4 scorer and checks it reproduces the run's forecasts (decisions exact, numbers 1e-9);
2. takes the run's R3 forecasts (hash checked against the run manifest), or, for runs without them, runs the
   pinned R3 release on the SAME quotes and history;
3. applies the frozen V3 full-market layer to each model's structural forecast, giving for all six sides a
   broad P(win/push/loss) and, where the frozen V27 rule qualifies, the original-tier probability;
4. writes one workbook (Betsheet, All Scored, Current Lines, P&L Summary, Status, Line Changes).

EV convention: ``EV (per 1u risked)`` is unconditional and push-aware (``b*P(win) - P(loss)``); the
conditional-on-decisive EV and the frozen scorer's own EV are kept beside it. Production status comes from
the release registry at quote time (``--scoring-db``); without it no row can be production.

Evidence columns are kept separate: frozen V27 historical hypothetical units; prospective paper units from
a native prediction ledger re-settled against ESPN finals; actual dollars only from the accounts database
and only for exact pre-bet production-qualified matches. Missing values carry an explicit status.
Nothing is written to gambling.sqlite and nothing is promoted.

Usage::

    python -m gambling.pipeline.nba_fullmarket --run <run_dir>[=VERIFIED|PROVISIONAL[:note]] ... --out <dir>
        [--ledger NBA_LIVE_LEDGER.sqlite] [--scoring-db data/gambling.sqlite] [--accounts-db data/accounts/accounts.sqlite]
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
import sqlite3
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional
from zoneinfo import ZoneInfo

from gambling.models.nba import fullmarket as fm
from gambling.scoring.pricing import net_multiple

CENTRAL = ZoneInfo("America/Chicago")
PIPELINE_ID = "gambling.pipeline.nba_fullmarket/2"
DUNKS_STATUS = ("UNAVAILABLE: no contemporaneous Dunks & Threes forecast captured (authenticated integration "
                "not built; margin/total projections are not probabilities)")
HOOPS_STATUS = "UNAVAILABLE: no contemporaneous documented Hoops probabilities supplied"
# Berg's decision (2026-12-25): Forecast Card is the live pregame external baseline; D&T stays wired for
# postgame/retrospective analysis only (docs/reconciliation/2026-12-04-outside-forecast-source-audit.md).
FORECASTCARD_STATUS = ("UNAVAILABLE: no contemporaneous Forecast Card capture for this run (public "
                       "theforecastcard.com page; no page saved or fetched for this run)")
BPI_STATUS = "UNAVAILABLE: no ESPN BPI capture taken before this run"   # nba_espn_bpi.NOT_CAPTURED
# Written only by runs that look for an ESPN BPI capture (the scheduled runs); the archived golden runs keep ORDER.
OPTIONAL = ["ESPN BPI EV", "ESPN BPI Status"]
SEG_OF = {("Spread", "B"): "Spread B", ("Total", "B"): "Total Under B", ("Moneyline", "B+"): "Moneyline B+",
          ("Moneyline", "Lean"): "Moneyline Lean"}


def apply_baseline_probabilities(rows, records, baseline):
    """Compare exact selection/line probabilities captured no later than the quote.

    Caller supplies documented baseline-derived probabilities, not raw score projections.
    No calibration or source authentication is implied by this import.
    """
    if baseline not in ("Dunks & Threes", "Hoops"):
        raise ValueError("Unsupported baseline")
    def timestamp(value):
        t = datetime.fromisoformat(str(value).replace("Z", "+00:00"))
        if t.tzinfo is None:
            raise ValueError(f"{baseline} timestamps require an explicit timezone")
        return t.astimezone(timezone.utc)

    def key(event, market, side, line):
        return (str(event), market, side, None if line in (None, "") else float(line))

    index = defaultdict(dict)
    for rec in records:
        k = key(rec["event_id"], rec["market"], rec["side"], rec.get("line"))
        captured = timestamp(rec["captured_utc"])
        tip = timestamp(rec["tip_utc"])
        if captured >= tip:
            raise ValueError(f"{baseline} probability captured at or after tip")
        if not str(rec.get("source_ref") or "").strip() or not str(rec.get("probability_method") or "").strip():
            raise ValueError(f"{baseline} source reference and probability method required")
        pw, pp, pl = (float(rec[f]) for f in ("p_win", "p_push", "p_loss"))
        if not all(math.isfinite(p) and 0 <= p <= 1 for p in (pw, pp, pl)) or not math.isclose(pw+pp+pl, 1, abs_tol=1e-9, rel_tol=0):
            raise ValueError(f"Invalid {baseline} outcome probabilities")
        if (k[1] == "Moneyline" or (k[3] is not None and k[3] % 1 == 0.5)) and pp != 0:
            raise ValueError("Push probability must be zero for decisive contracts")
        value = (tip, pw, pp, pl, str(rec["source_ref"]), str(rec["probability_method"]))
        if captured in index[k] and index[k][captured] != value:
            raise ValueError(f"Conflicting {baseline} probability records")
        index[k][captured] = value

    matched = 0
    for row in rows:
        k = key(row["Event ID"], row["Market"], row["Side"], row["Line"])
        quote = timestamp(row["Quote As-Of UTC"])
        candidates = [(t, v) for t, v in index.get(k, {}).items() if t <= quote < v[0]]
        if not candidates:
            continue
        t, (_, pw, pp, pl, source, method) = max(candidates, key=lambda pair: pair[0])
        odds = float(row["American Odds"])
        if not math.isfinite(odds) or abs(odds) < 100:
            raise ValueError("Invalid quoted American odds")
        row[f"{baseline} EV"] = net_multiple(odds)*pw-pl
        row[f"{baseline} Status"] = f"SUPPLIED_UNCERTIFIED: {source}; {method}; captured {t.isoformat()}"
        matched += 1
    return matched


def apply_dunks_probabilities(rows, records):
    return apply_baseline_probabilities(rows, records, "Dunks & Threes")


def apply_hoops_probabilities(rows, records):
    return apply_baseline_probabilities(rows, records, "Hoops")


def _sha(p: Path) -> str:
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


_net = net_multiple  # one pricing convention with gambling.scoring.pricing


def _f(v) -> Optional[float]:
    if v in (None, "", "nan", "NaN", "None"):
        return None
    x = float(v)
    return None if math.isnan(x) else x


# ----------------------------------------------------------------- evidence: prospective and actual
def ledger_paper(ledger: Path, scoring_db: Path) -> tuple[dict, list[dict]]:
    """Re-settle a native NBA prediction ledger against ESPN finals; paper units per (model, basis, segment).

    Repeated quote observations of one contract count once (first observation by ledger order).
    """
    c = sqlite3.connect(f"file:{ledger}?mode=ro", uri=True)
    preds = [json.loads(p) for (p,) in c.execute("select payload from entries where kind='prediction' order by seq")]
    their = {json.loads(p)["prediction_id"]: json.loads(p)["result"]
             for (p,) in c.execute("select payload from entries where kind='settlement'")}
    g = sqlite3.connect(f"file:{scoring_db}?mode=ro", uri=True)
    fin = {}
    norm = lambda t: t.replace("LA Clippers", "Los Angeles Clippers")  # noqa: E731
    for d, a, h, sa, sh in g.execute("select game_date,away_team,home_team,away_score,home_score "
                                     "from official_game_results where sport='NBA'"):
        fin[(d, norm(a), norm(h))] = (int(sa), int(sh))
    seen, detail, agg = set(), [], defaultdict(lambda: dict(n=0, wins=0, pushes=0, units=0.0, pending=0))
    for p in preds:
        model = "R4" if p["model"].startswith("R4") else "R3"
        basis = "ORIGINAL_TIER" if p["basis"] == "Original tier" else "BROAD_V3"
        key = (model, basis, p["game_key"], p["market"], p["side"])
        if key in seen:
            continue
        seen.add(key)
        if basis == "ORIGINAL_TIER":
            seg = SEG_OF.get((p["market"], p["tier"]), f"{p['market']} {p['tier']}")
        else:
            if not (p["ev"] is not None and p["ev"] > 0):
                continue
            seg = f"Broad V3 {p['market']} (positive EV)"
        f = fin.get((p["date"], norm(p["away"]), norm(p["home"])))
        a = agg[(model, basis, seg)]
        if f is None:
            a["pending"] += 1
            res = None
        else:
            sa, sh = f
            if p["market"] == "Moneyline":
                res = "WIN" if (sh > sa) == (p["side"] == "home") else "LOSS"
            else:
                x = ((sh - sa if p["side"] == "home" else sa - sh) + float(p["line"])) if p["market"] == "Spread" \
                    else (sa + sh - float(p["line"])) * (1 if p["side"] == "over" else -1)
                res = "WIN" if x > 0 else "PUSH" if x == 0 else "LOSS"
            u = _net(float(p["odds"])) if res == "WIN" else 0.0 if res == "PUSH" else -1.0
            a["n"] += 1; a["wins"] += res == "WIN"; a["pushes"] += res == "PUSH"; a["units"] += u  # noqa: E702
        detail.append(dict(model=model, basis=basis, segment=seg, date=p["date"], game_key=p["game_key"],
                           market=p["market"], side=p["side"], line=p.get("line"), odds=p["odds"], ev=p["ev"],
                           espn_result=res, ledger_result=their.get(p["prediction_id"]),
                           agrees=(res == their[p["prediction_id"]]) if res and p["prediction_id"] in their else None))
    return dict(agg), detail


def actual_attributable(accounts_db: Path, scoring_db: Optional[Path] = None,
                        *, settled_through_utc: Optional[str] = None, sport: str = "NBA") -> dict:
    """Read settled USD ledger amounts; attribute only unambiguous documented pre-bet scores.
    ``sport`` defaults to NBA (the original use); the same strict attribution serves any sport (NFL: step F3)."""
    from contextlib import closing
    cutoff_clause = "(? IS NULL OR julianday(w.settled_utc) <= julianday(?))"
    raw_cutoff_clause = "(? IS NULL OR julianday(t.settled_utc) <= julianday(?))"
    cutoff = (settled_through_utc, settled_through_utc)
    with closing(sqlite3.connect(Path(accounts_db).resolve().as_uri() + "?mode=ro", uri=True)) as c:
        rid = c.execute("select run_id from latest_passed_run").fetchone()[0]
        if rid is None:
            return dict(by_market={}, raw_by_market={}, by_segment={}, run_id=None, coverage_last_placed_utc=None,
                        attribution_status="NO_PASSED_ACCOUNTS_RUN")
        out = {}
        for market, n, stake, pnl in c.execute(
                "select market, count(*), sum(stake_cents), sum(net_pnl_cents) from wagers w where run_id=? and sport=? "
                "and prebet_evidence_category='EXACT_PREBET_PRODUCTION_QUALIFIED' "
                f"and {cutoff_clause} group by market", (rid, sport, *cutoff)):
            out[market] = dict(n=n, stake=stake / 100, pnl=pnl / 100)
        # Raw-ticket cash evidence includes post-baseline tickets, but is never
        # treated as model attribution. Keep it separate from ``by_market`` so
        # callers cannot accidentally combine the two overlapping views.
        raw_out = {}
        try:
            for market, n, stake, pnl in c.execute(
                    "select market, count(*), sum(risk_cents), sum(net_pnl_cents) "
                    "from c_raw_tickets t where run_id=? and sport=? and ticket_status='SETTLED' "
                    f"and {raw_cutoff_clause} group by market", (rid, sport, *cutoff)):
                raw_out[market] = dict(n=n, stake=stake / 100, pnl=pnl / 100,
                                       basis="RAW_TICKET_LEDGER; unattributed")
        except sqlite3.OperationalError:
            raw_out = {}
        cov = c.execute(
            f"select max(placed_utc) from wagers w where run_id=? and sport=? and {cutoff_clause}",
            (rid, sport, *cutoff),
        ).fetchone()[0]
        segment = {}
        if scoring_db:
            c.execute("ATTACH DATABASE ? AS scoring", (Path(scoring_db).resolve().as_uri() + "?mode=ro",))
            # Account links retain the quote's millisecond; scored rows can retain
            # additional microseconds, which julianday rounds to a different ms.
            matches = c.execute(f"""
                SELECT w.wager_key, w.stake_cents, w.net_pnl_cents, a.release_id, a.market, a.tier
                FROM wagers w JOIN wager_links l ON l.run_id=w.run_id AND l.wager_key=w.wager_key
                JOIN scoring.model_score_attribution a ON CAST(a.score_id AS TEXT)=l.score_id
                JOIN scoring.model_scores s ON s.score_id=a.score_id
                WHERE w.run_id=? AND w.sport=? AND a.sport=?
                AND w.prebet_evidence_category='EXACT_PREBET_PRODUCTION_QUALIFIED'
                AND upper(l.match_grade) IN ('EXACT', 'PREBET_EXACT_CONTRACT_AND_PRICE')
                AND a.attribution IN ('DIRECT','DOCUMENTED','USER_CONFIRMED')
                AND a.release_id IS NOT NULL AND a.market=w.market AND a.tier=w.original_frozen_tier
                AND a.action_status='PRODUCTION_QUALIFIED' AND a.production_authorized=1
                AND w.odds_american=a.quoted_odds AND w.stake_cents>0
                AND substr(l.quote_utc, 1, 23)=substr(a.quote_captured_utc, 1, 23)
                AND strftime('%Y-%m-%dT%H:%M:%S', l.quote_utc)=strftime('%Y-%m-%dT%H:%M:%S', a.quote_captured_utc)
                AND julianday(l.placed_utc)=julianday(w.placed_utc)
                AND julianday(a.quote_captured_utc)<=julianday(s.scored_at_utc)
                AND julianday(s.scored_at_utc)<=julianday(w.placed_utc)
                AND julianday(w.placed_utc)<=julianday(w.settled_utc)
                AND {cutoff_clause}
                """, (rid, sport, sport, *cutoff)).fetchall()
            candidates = defaultdict(set)
            for key, stake, pnl, release, market, tier in matches:
                candidates[key].add((stake, pnl, release, market, tier))
            sums = defaultdict(lambda: [0, 0, 0])
            for choices in candidates.values():
                if len(choices) != 1:
                    continue
                stake, pnl, release, market, tier = next(iter(choices))
                agg = sums[(release, market, tier)]
                agg[0] += 1
                agg[1] += stake
                agg[2] += pnl
            segment = {k: dict(n=v[0], stake=v[1]/100, pnl=v[2]/100) for k,v in sums.items()}
    from gambling.accounts.sheet_links import signal_links
    return dict(by_market=out, raw_by_market=raw_out, by_segment=segment, run_id=rid, coverage_last_placed_utc=cov,
                sheet_links=signal_links(accounts_db) if sport == "NBA" else None,
                exposure=exposure_summary(accounts_db, as_of_utc=settled_through_utc, sport=sport),
                attribution_status="STRICT_PREBET_LINKS" if scoring_db else "SCORING_DB_NOT_SUPPLIED")


def exposure_summary(accounts_db: Path, *, as_of_utc: Optional[str] = None, sport: str = "NBA") -> dict:
    """Return open ticket exposure for ``sport`` only when the account export covers ``as_of_utc``."""
    from contextlib import closing
    def instant(value):
        return datetime.fromisoformat(value.replace("Z", "+00:00")).astimezone(timezone.utc)

    with closing(sqlite3.connect(Path(accounts_db).resolve().as_uri() + "?mode=ro", uri=True)) as c:
        rid = c.execute("SELECT run_id FROM latest_passed_run").fetchone()[0]
        if rid is None:
            return dict(status="NO_PASSED_ACCOUNTS_RUN", open_count=None, risk=None, coverage_to=None)
        try:
            windows = c.execute(
                "SELECT from_utc, to_utc FROM coverage_windows WHERE covers=1"
            ).fetchall()
        except sqlite3.OperationalError:
            return dict(status="EXPOSURE_SCHEMA_UNAVAILABLE", open_count=None, risk=None,
                        coverage_to=None, run_id=rid)
        coverage_to = max((end for _, end in windows if end), key=instant, default=None)
        target = instant(as_of_utc or coverage_to) if (as_of_utc or coverage_to) else None
        if target is None or not any(start and end and instant(start) <= target <= instant(end)
                                         for start, end in windows):
            return dict(status="UNKNOWN_COVERAGE", open_count=None, risk=None,
                        coverage_to=coverage_to, run_id=rid)
        count = risk_cents = 0
        for risk, placed, settled in c.execute(
                "SELECT risk_cents, placed_utc, settled_utc FROM c_raw_tickets "
                "WHERE run_id=? AND sport=?", (rid, sport)):
            if placed is None:
                if settled is None or instant(settled) > target:
                    return dict(status="UNKNOWN_TICKET_TIME", open_count=None, risk=None,
                                coverage_to=coverage_to, run_id=rid)
                continue
            if instant(placed) <= target and (settled is None or instant(settled) > target):
                count += 1
                risk_cents += risk
        return dict(status="COVERED", open_count=count, risk=risk_cents / 100,
                    coverage_to=coverage_to, run_id=rid)


# ----------------------------------------------------------------- scoring
def score_run(run_dir: Path, v3, cfg, check_r4: bool = True) -> dict:
    run_dir = Path(run_dir)
    man = json.loads((run_dir / "manifest.json").read_text(encoding="utf-8"))
    qjson = next((run_dir / "inputs").glob("*_nba_quotes.json"))
    hist = next((run_dir / "inputs").glob("nba_history_through_*.csv"))
    capture = Path(man["inputs"]["capture_quotes_csv"]["path"])
    if not capture.is_file():
        capture = run_dir / "inputs" / "quotes.csv"
    games = json.loads(qjson.read_text(encoding="utf-8"))
    with open(run_dir / "forecasts.csv", newline="", encoding="utf-8") as f:
        r4 = list(csv.DictReader(f))
    check = "NOT_RUN"
    if check_r4:
        rerun = fm.run_frozen("R4", qjson, hist)
        keys = ("Game", "Market", "Selection", "Odds", "Tier", "Sizing_Status")
        nums = ("Model_P", "EV", "Full_Kelly", "Adjusted_Kelly", "Model_Home_Margin", "Predicted_Total",
                "Structural_Home_Win_P")
        same = len(rerun) == len(r4) and all(
            all(a[k] == b[k] for k in keys) and all(
                (_f(a[k]) is None and _f(b[k]) is None) or (_f(a[k]) is not None and _f(b[k]) is not None and
                                                         abs(_f(a[k]) - _f(b[k])) <= 1e-9) for k in nums)
            for a, b in zip(rerun, r4))
        check = "R4_RERUN_REPRODUCED" if same else "R4_RERUN_DIFFERS"
    r3_file, r3_ev = run_dir / "forecasts_r3.csv", man.get("r3_evidence", {})
    if r3_ev.get("status") == "SCORED_UNCERTIFIED" and r3_file.is_file():
        if _sha(r3_file) != r3_ev["forecasts_sha256"]:
            raise ValueError(f"{r3_file}: hash differs from the run manifest")
        with open(r3_file, newline="", encoding="utf-8") as f:
            r3 = list(csv.DictReader(f))
        r3_source = "RUN_FOLDER (hash matches run manifest)"
    else:
        r3 = fm.run_frozen("R3", qjson, hist)
        r3_source = "RERUN (pinned release; run folder has no R3 forecasts)"
    with open(capture, newline="", encoding="utf-8") as f:
        cap = [r for r in csv.DictReader(f) if r["sport"] == "NBA"]
    return dict(run_dir=run_dir, manifest=man, games=games, forecasts={"R4": r4, "R3": r3}, capture=cap,
                capture_path=capture, quotes_json=qjson, history=hist, r4_check=check, r3_source=r3_source,
                shas=dict(quotes=_sha(qjson), history=_sha(hist), capture=_sha(capture)))


# The frozen NBA rules evaluate a subset of the quoted sides. For any other side the runtime row carries this exact
# reason (gambling.betsheets.contract keys the "not evaluated" status off it; a test pins the literal).
NOT_EVALUATED_REASON = "side not evaluated by frozen rule"


def _tip_ct(start_utc: str) -> str:
    """Tip time in Central; manually supplied quotes may carry no start time."""
    if not start_utc:
        return "UNKNOWN (not supplied)"
    return datetime.fromisoformat(start_utc.replace("Z", "+00:00")).astimezone(CENTRAL).strftime("%Y-%m-%d %H:%M")


def _betline(market, side, line, away, home, odds):
    o = f"{int(odds):+d}" if float(odds).is_integer() else f"{odds:+}"
    if market == "Moneyline":
        return f"{away if side == 'Away' else home} ML {o}"
    if market == "Spread":
        return f"{away if side == 'Away' else home} {float(line):+g} ({o})"
    return f"{side} {float(line):g} ({o}) {away.split()[-1]}/{home.split()[-1]}"


def _production(model: str, is_tier: bool, tier: str, fk: float, auth) -> str:
    """Same vocabulary as the canonical sheet; authority only from the registry at quote time."""
    if not is_tier:
        return "BROAD_RESEARCH_NOT_AUTHORIZED" + (" (Lean: normal_wager false)" if tier == "Lean" else "")
    if tier not in ("B", "B+"):
        return f"SHADOW_NOT_AUTHORIZED ({model} totals SHADOW_ONLY)"
    if fk <= 0:
        return "QUALIFIED_TIER_NO_POSITIVE_EV"
    if auth is None:
        return "QUALIFIED_REGISTRY_NOT_SUPPLIED (no release registry: cannot be production)"
    if auth.role == "CHAMPION" and auth.wagering_authorized:
        return f"PRODUCTION_QUALIFIED ({model} champion, frozen V27 rule)"
    return f"QUALIFIED_NOT_WAGER_AUTHORIZED ({auth.role})"


def build_rows(snap: dict, label: str, verification: str, note: str, v3, cfg, segs: dict, paper: dict,
               actual: Optional[dict], scored_utc: str, authority=None, partial=False) -> tuple[list[dict], list[dict]]:
    rows, lines = [], []
    cap = {(r["description"], r["market"], r["side"]): r for r in snap["capture"]}
    for g in snap["games"]:
        date, game, away, home = g[:4]
        for (m, s), q in sorted(((k[1:], v) for k, v in cap.items() if k[0] == game)):
            if partial and q["quote_status"] != "AVAILABLE_PARTIAL_RESEARCH":
                continue
            lines.append(dict(Snapshot=label, Verification=verification, **{"Tip CT": _tip_ct(q["start_utc"])},
                              Game=game, Market=m, Side=s, Selection=q["selection"],
                              Line=_f(q["line"]), **{"American Odds": float(q["odds_american"])},
                              **{"Quote As-Of UTC": q["snapshot_as_of_utc"], "Event ID": q["event_id"],
                                 "Price ID": q.get("price_id") or "", "Quote Status": q["quote_status"],
                                 "Source": q.get("source_variant", ""), "Attempt": q.get("source_attempt_id", "")}))
        for model in [m for m in ("R4", "R3") if snap["forecasts"].get(m)]:
            fc = [r for r in snap["forecasts"][model] if r["Game"] == game]
            if not fc:
                continue
            sc = fm.score_available_markets(v3, cfg, fc[0], g) if partial else fm.score_game(v3, cfg, fc[0], g)
            for (m, s), r in sc.items():
                q = cap[(game, m, s)]
                odds = float(q["odds_american"]); line = _f(q["line"]); b = _net(odds)  # noqa: E702
                sel_name = {("Moneyline", "Away"): away + " ML", ("Moneyline", "Home"): home + " ML"}.get((m, s))
                native = None if partial else next((x for x in fc if x["Market"] == m and (
                    x["Selection"] == sel_name if m == "Moneyline" else
                    x["Selection"] == f"{away if s == 'Away' else home} {line:+g}" if m == "Spread" else
                    x["Selection"] == f"{s} {line:g}")), None)
                native_tier = native["Tier"] if native else "NOT_EVALUATED_SIDE"
                base = {"Snapshot": label, "Evidence Category": "A. Verified" if verification == "VERIFIED"
                        else "B. Provisional", "Tip CT": _tip_ct(q["start_utc"]),
                        "Game": game, "Betline": _betline(m, s, line, away, home, odds)}
                tier = r["tier"]
                if model == "R3" and m == "Total" and tier == "B":
                    tier = "Shadow"  # R3 ACTIVE_RELEASE: totals SHADOW_ONLY
                v3_tier_for_check = "Pass" if tier in ("Pass",) else tier
                expect = native_tier if native else "Pass"
                tier_check = "MATCH" if (expect == v3_tier_for_check or (tier == "Shadow" and expect == "B")) \
                    else f"MISMATCH (native {expect}, V3 {tier})"
                if partial:
                    tier_check = "NOT_REPLAYED"
                bases = [("BROAD_V3", r["broad_p_win"], r["broad_p_push"], r["broad_p_loss"])]
                # V3 can compute a B-tier score even when frozen R3 demotes
                # the total to Shadow. Only the broad research basis exists then.
                if r.get("tier_score") and not (model == "R3" and m == "Total" and tier == "Shadow"):
                    t = r["tier_score"]
                    bases.insert(0, ("ORIGINAL_TIER", t["p_win"], t["p_push"], t["p_loss"]))
                for basis, pw, pp, pl in bases:
                    ev = b * pw - pl
                    fk = max(0.0, (b * pw - pl) / (b * (pw + pl))) if pw + pl > 0 else 0.0
                    cond = pw / (pw + pl) if pw + pl > 0 else None
                    be = 1 / (1 + b)
                    is_tier = basis == "ORIGINAL_TIER"
                    seg_name = SEG_OF.get((m, tier)) if is_tier else f"Broad V3 {m}" + (f" (tier {tier})" if tier != "Pass" else "")
                    # V27 segment history belongs to R4 only; never assigned to R3.
                    hist = segs.get(seg_name) if (is_tier and model == "R4") else None
                    auth = authority.at(fm.RELEASE_ID[model], q["snapshot_as_of_utc"]) if authority else None
                    prod = "RESEARCH_ONLY_PARTIAL_BOARD" if partial else _production(model, is_tier, tier, fk, auth)
                    ev_cond = (b * cond - (1 - cond)) if cond is not None else None
                    # Adjusted Kelly: only the frozen scorer's own shadow portfolio output, on its own contract.
                    if is_tier and native and native["Tier"] in ("B", "B+") and _f(native["Full_Kelly"]):
                        ak = _f(native["Adjusted_Kelly"])
                        ak_status = ("SHADOW_ONLY: native frozen portfolio optimizer (" + native["Adjusted_Kelly_Status"]
                                     + "); not certified; existing open exposure NOT SUPPLIED") if ak is not None else \
                            "UNAVAILABLE: " + native["Adjusted_Kelly_Status"]
                    else:
                        ak, ak_status = None, ("UNAVAILABLE: no validated joint optimizer for the broad V3 basis"
                                               if not is_tier else "UNAVAILABLE: frozen scorer produced no sizing for this side")
                    if partial:
                        ak, ak_status = None, "UNAVAILABLE: incomplete board; native portfolio not replayed"
                    pkey = (model, basis, seg_name if is_tier else f"Broad V3 {m} (positive EV)")
                    pap = paper.get(pkey) if paper is not None else None
                    # Market aggregates are not proof of release/tier attribution.
                    act_n, act_pnl = "UNAVAILABLE", "UNAVAILABLE"
                    act_basis = ("accounts database not supplied" if actual is None else
                                 "market-level cash evidence only; release/tier attribution not established")
                    act_per = "UNAVAILABLE"
                    if actual is not None and is_tier:
                        evidence = actual.get("by_segment", {}).get((fm.RELEASE_ID[model], m, tier))
                        if evidence:
                            act_n, act_pnl = evidence["n"], evidence["pnl"]
                            act_per = round(act_pnl / act_n, 2)
                            act_basis = f"strict pre-bet release/market/tier links; accounts run {actual['run_id']}"
                    rows.append({**base,
                                 "Model Name": f"{model} {fm.ROLE[model].lower()} ({fm.MODELS[model]})",
                                 "Release ID": fm.RELEASE_ID[model],
                                 "Registry Role": auth.role if auth else "REGISTRY_NOT_SUPPLIED",
                                 "Segment": seg_name,
                                 "Total Profit/Loss": "UNAVAILABLE",
                                 "Profit/Loss per Bet": "UNAVAILABLE",
                                 "Model Role": fm.ROLE[model],
                                 "Signal Class": "Original production tier" if is_tier else "Broad-market research",
                                 "Original Tier": tier, "Market": m, "Side": s, "Line": line, "American Odds": odds,
                                 "Probability Basis": ("ORIGINAL_TIER: V27 segment rate P(win|decisive); push from frozen V3 table"
                                                       if is_tier else "BROAD_V3: calibrated P; shadow for authorization"),
                                 "P(Win)": pw, "P(Push)": pp, "P(Loss)": pl, "P(Win|Decisive)": cond,
                                 "Break-even P(Win|Decisive)": be, "Probability Edge": (cond - be) if cond is not None else None,
                                 "EV (per 1u risked)": ev,
                                 "EV Basis": "UNCONDITIONAL_PUSH_AWARE (b*P(Win) - P(Loss); push refunds)",
                                 "EV | Decisive (conditional)": ev_cond,
                                 "Frozen Scorer EV (cond. non-push)": _f(native["EV"]) if (is_tier and native) else None,
                                 "Full Kelly": fk, "Adjusted Kelly": ak, "Adjusted Kelly Status": ak_status,
                                 "Dunks & Threes EV": None, "Dunks & Threes Status": DUNKS_STATUS,
                                 "Forecast Card EV": None, "Forecast Card Status": FORECASTCARD_STATUS,
                                 "Hoops EV": None, "Hoops Status": HOOPS_STATUS,
                                 "Historical Sample Size": hist["n"] if hist else "UNAVAILABLE",
                                 "Historical Backtest Cash P&L ($)": "UNAVAILABLE",
                                 "Historical Backtest Cash P&L per Bet ($)": "UNAVAILABLE",
                                 "Historical Hypothetical Bet Count": hist["n"] if hist else "UNAVAILABLE",
                                 "Historical Evidence Basis": hist["basis"] if hist else (
                                     "NOT ESTABLISHED for R3 (equivalent segment history not demonstrated)" if model == "R3"
                                     else "NOT COMPUTED for broad V3 basis"),
                                 "Prospective Paper Bets (settled)": pap["n"] if pap else 0 if paper is not None else "UNAVAILABLE",
                                 "Prospective Paper Cash P&L ($)": "UNAVAILABLE",
                                 "Prospective Paper Basis": ("native V4.9 ledger Nov 22-23 slates, unique contracts, re-settled on ESPN finals"
                                                             if paper is not None else "ledger not supplied"),
                                 "Actual Attributable P&L ($)": act_pnl, "Actual Attributable P&L per Bet ($)": act_per, "Actual Wager Count": act_n,
                                 "Actual Attribution Basis": act_basis,
                                 "Production Qualification": prod,
                                 "Verification Status": f"{verification}: {note}",
                                 "Native Tier Check": tier_check,
                                 "Edge Metric": r.get("edge_for_side", r.get("structural_residual")),
                                 "Model Home Margin": float(fc[0]["Model_Home_Margin"]),
                                 "Model Total": float(fc[0]["Predicted_Total"]),
                                 "Structural Home Win P": float(fc[0]["Structural_Home_Win_P"]),
                                 "Event ID": q["event_id"], "Price ID": q.get("price_id") or "",
                                 "Contract ID": f"{q['event_id']}|{m}|{s}|{'' if line is None else f'{line:g}'}|{odds:g}",
                                 "Quote As-Of UTC": q["snapshot_as_of_utc"], "Scored UTC": scored_utc,
                                 "Model Version": fm.MODELS[model],
                                 "Probability Framework": f"{fm.V3_LABEL} ({fm.V3_RELEASE_ID})",
                                 "History SHA-256": snap["shas"]["history"][:16],
                                 "Quotes SHA-256": snap["shas"]["capture"][:16],
                                 "Reason": "Partial board: candidate tier from frozen V3; native rule not replayed" if partial else native["Reason"] if native else NOT_EVALUATED_REASON})
    return rows, lines


def mark_groups(rows: list[dict]) -> None:
    pos = defaultdict(list)
    for r in rows:
        if r["EV (per 1u risked)"] > 0:
            pos[(r["Snapshot"], r["Contract ID"])].append(r["Model Name"].split()[0] + "/" + r["Probability Basis"].split(":")[0])
    for r in rows:
        k = pos.get((r["Snapshot"], r["Contract ID"]), [])
        r["Same-Opportunity Group"] = (f"1 contract, {len(k)} positive model rows: " + ", ".join(k)
                                       + " (not independent wagers)") if len(k) > 1 else ""


def line_changes(lines: list[dict]) -> list[dict]:
    snaps = list(dict.fromkeys(l["Snapshot"] for l in lines))
    if len(snaps) < 2:
        return []
    a, b = snaps[0], snaps[1]
    A = {(l["Game"], l["Market"], l["Side"]): l for l in lines if l["Snapshot"] == a}
    B = {(l["Game"], l["Market"], l["Side"]): l for l in lines if l["Snapshot"] == b}
    out = []
    for k in sorted(set(A) | set(B)):
        x, y = A.get(k), B.get(k)
        if x and y:
            st = "UNCHANGED" if (x["Line"], x["American Odds"]) == (y["Line"], y["American Odds"]) else \
                "CHANGED_LINE" if x["Line"] != y["Line"] else "CHANGED_PRICE"
        else:
            st = "REMOVED" if x else "NEW"
        out.append({"Game": k[0], "Market": k[1], "Side": k[2], f"{a} Line": x and x["Line"], f"{a} Odds": x and x["American Odds"],
                    f"{b} Line": y and y["Line"], f"{b} Odds": y and y["American Odds"], "Status": st})
    return out


# ----------------------------------------------------------------- workbook
ORDER = ["Snapshot", "Evidence Category", "Tip CT", "Game", "Betline", "Model Name", "Release ID", "Registry Role",
         "Segment", "Total Profit/Loss",
         "Profit/Loss per Bet", "Model Role", "Signal Class", "Original Tier", "Market", "Side", "Line", "American Odds",
         "Probability Basis", "P(Win)", "P(Push)", "P(Loss)", "P(Win|Decisive)", "Break-even P(Win|Decisive)",
         "Probability Edge", "EV (per 1u risked)", "EV Basis", "EV | Decisive (conditional)",
         "Frozen Scorer EV (cond. non-push)", "Full Kelly", "Adjusted Kelly",
         "Adjusted Kelly Status", "Dunks & Threes EV", "Dunks & Threes Status", "Forecast Card EV", "Forecast Card Status", "Hoops EV", "Hoops Status", "Historical Sample Size",
         "Historical Backtest Cash P&L ($)", "Historical Backtest Cash P&L per Bet ($)",
         "Historical Hypothetical Bet Count", "Historical Evidence Basis", "Prospective Paper Bets (settled)",
         "Prospective Paper Cash P&L ($)", "Prospective Paper Basis", "Actual Attributable P&L ($)", "Actual Attributable P&L per Bet ($)", "Actual Wager Count",
         "Actual Attribution Basis", "Production Qualification", "Verification Status", "Native Tier Check",
         "Same-Opportunity Group", "Edge Metric", "Model Home Margin", "Model Total", "Structural Home Win P",
         "Event ID", "Price ID", "Contract ID", "Quote As-Of UTC", "Scored UTC", "Model Version",
         "Probability Framework", "History SHA-256", "Quotes SHA-256", "Reason"]
HEADER_NOTE = {"Total Profit/Loss": "Total Profit/Loss (historical cash USD)",
               "Profit/Loss per Bet": "Profit/Loss per Bet (historical cash USD)",
               "EV (per 1u risked)": "EV (push-aware, per 1u risked)"}
PCT = {"P(Win)", "P(Push)", "P(Loss)", "P(Win|Decisive)", "Break-even P(Win|Decisive)", "Probability Edge",
       "EV (per 1u risked)", "EV | Decisive (conditional)", "Frozen Scorer EV (cond. non-push)", "Full Kelly",
       "Adjusted Kelly", "Structural Home Win P", "Dunks & Threes EV", "Forecast Card EV", "Hoops EV", "ESPN BPI EV", "ROI"}


def _sheet(wb, title, rows, cols=None, headers=None):
    from openpyxl.styles import Alignment, Font, PatternFill
    from openpyxl.utils import get_column_letter
    ws = wb.create_sheet(title)
    cols = cols or (list(rows[0]) if rows else ["(no rows)"])
    ws.append([(headers or {}).get(c, c) for c in cols])
    for c in ws[1]:
        c.font = Font(bold=True, color="FFFFFF"); c.fill = PatternFill("solid", fgColor="1F3864")  # noqa: E702
        c.alignment = Alignment(wrap_text=True, vertical="top")
    for r in rows:
        ws.append([r.get(c) for c in cols])
    for j, c in enumerate(cols, 1):
        letter = get_column_letter(j)
        width = min(60, max(10, len(str((headers or {}).get(c, c))) // 2 + 4,
                            *(len(str(r.get(c) or "")) + 1 for r in rows[:200])))
        ws.column_dimensions[letter].width = width
        if c in {"Total Profit/Loss", "Profit/Loss per Bet", "P&L", "P&L per Bet"} or c.endswith("($)"):
            for cell in ws[letter][1:]:
                if isinstance(cell.value, (int, float)):
                    cell.number_format = '$#,##0.00;-$#,##0.00'
        if c in PCT:
            for cell in ws[letter][1:]:
                if isinstance(cell.value, float):
                    cell.number_format = "0.00%"
    ws.freeze_panes = "F2" if "Betline" in cols else "A2"
    if rows:
        ws.auto_filter.ref = ws.dimensions
    return ws


def attach_windows(rows, actual):
    """Extend only account-enabled delivery copies. Keep the 66 model fields frozen."""
    if actual is None:
        return
    from gambling.accounts.cash_windows import FIELDS, HEADERS, windows
    from gambling.accounts.sheet_links import research_segment
    for r in rows:
        if r["Signal Class"] == "Original production tier":
            key = (r["Release ID"], r["Market"], r["Original Tier"])
        else:
            ev = _f(r.get("EV (per 1u risked)"))
            key = (fm.V3_RELEASE_ID, r["Market"], research_segment(fm.V3_RELEASE_ID, ev)) if ev and ev > 0 else None
        values = windows(actual, key, r.get("Quote As-Of UTC"))
        r.update({h: values[k] for h, k in zip(HEADERS, FIELDS)})


def delivery_columns(rows):
    from gambling.accounts.cash_windows import HEADERS
    base = ORDER + [c for c in OPTIONAL if rows and c in rows[0]]
    return base + list(HEADERS) if rows and HEADERS[0] in rows[0] else base


def write_workbook(path: Path, rows, lines, changes, pnl_rows, status_rows) -> None:
    from openpyxl import Workbook
    wb = Workbook(); wb.remove(wb.active)  # noqa: E702
    key = lambda r: (r["Evidence Category"], r["Tip CT"], r["Game"], 0 if r["Signal Class"].startswith("Original") else 1,  # noqa: E731
                     r["Model Role"] != "CHAMPION", r["Market"], r["Side"])
    pos = sorted((r for r in rows if r["EV (per 1u risked)"] > 0), key=key)
    _sheet(wb, "Betsheet", pos, delivery_columns(rows), HEADER_NOTE)
    _sheet(wb, "All Scored", sorted(rows, key=key), delivery_columns(rows), HEADER_NOTE)
    _sheet(wb, "Current Lines", lines)
    _sheet(wb, "P&L Summary", pnl_rows)
    _sheet(wb, "Status", status_rows)
    _sheet(wb, "Line Changes", changes)
    wb.save(path)


def build(runs: list[tuple[Path, str, str, str]], out: Path, ledger: Optional[Path] = None,
          scoring_db: Optional[Path] = None, accounts_db: Optional[Path] = None, check_r4: bool = True,
          scored_utc: Optional[str] = None, dunks_probabilities: Optional[Path] = None, hoops_probabilities: Optional[Path] = None) -> dict:
    from gambling.scoring.sheet import Authority
    out = Path(out); out.mkdir(parents=True, exist_ok=False)
    scored_utc = scored_utc or datetime.now(timezone.utc).isoformat(timespec="seconds")
    authority = Authority.from_sqlite(str(scoring_db)) if scoring_db else None
    v3, cfg = fm.load_v3()
    segs = fm.v27_segments()
    paper, paper_detail = (ledger_paper(ledger, scoring_db) if ledger and scoring_db else (None, []))
    actual = actual_attributable(accounts_db, scoring_db) if accounts_db else None
    rows, lines, status = [], [], []
    for run_dir, label, verification, note in runs:
        snap = score_run(run_dir, v3, cfg, check_r4)
        (out / label).mkdir()
        for model in ("R4", "R3"):
            with open(out / label / f"{model}_forecasts.csv", "w", newline="", encoding="utf-8") as f:
                w = csv.DictWriter(f, fieldnames=list(snap["forecasts"][model][0]), lineterminator="\n")
                w.writeheader(); w.writerows(snap["forecasts"][model])  # noqa: E702
        r, l = build_rows(snap, label, verification, note, v3, cfg, segs, paper, actual, scored_utc, authority)
        rows += r; lines += l
        h = snap["manifest"]["inputs"]["history"]
        status += [dict(Item=f"{label}: verification", Value=f"{verification}: {note}"),
                   dict(Item=f"{label}: capture", Value=f"{snap['capture_path']} sha256 {snap['shas']['capture']}"),
                   dict(Item=f"{label}: quote as-of UTC", Value=str(snap['manifest']['inputs']['capture_quotes_csv'].get('quote_as_of_utc_max'))),
                   dict(Item=f"{label}: history", Value=f"through {h['last_date']} (+{h['espn_rows_added']} ESPN finals on frozen base); sha256 {snap['shas']['history']}"),
                   dict(Item=f"{label}: games scored", Value=str(len(snap['games']))),
                   dict(Item=f"{label}: R4 reproducibility", Value=snap["r4_check"]),
                   dict(Item=f"{label}: R3 forecasts", Value=snap["r3_source"]),
                   dict(Item=f"{label}: source run", Value=f"{run_dir} ({snap['manifest']['run_id']}, {snap['manifest']['validation_status']})")]
    dunks_count = 0
    if dunks_probabilities is not None:
        raw = Path(dunks_probabilities).read_bytes()
        dunks_count = apply_dunks_probabilities(rows, json.loads(raw))
        status.append(dict(Item='Dunks & Threes input SHA256', Value=hashlib.sha256(raw).hexdigest()))
    hoops_count = 0
    if hoops_probabilities is not None:
        raw = Path(hoops_probabilities).read_bytes()
        hoops_count = apply_hoops_probabilities(rows, json.loads(raw))
        (out / "hoops_probabilities.json").write_bytes(raw)
        status.append(dict(Item="Hoops input SHA256", Value=hashlib.sha256(raw).hexdigest()))
    mark_groups(rows)
    mism = [r for r in rows if r["Native Tier Check"] != "MATCH"]
    status += [dict(Item="Pipeline", Value=PIPELINE_ID), dict(Item="Scored UTC", Value=scored_utc),
               dict(Item="Champion", Value=f"{fm.RELEASE_ID['R4']} / {fm.R4_LABEL} (legacy_models/nba_r4; pinned manifest {fm.PINNED_MANIFEST['R4'][:16]} verified)"),
               dict(Item="Challenger", Value=f"{fm.RELEASE_ID['R3']} / {fm.R3_LABEL} (legacy_models/nba_r3; pinned manifest {fm.PINNED_MANIFEST['R3'][:16]} verified; not wager-authorized)"),
               dict(Item="Probability framework", Value=f"{fm.V3_RELEASE_ID} / {fm.V3_LABEL} (code {fm.V3_CODE_SHA[:16]}, config {fm.V3_CONFIG_SHA[:16]})"),
               dict(Item="Authority", Value=f"release registry {scoring_db}" if authority else "NONE: registry not supplied; no row can be production"),
               dict(Item="EV convention", Value="EV (per 1u risked) = unconditional push-aware b*P(Win) - P(Loss); conditional EV and frozen scorer EV kept beside it"),
               dict(Item="V27 tier rule cross-check (V3 vs native scorer)", Value=f"{len(rows) - len(mism)} match, {len(mism)} mismatch"),
               dict(Item="Adjusted Kelly", Value="Shadow only (native frozen optimizer on its own contracts); production Adjusted Kelly not promoted"),
               dict(Item="Dunks & Threes", Value=f"{dunks_count} rows matched; supplied probabilities uncertified" if dunks_probabilities is not None else DUNKS_STATUS),
               dict(Item="Hoops", Value=f"{hoops_count} rows matched; supplied probabilities uncertified" if hoops_probabilities is not None else HOOPS_STATUS),
               dict(Item="Open exposure", Value="UNKNOWN: current open wagers not supplied (not zero)"),
               dict(Item="Promotion", Value="None. No coefficients, thresholds, calibration or sizing authority changed.")]
    attach_windows(rows, actual)
    pnl = pnl_rows(segs, paper, actual)
    changes = line_changes(lines)
    path = out / f"NBA_BETSHEET_{runs[0][0].parent.name}_{out.name}.xlsx"
    write_workbook(path, rows, lines, changes, pnl, status)
    with open(out / "all_scored.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=delivery_columns(rows), extrasaction="ignore", lineterminator="\n"); w.writeheader(); w.writerows(rows)  # noqa: E702
    if paper_detail:
        with open(out / "ledger_resettlement.csv", "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=list(paper_detail[0]), lineterminator="\n"); w.writeheader(); w.writerows(paper_detail)  # noqa: E702
    manifest = dict(pipeline=PIPELINE_ID, scored_utc=scored_utc, workbook=path.name, workbook_sha256=_sha(path),
                    rows=len(rows), positive_ev_rows=sum(r["EV (per 1u risked)"] > 0 for r in rows),
                    tier_mismatches=len(mism), status=status)
    (out / "manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    return dict(manifest=manifest, rows=rows, lines=lines, changes=changes, pnl=pnl, workbook=path)


def pnl_rows(segs: dict, paper: Optional[dict], actual: Optional[dict]) -> list[dict]:
    """P&L Summary sheet: evidence types kept separate (R4 historical hypothetical, prospective paper, actual)."""
    pnl = []
    for seg, s in segs.items():
        pnl.append({"Evidence Type": "1. Historical hypothetical (backtest)", "Model": "R4 champion (frozen V27)",
                    "Segment": seg, "Bets": s["n"], "P&L": "UNAVAILABLE", "Unit": "USD",
                    "P&L per Bet": "UNAVAILABLE", "ROI": s["roi"], "Basis": s["basis"]})
    if paper is not None:
        for (model, basis, seg), a in sorted(paper.items()):
            pnl.append({"Evidence Type": "2. Prospective paper", "Model": model, "Segment": f"{basis}: {seg}",
                        "Bets": a["n"], "P&L": "UNAVAILABLE", "Unit": "USD",
                        "P&L per Bet": "UNAVAILABLE", "ROI": None,
                        "Basis": f"native ledger unique contracts; {a['wins']} W / {a['pushes']} P; {a['pending']} pending; re-settled on ESPN finals"})
    if actual is not None:
        for m, a in sorted(actual["by_market"].items()):
            pnl.append({"Evidence Type": "3. Actual realized (sportsbook)", "Model": "Release/tier unverified (market aggregate)",
                        "Segment": f"NBA {m} EXACT_PREBET_PRODUCTION_QUALIFIED", "Bets": a["n"], "P&L": a["pnl"],
                        "Unit": "USD", "P&L per Bet": round(a["pnl"] / a["n"], 2) if a["n"] else None, "ROI": a["pnl"] / a["stake"] if a["stake"] else None,
                        "Basis": f"accounts run {actual['run_id']}; NBA placements through {actual['coverage_last_placed_utc']}"})
        for m, a in sorted(actual.get("raw_by_market", {}).items()):
            pnl.append({"Evidence Type": "3a. Actual realized (raw account ledger; unattributed)",
                        "Model": "No model attribution", "Segment": f"NBA {m} raw-ticket ledger",
                        "Bets": a["n"], "P&L": a["pnl"], "Unit": "USD",
                        "P&L per Bet": round(a["pnl"] / a["n"], 2) if a["n"] else None,
                        "ROI": a["pnl"] / a["stake"] if a["stake"] else None,
                        "Basis": f"accounts run {actual['run_id']}; {a.get('basis', 'raw ticket ledger')}; do not sum with strict market totals"})
    if actual is not None:
        for (release, market, tier), a in sorted(actual.get("by_segment", {}).items()):
            pnl.append({"Evidence Type": "4. Actual realized (verified segment; subset of market aggregate)",
                        "Model": release, "Segment": SEG_OF.get((market, tier), f"{market} {tier}"),
                        "Bets": a["n"], "P&L": a["pnl"], "Unit": "USD",
                        "P&L per Bet": round(a["pnl"]/a["n"], 2), "ROI": a["pnl"]/a["stake"],
                        "Basis": f"strict pre-bet links; accounts run {actual['run_id']}; do not sum with market totals"})
    return pnl


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--run", action="append", required=True,
                    help="NBA daily run folder; optional '=VERIFIED|PROVISIONAL[:note]'; first is the primary snapshot")
    ap.add_argument("--out", required=True)
    ap.add_argument("--ledger"); ap.add_argument("--scoring-db"); ap.add_argument("--accounts-db")  # noqa: E702
    ap.add_argument("--dunks-probabilities", help="JSON array of documented selection-level pregame probabilities")
    ap.add_argument("--hoops-probabilities", help="JSON array of documented Hoops selection-level pregame probabilities")
    a = ap.parse_args(argv)
    runs = []
    for i, spec in enumerate(a.run):
        path, _, rest = spec.partition("=")
        ver, _, note = (rest or "VERIFIED").partition(":")
        runs.append((Path(path), chr(ord("A") + i), ver, note or "native Bovada capture"))
    res = build(runs, Path(a.out), Path(a.ledger) if a.ledger else None, Path(a.scoring_db) if a.scoring_db else None,
                Path(a.accounts_db) if a.accounts_db else None, dunks_probabilities=Path(a.dunks_probabilities) if a.dunks_probabilities else None,
                hoops_probabilities=Path(a.hoops_probabilities) if a.hoops_probabilities else None)
    print(json.dumps({k: v for k, v in res["manifest"].items() if k != "status"}, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
