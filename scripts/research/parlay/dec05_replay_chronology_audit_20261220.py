"""Read-only, aggregate-only chronology diagnostic for a locally supplied Dec 5 replay supplement.
No source rows, prices, account data or paths are emitted. Retrospective replay is
not independently frozen evidence. Python standard library; no archive extraction.
"""
import collections
import csv
import datetime as dt
import hashlib
import io
import json
import sys
import zipfile

def audit(path):
    with zipfile.ZipFile(path) as z:
        entries = z.infolist()
        if len(entries) > 1000 or sum(x.file_size for x in entries) > 100_000_000:
            raise ValueError("archive exceeds diagnostic bounds")
        names = [x.filename for x in entries]
        if len(set(names)) != len(names):
            raise ValueError("duplicate member")
        manifest = json.loads(z.read("SHA256.json"))
        if set(manifest) != set(names) - {"SHA256.json"}:
            raise ValueError("manifest coverage mismatch")
        if any(hashlib.sha256(z.read(k)).hexdigest() != v for k, v in manifest.items()):
            raise ValueError("manifest hash mismatch")
        if z.testzip() is not None:
            raise ValueError("CRC failure")
        def rows(name):
            return list(csv.DictReader(io.StringIO(z.read(name).decode("utf-8-sig"))))
        pred = rows("dec05/replay/replayed_v5pred.csv")
        ref = rows("dec05/replay/source_reference.csv")
        opp = rows("dec05/replay/replayed_v5opp.csv")
        v4 = rows("dec05/replay/replayed_v4.csv")
        c = collections.Counter()
        lag = []
        for row in pred:
            c["missing_quote"] += not bool(row["quote_timestamp_utc"])
            c["pregame_label"] += row["settlement_status"] == "Pregame frozen"
            if not row["start_time_utc"]:
                c["missing_tip"] += 1
                continue
            tip, score, cutoff = (dt.datetime.fromisoformat(row[k]) for k in (
                "start_time_utc", "scored_timestamp_utc", "data_cutoff_timestamp_utc"))
            c["score_at_or_after_tip"] += score >= tip
            c["cutoff_at_or_after_tip"] += cutoff >= tip
            lag.append((score-tip).total_seconds()/3600)
        return {
            "manifest_verified": len(manifest),
            "v5_prediction_rows": len(pred),
            "v5_opportunity_rows": len(opp),
            "v4_prediction_rows": len(v4),
            "games": len({r["game_id"] for r in pred}),
            "prediction_keys": len({(r["game_id"], r["market"]) for r in pred}),
            "opportunity_keys": len({(r["game_id"], r["market"], r["side"]) for r in opp}),
            "reference_game_overlap": len({r["game_id"] for r in pred} & {r["game_id"] for r in ref}),
            "reference_missing_external_event_id": sum(not r["espn_game_id"] for r in ref),
            "v4_quote_unverified": sum(r["pricing_status"] == "Quote time unverified" for r in v4),
            "chronology": dict(c),
            "score_lag_hours": {"min": min(lag), "max": max(lag), "mean": sum(lag)/len(lag)} if lag else None,
            "classification": "retrospective_replay_only"
        }

if __name__ == "__main__":
    print(json.dumps(audit(sys.argv[1]), indent=2, sort_keys=True))
