"""Reclassify archived NCAAFB cash links using account placement timestamps.

This is a local, privacy-preserving audit output. It never changes source
archives or the frozen score ledger and never treats postbet archives as
model-attribution evidence.
"""

from __future__ import annotations

import csv
import hashlib
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "outputs/NCAAFB_20261205_R13_replay_v9_side_by_side"
OUT = ROOT / "outputs/NCAAFB_20261205_R13_replay_v10_cash_timing_corrected"


def norm(value: object) -> str:
    return " ".join(str(value or "").strip().lower().split())


def contract_key(row: dict) -> tuple:
    line = row.get("line")
    return (
        norm(row.get("market")),
        norm(row.get("matchup_normalized", row.get("matchup"))),
        norm(row.get("selection_normalized", row.get("selection"))),
        None if line in (None, "") else float(line),
        int(row["odds"]) if row.get("odds") not in (None, "") else None,
    )


def read_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def main() -> None:
    score_doc = read_json(SOURCE / "archived_exact_prebet_score_rows.json")
    crosscheck = read_json(SOURCE / "historical_cash_account_db_crosscheck.json")
    score_rows = score_doc["rows"]
    accounts = crosscheck["records"]
    by_key = {}
    for account in accounts:
        key = contract_key(account)
        if key in by_key:
            raise ValueError(f"Ambiguous account contract: {key}")
        by_key[key] = account

    rows = []
    for score in score_rows:
        account = by_key.get(contract_key(score))
        if account is None:
            raise ValueError(f"No account cross-check for {contract_key(score)}")
        temporal_prebet = bool(account["archive_precedes_actual_placement"])
        source_verified = account["account_validation_status"] == "INDEPENDENTLY_VERIFIED"
        if temporal_prebet and source_verified:
            classification = "PREBET_ARCHIVE_AND_INDEPENDENT_ACCOUNT_VERIFIED"
        elif temporal_prebet:
            classification = "PREBET_ARCHIVE_TEMPORAL_MATCH_ACCOUNT_UNVERIFIED"
        else:
            classification = "POSTBET_ARCHIVE_NO_MODEL_ATTRIBUTION"
        rows.append({
            **score,
            "cash_link_match": account["link_match"],
            "cash_amounts_agree": account["cash_agrees"],
            "account_wager_id": account["account_wager_id"],
            "account_placed_utc": account["account_placed_utc"],
            "account_validation_status": account["account_validation_status"],
            "archive_minus_placement_seconds": account["archive_minus_placement_seconds"],
            "cash_attribution_classification": classification,
            "model_attribution_eligible": bool(temporal_prebet and source_verified),
            "model_attribution_missing_reason": (
                None if temporal_prebet and source_verified else
                "ACCOUNT_SOURCE_NOT_INDEPENDENTLY_VERIFIED" if temporal_prebet else
                "ARCHIVE_CREATED_AFTER_WAGER_PLACEMENT"
            ),
            "historical_cash_link_status": "EXACT_CONTRACT_MATCH_CASH_RECONCILED_WITHIN_SOURCE_DATABASE",
        })

    if len(rows) != 36 or len(by_key) != 36:
        raise ValueError(f"Expected 36 unique records; got rows={len(rows)}, accounts={len(by_key)}")
    if sum(not row["cash_amounts_agree"] for row in rows):
        raise ValueError("Cash/result disagreement found")

    prebet = [row for row in rows if row["archive_minus_placement_seconds"] < 0]
    postbet = [row for row in rows if row["archive_minus_placement_seconds"] >= 0]

    def totals(group: list[dict]) -> dict:
        risk = round(sum(float(row["stake_usd"]) for row in group), 2)
        pnl = round(sum(float(row["net_pnl_usd"]) for row in group), 2)
        return {
            "wagers": len(group),
            "risk_usd": risk,
            "actual_cash_pnl_usd": pnl,
            "pnl_per_bet_usd": round(pnl / len(group), 6) if group else None,
        }

    payload = {
        "status": "TIMING_CORRECTED_ARCHIVED_CASH_CROSSCHECK",
        "source_files": {
            "score_rows": "archived_exact_prebet_score_rows.json",
            "score_rows_sha256": hashlib.sha256((SOURCE / "archived_exact_prebet_score_rows.json").read_bytes()).hexdigest(),
            "account_crosscheck": "historical_cash_account_db_crosscheck.json",
            "account_crosscheck_sha256": hashlib.sha256((SOURCE / "historical_cash_account_db_crosscheck.json").read_bytes()).hexdigest(),
        },
        "interpretation": (
            "All 36 contracts and cash amounts match within the available account database. "
            "The account database flags every row NOT_INDEPENDENTLY_VERIFIED. Only two archives "
            "predate placement; these remain temporally matched but cannot be called independently "
            "verified model attribution. The other 34 are postbet archives and are excluded from model attribution."
        ),
        "prebet_temporal_matches": totals(prebet),
        "prebet_model_attribution_verified": totals([r for r in rows if r["model_attribution_eligible"]]),
        "postbet_no_model_attribution": totals(postbet),
        "all_actual_cash_matches": totals(rows),
        "current_dec5_scorecard_cash_join": {"joined_rows": 0, "scored_rows": 50, "reason": "NO_VERIFIED_WAGER_TO_SCORE_JOIN"},
        "records": rows,
    }
    OUT.mkdir(parents=True, exist_ok=True)
    json_path = OUT / "archived_cash_timing_corrected.json"
    csv_path = OUT / "archived_cash_timing_corrected.csv"
    json_path.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    with csv_path.open("w", newline="", encoding="utf-8-sig") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0].keys()), extrasaction="ignore")
        writer.writeheader()
        for row in rows:
            writer.writerow({k: json.dumps(v, ensure_ascii=False) if isinstance(v, (dict, list)) else v for k, v in row.items()})
    print(json.dumps({
        "json": str(json_path),
        "csv": str(csv_path),
        "prebet_temporal": payload["prebet_temporal_matches"],
        "prebet_model_attribution_verified": payload["prebet_model_attribution_verified"],
        "postbet_unattributed": payload["postbet_no_model_attribution"],
        "all_actual_cash_matches": payload["all_actual_cash_matches"],
    }, indent=2))


if __name__ == "__main__":
    main()
