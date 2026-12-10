"""Read-only NCAABB actual-cash export with strict prebet score evidence."""

import argparse
import csv
import hashlib
import io
import json
import re
import sqlite3
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path
from zoneinfo import ZoneInfo


LEDGER_FIELDS = ("wager_id", "sport", "status", "market", "stake_cents",
                 "net_pnl_cents", "settled_date_chicago", "identity_basis")
COHORT_FIELDS = ("sport", "market", "match_basis", "direction", "model_or_role",
                 "tier", "bets", "pnl_cents", "risk_cents")
SEGMENT_FIELDS = ("model_version", "market", "segment", "bets", "pnl_cents", "risk_cents")
MATCH_FIELDS = (
    "wager_id", "score_id", "model_batch_id", "model_version", "tier", "market",
    "selection", "line", "odds_american", "segment", "placed_utc", "quote_utc",
    "scored_utc", "quote_id", "score_source_sha256", "stake_cents", "pnl_cents",
)
MARKETS = {"Moneyline", "Spread", "Total"}
CHICAGO = ZoneInfo("America/Chicago")


def _sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _integer(value, label):
    if type(value) is not int:
        raise ValueError(f"Invalid integer cents: {label}")
    return value


def _csv_bytes(fields, rows):
    buffer = io.StringIO(newline="")
    writer = csv.DictWriter(buffer, fieldnames=fields, lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    return buffer.getvalue().encode("utf-8")


def _chicago_date(value):
    try:
        stamp = datetime.fromisoformat(value.replace("Z", "+00:00"))
        if stamp.tzinfo is None:
            raise ValueError("naive timestamp")
        return stamp.astimezone(CHICAGO).date().isoformat()
    except (AttributeError, TypeError, ValueError) as exc:
        raise ValueError("Invalid settled UTC timestamp") from exc


def _utc(value, label):
    try:
        stamp = datetime.fromisoformat(value.replace("Z", "+00:00"))
        if stamp.tzinfo is None:
            raise ValueError("naive timestamp")
        return stamp.astimezone(timezone.utc)
    except (AttributeError, TypeError, ValueError) as exc:
        raise ValueError("Invalid " + label + " UTC timestamp") from exc


def _same_number(left, right):
    if left is None or right is None:
        return left is None and right is None
    try:
        from decimal import Decimal
        return Decimal(str(left).strip().replace("+", "")) == Decimal(str(right))
    except Exception:
        return False


def _flag_is(value, expected):
    """Compare SQLite integer flags stored in either numeric or text form."""
    return value == expected or (isinstance(value, str) and value.strip() == str(expected))


def _team_key(value):
    value = re.sub(r"\s*\(#\d+\)\s*", " ", str(value or ""))
    value = re.sub(r"\s+ML$", "", value.strip(), flags=re.IGNORECASE)
    return " ".join(value.casefold().split())


def _selection_matches_source(row):
    """Reconcile saved selected-side fields where selection_display is absent."""
    try:
        source = json.loads(row["source_row_json"])
    except (TypeError, ValueError):
        return False
    selected_side = str(source.get("selected_side") or "").strip()
    quote_side = str(row["quote_side"] or "").strip()
    if selected_side.casefold() != quote_side.casefold():
        return False
    market = row["cash_market"]
    cash_selection = str(row["cash_selection"] or "").strip()
    scored_selection = str(row["scored_selection"] or "").strip()
    if market in {"Spread", "Moneyline"}:
        if selected_side.casefold() not in {"home", "away"}:
            return False
        team_field = "home_team" if selected_side.casefold() == "home" else "away_team"
        expected_team = _team_key(source.get(team_field))
        if market == "Spread":
            line_pattern = re.compile(r"^(.*?)\s+([+-]?\d+(?:\.\d+)?)$")
            cash_match = line_pattern.fullmatch(cash_selection)
            scored_match = line_pattern.fullmatch(scored_selection)
            if not cash_match or not scored_match:
                return False
            if (_team_key(cash_match.group(1)) != expected_team
                    or _team_key(scored_match.group(1)) != expected_team
                    or not _same_number(cash_match.group(2), row["quoted_line"])
                    or not _same_number(scored_match.group(2), row["quoted_line"])):
                return False
            return True
        return (_team_key(cash_selection) == expected_team
                and _team_key(scored_selection) == expected_team)
    if market == "Total":
        total_pattern = re.compile(r"^(Over|Under)\s+([+-]?\d+(?:\.\d+)?)$", re.IGNORECASE)
        cash_match = total_pattern.fullmatch(cash_selection)
        scored_match = total_pattern.fullmatch(scored_selection)
        return bool(cash_match and scored_match
                    and cash_match.group(1).casefold() == selected_side.casefold()
                    and scored_match.group(1).casefold() == selected_side.casefold()
                    and _same_number(cash_match.group(2), row["quoted_line"])
                    and _same_number(scored_match.group(2), row["quoted_line"]))
    return False


def _score_matches(db):
    """Return only settled singles with a fully verified original prebet score."""
    query = """SELECT 'BASELINE_SETTLED' AS cohort, b.wager_id,
                      b.bovada_reference, b.market AS cash_market,
                      b.selection AS cash_selection, b.odds_american AS cash_odds,
                      b.stake_cents AS cash_stake, b.net_pnl_cents AS cash_pnl,
                      b.placed_at_utc AS placed_utc, b.independent_validation_status,
                      b.saved_score_id, NULL AS ticket_status,
                      NULL AS market_scope, NULL AS is_live, 1 AS legs,
                      e.score_id AS evidence_score_id, e.match_grade, e.score_role,
                      e.market AS evidence_market, e.bet_selection, e.bet_odds,
                      e.scored_selection, e.scored_line, e.scored_odds,
                      e.model_version AS evidence_model_version,
                      e.model_tier AS evidence_tier, e.score_action,
                      e.production_at_quote,
                      s.batch_id, s.model_version, s.model_role, s.market AS score_market,
                      s.selection_display, s.quoted_line, s.quoted_odds, s.tier,
                      s.model_probability, s.expected_value, s.full_kelly,
                      s.adjusted_kelly, s.adjusted_kelly_status, s.production_authorized,
                      s.scored_at_utc, s.quote_captured_utc, s.scored_time_provenance,
                      s.source_file, s.source_sha256, s.quote_id, s.source_row_json,
                      q.quote_status, q.pregame_quote, q.market AS quote_market,
                      q.side AS quote_side, q.line AS quote_line,
                      q.odds_american AS quote_odds, q.quote_captured_utc AS quote_time
                 FROM pnl_baseline_sportsbook_wagers b
                 JOIN pnl_baseline_score_to_wager_evidence_matches e
                   ON e.wager_key = b.wager_id
                 JOIN model_store.model_scores s ON s.score_id = e.score_id
                 LEFT JOIN model_store.quote_observations q ON q.quote_id = s.quote_id
                WHERE b.sport = 'NCAABB' AND b.status = 'Settled'
                  AND e.sport = 'NCAABB'
                  AND e.score_role = 'CHAMPION'
                  AND e.match_grade = 'PREBET_EXACT_CONTRACT_AND_PRICE'
                  AND e.production_at_quote = 1
               UNION ALL
               SELECT 'LATER_SETTLED' AS cohort, o.wager_id,
                      o.bovada_reference, t.market AS cash_market,
                      t.selection AS cash_selection, t.price_american AS cash_odds,
                      t.risk_cents AS cash_stake, t.net_pnl_cents AS cash_pnl,
                      t.placed_utc AS placed_utc,
                      'RAW_TICKET' AS independent_validation_status,
                      NULL AS saved_score_id, t.ticket_status,
                      t.market_scope, t.is_live, t.legs,
                      e.score_id AS evidence_score_id, e.match_grade, e.score_role,
                      e.market AS evidence_market, e.bet_selection, e.bet_odds,
                      e.scored_selection, e.scored_line, e.scored_odds,
                      e.model_version AS evidence_model_version,
                      e.model_tier AS evidence_tier, e.score_action,
                      e.production_at_quote,
                      s.batch_id, s.model_version, s.model_role, s.market AS score_market,
                      s.selection_display, s.quoted_line, s.quoted_odds, s.tier,
                      s.model_probability, s.expected_value, s.full_kelly,
                      s.adjusted_kelly, s.adjusted_kelly_status, s.production_authorized,
                      s.scored_at_utc, s.quote_captured_utc, s.scored_time_provenance,
                      s.source_file, s.source_sha256, s.quote_id, s.source_row_json,
                      q.quote_status, q.pregame_quote, q.market AS quote_market,
                      q.side AS quote_side, q.line AS quote_line,
                      q.odds_american AS quote_odds, q.quote_captured_utc AS quote_time
                 FROM pnl_baseline_sportsbook_open_wagers o
                 JOIN pnl_baseline_score_to_wager_evidence_matches e
                   ON e.wager_key = o.wager_id
                 JOIN tickets_after_baseline t
                   ON t.bovada_reference = o.bovada_reference
                  AND t.sport = 'NCAABB' AND t.ticket_status = 'SETTLED'
                 JOIN model_store.model_scores s ON s.score_id = e.score_id
                 LEFT JOIN model_store.quote_observations q ON q.quote_id = s.quote_id
                WHERE o.sport = 'NCAABB' AND e.sport = 'NCAABB'
                  AND e.score_role = 'CHAMPION'
                  AND e.match_grade = 'PREBET_EXACT_CONTRACT_AND_PRICE'
                  AND e.production_at_quote = 1"""
    rows = db.execute(query).fetchall()
    matches, excluded = [], defaultdict(int)
    for row in rows:
        if row["ticket_status"] is not None and (
                row["ticket_status"] != "SETTLED" or row["legs"] != 1
                or row["market_scope"] != "MODEL_MARKET" or not _flag_is(row["is_live"], 0)):
            excluded["NOT_A_SETTLED_SINGLE_MODEL_MARKET_TICKET"] += 1
            continue
        if row["scored_time_provenance"] != "RUN_COMPLETION_TIMESTAMP":
            excluded["SCORE_TIME_NOT_A_RUN_COMPLETION_TIMESTAMP"] += 1
            continue
        if row["saved_score_id"] is not None and row["saved_score_id"] != row["evidence_score_id"]:
            raise ValueError("Saved account score ID conflicts with attribution evidence")
        if (row["score_role"] != "CHAMPION"
                or row["model_role"] != "CHAMPION"
                or not _flag_is(row["production_at_quote"], 1)
                or not _flag_is(row["production_authorized"], 1)
                or row["match_grade"] != "PREBET_EXACT_CONTRACT_AND_PRICE"
                or row["score_action"] != "PRODUCTION_QUALIFIED"):
            excluded["SCORE_NOT_PRODUCTION_QUALIFIED"] += 1
            continue
        if (row["evidence_market"] != row["cash_market"]
                or row["score_market"] != row["cash_market"]
                or row["bet_selection"] != row["cash_selection"]
                or not _same_number(row["bet_odds"], row["cash_odds"])
                or not _same_number(row["scored_line"], row["quoted_line"])
                or not _same_number(row["scored_odds"], row["quoted_odds"])
                or not _same_number(row["quoted_odds"], row["cash_odds"])
                or row["evidence_model_version"] != row["model_version"]
                or row["evidence_tier"] != row["tier"]):
            raise ValueError("Exact score evidence conflicts with the settled cash contract")
        if (row["quote_status"] != "OFFERED_PREGAME" or not _flag_is(row["pregame_quote"], 1)
                or row["quote_market"] != row["score_market"]
                or row["quote_side"] is None
                or not _same_number(row["quote_line"], row["quoted_line"])
                or not _same_number(row["quote_odds"], row["quoted_odds"])
                or _utc(row["quote_time"], "quote") != _utc(row["quote_captured_utc"], "score quote")):
            excluded["SOURCE_QUOTE_NOT_VERIFIED_PREGAME"] += 1
            continue
        if not _selection_matches_source(row):
            excluded["SCORE_SELECTION_NOT_RECONCILED_TO_SOURCE"] += 1
            continue
        quote_time = _utc(row["quote_captured_utc"], "quote")
        score_time = _utc(row["scored_at_utc"], "score")
        place_time = _utc(row["placed_utc"], "placement")
        if not (quote_time <= score_time <= place_time):
            excluded["SCORE_OR_QUOTE_AFTER_PLACEMENT"] += 1
            continue
        try:
            segment = json.loads(row["source_row_json"])["full_segment"]
        except (TypeError, ValueError, KeyError):
            segment = None
        if not segment:
            excluded["ORIGINAL_STRUCTURAL_SEGMENT_MISSING"] += 1
            continue
        matches.append({
            "wager_id": row["wager_id"], "score_id": row["evidence_score_id"],
            "model_batch_id": row["batch_id"], "model_version": row["model_version"],
            "tier": row["tier"], "market": row["cash_market"],
            "selection": row["cash_selection"], "line": row["quoted_line"],
            "odds_american": row["cash_odds"], "segment": segment,
            "placed_utc": row["placed_utc"], "quote_utc": row["quote_captured_utc"],
            "scored_utc": row["scored_at_utc"], "quote_id": row["quote_id"],
            "score_source_sha256": row["source_sha256"],
            "stake_cents": _integer(row["cash_stake"], "attributed stake"),
            "pnl_cents": _integer(row["cash_pnl"], "attributed P&L"),
        })
    match_keys = [(r["wager_id"], r["score_id"]) for r in matches]
    if len(match_keys) != len(set(match_keys)):
        raise ValueError("Duplicate settled wager and score attribution")
    segments = defaultdict(lambda: {"bets": 0, "pnl_cents": 0, "risk_cents": 0})
    for row in matches:
        group = segments[(row["model_version"], row["market"], row["segment"])]
        group["bets"] += 1
        group["pnl_cents"] += row["pnl_cents"]
        group["risk_cents"] += row["stake_cents"]
    segment_rows = [dict(model_version=key[0], market=key[1], segment=key[2], **values)
                    for key, values in sorted(segments.items())]
    return matches, segment_rows, excluded, len(rows)


def _require_schema(db):
    if db.execute("PRAGMA user_version").fetchone()[0] != 4:
        raise ValueError("Expected reconciled accounts schema version 4")
    required = {"pnl_baseline_sportsbook_wagers", "tickets_after_baseline",
                "pnl_baseline_pnl_by_sport", "pnl_baseline_pnl_by_sport_market",
                "dq_runs", "latest_passed_run", "export_runs"}
    available = {row[0] for row in db.execute(
        "SELECT name FROM sqlite_master WHERE type IN ('table','view')")}
    missing = required - available
    if missing:
        raise ValueError("Missing reconciled accounts objects: " + ", ".join(sorted(missing)))


def _backup_evidence(manifest_path, source_hash):
    if manifest_path is None:
        return {"status": "NOT_VERIFIED_IN_THIS_RUN"}
    entry = json.loads(Path(manifest_path).read_text(encoding="utf-8"))["databases"]["accounts"]
    if (entry.get("source_sha256_before", "").lower() != source_hash
            or entry.get("source_sha256_after", "").lower() != source_hash
            or entry.get("source_unchanged") is not True
            or entry.get("integrity_check") != ["ok"]
            or entry.get("foreign_key_violations") != 0):
        raise ValueError("Backup manifest does not verify this accounts snapshot")
    backup = Path(manifest_path).resolve().parent / entry["backup"]
    if not backup.is_file() or _sha(backup) != entry["backup_sha256"].lower():
        raise ValueError("Backup checksum mismatch")
    return {"status": "VERIFIED", "manifest_sha256": _sha(Path(manifest_path)),
            "backup_sha256": entry["backup_sha256"].lower()}


def export(source, output, *, expected_sha256=None, backup_manifest=None, expected_stem=None,
           score_database=None, expected_score_sha256=None):
    source, output = Path(source).resolve(), Path(output).resolve()
    score_database = Path(score_database).resolve() if score_database else None
    if not source.is_file():
        raise ValueError("Missing accounts database")
    if score_database and not score_database.is_file():
        raise ValueError("Missing model score database")
    if output.exists():
        raise ValueError("Output path already exists; use a new private directory")
    source_hash = _sha(source)
    if expected_sha256 and source_hash != expected_sha256.lower():
        raise ValueError("Accounts snapshot checksum mismatch")
    backup = _backup_evidence(backup_manifest, source_hash)
    score_hash = _sha(score_database) if score_database else None
    if expected_score_sha256 and score_hash != expected_score_sha256.lower():
        raise ValueError("Model score database checksum mismatch")
    db = sqlite3.connect(source.as_uri() + "?mode=ro", uri=True)
    db.row_factory = sqlite3.Row
    try:
        db.execute("PRAGMA query_only=ON")
        db.execute("BEGIN")
        _require_schema(db)
        if score_database:
            db.execute("ATTACH DATABASE ? AS model_store",
                       (score_database.as_uri() + "?mode=ro",))
            score_schema = {row[0] for row in db.execute(
                "SELECT name FROM model_store.sqlite_master WHERE type IN ('table','view')")}
            if not {"model_scores", "quote_observations"}.issubset(score_schema):
                raise ValueError("Model database lacks saved scores or quote observations")
            if db.execute("PRAGMA model_store.integrity_check").fetchone()[0] != "ok":
                raise ValueError("Model score database integrity check failed")
        if db.execute("PRAGMA integrity_check").fetchone()[0] != "ok":
            raise ValueError("Accounts database integrity check failed")
        dq = db.execute("SELECT run_id,status FROM dq_runs ORDER BY run_id DESC LIMIT 1").fetchone()
        latest = db.execute("SELECT run_id FROM latest_passed_run").fetchone()
        if not dq or dq["status"] != "PASSED" or not latest or latest[0] != dq["run_id"]:
            raise ValueError("Latest accounts reconciliation has not passed")
        capture = db.execute("SELECT stem,unique_ids,finished_at_utc FROM export_runs "
                             "WHERE status='COMPLETE' ORDER BY finished_at_utc DESC LIMIT 1").fetchone()
        if not capture or not capture["finished_at_utc"]:
            raise ValueError("No complete account export")
        if expected_stem and capture["stem"] != expected_stem:
            raise ValueError("Account export cohort is stale or unexpected")
        baseline = [dict(row) for row in db.execute(
            "SELECT wager_id,source_transaction_id,bovada_reference,market,"
            "stake_cents,net_pnl_cents,settled_date_chicago "
            "FROM pnl_baseline_sportsbook_wagers WHERE sport='NCAABB' AND status='Settled' "
            "ORDER BY wager_id")]
        later = [dict(row) for row in db.execute(
            "SELECT bovada_reference,raw_transaction_ids,ticket_status,baseline_status,market,"
            "risk_cents,net_pnl_cents,settled_utc "
            "FROM tickets_after_baseline WHERE sport='NCAABB' ORDER BY bovada_reference")]
        if score_database:
            exact_matches, exact_segments, attribution_excluded, attribution_candidates = _score_matches(db)
        else:
            exact_matches, exact_segments, attribution_excluded, attribution_candidates = [], [], {}, 0
        control = db.execute("SELECT bets,stake_cents,itemized_pnl_cents "
                             "FROM pnl_baseline_pnl_by_sport WHERE sport='NCAABB'").fetchone()
        markets = {row["market"]: row for row in db.execute(
            "SELECT market,bets,stake_cents,itemized_pnl_cents "
            "FROM pnl_baseline_pnl_by_sport_market WHERE sport='NCAABB'")}
        db.execute("ROLLBACK")
    finally:
        db.close()
    if _sha(source) != source_hash:
        raise ValueError("Accounts database changed during export")
    if score_database and _sha(score_database) != score_hash:
        raise ValueError("Model score database changed during export")
    if not baseline or not control:
        raise ValueError("NCAABB baseline missing")
    ids = [row["wager_id"] for row in baseline]
    refs = [row["bovada_reference"] for row in baseline if row["bovada_reference"]]
    missing_refs = [row["source_transaction_id"] for row in baseline
                    if not row["bovada_reference"]]
    if (any(not x for x in ids + refs + missing_refs)
            or len(ids) != len(set(ids)) or len(refs) != len(set(refs))
            or len(missing_refs) != len(set(missing_refs))):
        raise ValueError("Duplicate or missing baseline identity")
    excluded = {"OPEN": 0, "VOID": 0}
    settled = []
    for row in later:
        status = row["ticket_status"]
        if status == "SETTLED":
            settled.append(row)
        elif status in excluded:
            excluded[status] += 1
        else:
            raise ValueError("Unknown later ticket status")
        if row["baseline_status"] not in ("BASELINE_OPEN", "NOT_IN_BASELINE"):
            raise ValueError("Unknown baseline lifecycle")
    later_refs = [row["bovada_reference"] for row in settled]
    if (any(not ref for ref in later_refs) or len(later_refs) != len(set(later_refs))
            or set(later_refs) & set(refs)):
        raise ValueError("Duplicate or overlapping Bovada reference")
    raw_ids = set()
    for row in settled:
        try:
            values = json.loads(row["raw_transaction_ids"])
            if not isinstance(values, list):
                raise ValueError("not a list")
            raw_ids.update(values)
        except (TypeError, ValueError) as exc:
            raise ValueError("Invalid raw transaction identity") from exc
    if raw_ids & set(missing_refs):
        raise ValueError("Baseline transaction overlaps later ticket")
    for row in baseline + settled:
        if row["market"] not in MARKETS:
            raise ValueError("Unknown NCAABB market")
    b_count = len(baseline)
    b_stake = sum(_integer(r["stake_cents"], "baseline stake") for r in baseline)
    b_pnl = sum(_integer(r["net_pnl_cents"], "baseline P&L") for r in baseline)
    if (control["bets"], control["stake_cents"], control["itemized_pnl_cents"]) != (b_count, b_stake, b_pnl):
        raise ValueError("Baseline sport control mismatch")
    for market in set(markets) | {r["market"] for r in baseline}:
        rows = [r for r in baseline if r["market"] == market]
        c = markets.get(market)
        if c is None or (c["bets"], c["stake_cents"], c["itemized_pnl_cents"]) != (
                len(rows), sum(r["stake_cents"] for r in rows), sum(r["net_pnl_cents"] for r in rows)):
            raise ValueError("Baseline market control mismatch")
    if not settled:
        raise ValueError("No later NCAABB settlements")
    ledger = [{"wager_id": "baseline/" + r["wager_id"], "sport": "NCAABB",
               "status": "Settled", "market": r["market"], "stake_cents": r["stake_cents"],
               "net_pnl_cents": r["net_pnl_cents"],
               "settled_date_chicago": r["settled_date_chicago"],
               "identity_basis": "BOVADA_REFERENCE" if r["bovada_reference"] else "SOURCE_TRANSACTION_ID"}
              for r in baseline]
    if any(not r["settled_date_chicago"] for r in ledger):
        raise ValueError("Baseline settlement date missing")
    ledger += [{"wager_id": "later/" + r["bovada_reference"], "sport": "NCAABB",
                "status": "Settled", "market": r["market"], "stake_cents": r["risk_cents"],
                "net_pnl_cents": r["net_pnl_cents"],
                "settled_date_chicago": _chicago_date(r["settled_utc"]),
                "identity_basis": "BOVADA_REFERENCE"} for r in settled]
    by_market = defaultdict(list)
    for row in ledger:
        _integer(row["stake_cents"], "stake")
        _integer(row["net_pnl_cents"], "P&L")
        by_market[row["market"]].append(row)
    cohorts = [{"sport": "NCAABB", "market": m.lower(), "match_basis": "parent",
                "direction": "", "model_or_role": "", "tier": "", "bets": len(rows),
                "pnl_cents": sum(r["net_pnl_cents"] for r in rows),
                "risk_cents": sum(r["stake_cents"] for r in rows)}
               for m, rows in sorted(by_market.items())]
    files = {"ledger.csv": _csv_bytes(LEDGER_FIELDS, ledger),
             "cohorts.csv": _csv_bytes(COHORT_FIELDS, cohorts),
             "exact_segments.csv": _csv_bytes(SEGMENT_FIELDS, exact_segments),
             "exact_matches.csv": _csv_bytes(MATCH_FIELDS, exact_matches)}
    attribution = {
        "status": "PARTIAL_VERIFIED" if exact_matches else (
            "MODEL_SCORE_DATABASE_NOT_PROVIDED" if not score_database else "NO_VERIFIED_MATCHES"),
        "basis": "EXACT_PREBET_PRODUCTION_SCORE_AND_SETTLED_SINGLE_TICKET",
        "score_database_sha256": score_hash,
        "candidate_exact_production_matches": attribution_candidates,
        "verified_settled_wagers": len(exact_matches),
        "verified_segment_groups": len(exact_segments),
        "settled_totals": {
            "risk_cents": sum(r["stake_cents"] for r in exact_matches),
            "pnl_cents": sum(r["pnl_cents"] for r in exact_matches)},
        "excluded": dict(sorted(attribution_excluded.items())),
    }
    settled_through = max(r["settled_date_chicago"] for r in ledger)
    file_hashes = {name: hashlib.sha256(payload).hexdigest() for name, payload in files.items()}
    manifest = {"schema_version": 1, "audit_schema_version": 1,
                "manifest_profile": "NCAABB_OPERATIONAL_CASH_WITH_PROVENANCE",
                "sport": "NCAABB", "source_schema_version": 4,
                "as_of_date": settled_through,
                "covered_markets": sorted(r["market"] for r in cohorts),
                "source_sha256": source_hash, "backup": backup, "dq_run_id": dq["run_id"],
                "export_stem": capture["stem"], "export_finished_utc": capture["finished_at_utc"],
                "export_unique_transactions": capture["unique_ids"],
                "settled_through_chicago": settled_through,
                "attribution_scope": attribution["status"],
                "attribution": attribution,
                "identity_status": "PARTIAL_REFERENCE_COVERAGE" if missing_refs else "REFERENCE_COMPLETE",
                "baseline_without_bovada_reference": len(missing_refs),
                "cohorts": {"baseline_settled": len(baseline), "later_settled": len(settled),
                            "later_baseline_open_settled": sum(
                                r["baseline_status"] == "BASELINE_OPEN" for r in settled)},
                "excluded": excluded, "settled_totals": {
                    "bets": len(ledger),
                    "risk_cents": sum(r["stake_cents"] for r in ledger),
                    "pnl_cents": sum(r["net_pnl_cents"] for r in ledger)},
                "markets": {r["market"]: {"bets": r["bets"], "risk_cents": r["risk_cents"],
                                          "pnl_cents": r["pnl_cents"]} for r in cohorts},
                "sources": {key: {"path": name, "sha256": file_hashes[name]}
                            for key, name in (("ledger", "ledger.csv"),
                                              ("cohorts", "cohorts.csv"),
                                              ("exact_segments", "exact_segments.csv"))},
                "files": file_hashes}
    files["cash_manifest.json"] = (json.dumps(manifest, indent=2, sort_keys=True) + "\n").encode("utf-8")
    output.mkdir(parents=True)
    for name, payload in files.items():
        (output / name).write_bytes(payload)
    return manifest


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--expected-sha256")
    parser.add_argument("--backup-manifest", type=Path)
    parser.add_argument("--expected-stem")
    parser.add_argument("--score-database", type=Path,
                        help="Read-only SQLite database containing original scores and quote observations")
    parser.add_argument("--expected-score-sha256")
    args = parser.parse_args()
    result = export(args.source, args.output, expected_sha256=args.expected_sha256,
                    backup_manifest=args.backup_manifest, expected_stem=args.expected_stem,
                    score_database=args.score_database,
                    expected_score_sha256=args.expected_score_sha256)
    print(json.dumps({"source_sha256": result["source_sha256"],
                      "settled_through_chicago": result["settled_through_chicago"],
                      "identity_status": result["identity_status"],
                      "attribution": result["attribution"],
                      "settled_totals": result["settled_totals"]}, indent=2))


if __name__ == "__main__":
    main()
