"""Read-only aggregate audit of Nov 25 capture. No raw rows emitted."""
import argparse, collections, datetime as dt, hashlib, json, pathlib, zipfile

def stamp(s):
    return dt.datetime.fromisoformat(s.replace("Z","+00:00")) if s else None

def audit(path, modified):
    with zipfile.ZipFile(path) as z:
        names=z.namelist()
        assert len(names)==len(set(names)) and z.testzip() is None
        def member(suffix):
            matches=[n for n in names if n.endswith(suffix)]
            assert len(matches)==1
            return z.read(matches[0])
        def load(suffix): return json.loads(member(suffix))
        data=load("_CANONICAL_IMPORT.json")
        events={r["event_id"]:r for r in data["events"]}
        quotes={r["quote_id"]:r for r in data["market_quotes"]}
        scores=data["model_scores"]
        assert len(events)==len(data["events"]) and len(quotes)==len(data["market_quotes"])
        assert len({r["score_id"] for r in scores})==len(scores)
        hashes={r["source_name"]:hashlib.sha256(member("/"+pathlib.PurePath(r["source_name"]).name)).hexdigest() for r in data["source_files"]}
        assert all(hashes[r["source_name"]]==r["file_sha256"] for r in data["source_files"])
        assert all(hashes[r["source_file"]]==r["source_sha256"] for r in scores+list(quotes.values()))
        fields=[("event_id","event_id"),("market","market"),("selection_side","side"),("quoted_line","line"),("quoted_odds","odds_american"),("quote_captured_utc","quote_captured_utc")]
        matched=[r for r in scores if r["quote_id"] in quotes and all(r[a]==quotes[r["quote_id"]][b] for a,b in fields)]
        qualified=[r for r in matched if quotes[r["quote_id"]]["quote_status"]=="OFFERED_PREGAME" and stamp(r["quote_captured_utc"])<=stamp(r["scored_at_utc"])<stamp(events[r["event_id"]]["start_utc"])]
        leads=[(stamp(events[r["event_id"]]["start_utc"])-stamp(modified)).total_seconds()/60 for r in scores]
        starts=[events[r["event_id"]]["start_utc"] for r in scores]
        return {"members":len(names),"archive_sha256":hashlib.sha256(path.read_bytes()).hexdigest(),
                "source_hashes_matched":len(hashes),"events":len(events),"scored_games":len({r["event_id"] for r in scores}),
                "quotes":len(quotes),"quote_status":dict(collections.Counter(r["quote_status"] for r in quotes.values())),
                "scores":len(scores),"model_counts":dict(collections.Counter(r["model_version"] for r in scores)),
                "exact_quote_matches":len(matched),"missing_quote_id":sum(r["quote_id"] is None for r in scores),
                "matched_pregame":len(qualified),"unique_matched_model_quote":len({(r["model_version"],r["quote_id"]) for r in qualified}),
                "internal_pregame":sum(stamp(r["quote_captured_utc"])<=stamp(r["scored_at_utc"])<stamp(events[r["event_id"]]["start_utc"]) for r in scores),
                "storage_pregame":sum(l>0 for l in leads),"storage_lead_minutes":[min(leads),max(leads)],
                "scored_start_range":[min(starts),max(starts)],"explicit_probability_asof":sum(bool(r["model_probability_asof_utc"]) for r in scores),
                "raw_capture_hash_match":hashlib.sha256(member("/bovada_raw.json")).hexdigest()==load("/quote_capture.json")["sha256"],
                "rating_snapshot_hash_match":hashlib.sha256(member("/prior_2026_ratings.csv")).hexdigest()==load("/manifest.json")["rating_snapshot_sha256"],
                "independently_authenticated_predictions":0,"independently_authenticated_combined_offers":0}
if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("archive",type=pathlib.Path)
    p.add_argument("--modified",required=True,help="Provider-reported ISO timestamp; not immutable version proof")
    a=p.parse_args()
    print(json.dumps(audit(a.archive,a.modified),indent=2,sort_keys=True))
