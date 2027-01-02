"""Bounded outcome-blind structural inspection; never admission or untouched certification."""
import base64,csv,hashlib,io,json,math,sys
from collections import Counter
def inspect(payload):
    blobs={k:base64.b64decode(v,validate=True) for k,v in payload["blobs"].items()}
    pins=payload["expected"]
    checks={}
    for k,b in blobs.items():
        checks[k]=dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),pin_match=hashlib.sha256(b).hexdigest()==pins[k])
    if not all(v["pin_match"] for v in checks.values()):raise ValueError("source pin mismatch")
    rows={}
    for k in ("R3","R4","F3","F4","quotes"):
        reader=csv.DictReader(io.StringIO(blobs[k].decode("utf-8-sig")))
        if len(reader.fieldnames)!=len(set(reader.fieldnames)):raise ValueError("duplicate headers")
        rows[k]=list(reader)
        if any(None in r for r in rows[k]):raise ValueError("row width")
    key=lambda r:(r["Date"],r["Away"],r["Home"])
    grouped={}
    for k in ("R3","R4","F3","F4"):
        d={}
        for r in rows[k]:d.setdefault(key(r),[]).append(r)
        grouped[k]=d
    ids=set(grouped["R3"])
    paired=all(set(d)==ids for d in grouped.values())
    out=dict(protocol="NBA_NEW_BUNDLE_STRUCTURE_V1",byte_checks=checks,
        row_counts={k:len(v) for k,v in rows.items()},unique_games=len(ids),paired_identity_sets=paired,
        dates=sorted({x[0] for x in ids}),releases={k:sorted({r["Release"] for r in rows[k]}) for k in ("R3","R4","F3","F4")},
        blank_forecast_results=all(not r["Result"].strip() for k in ("R3","R4") for r in rows[k]),
        pending_forecast_result_rows=sum(r["Result"]=="PENDING" for k in ("R3","R4") for r in rows[k]),
        other_nonblank_result_rows=sum(bool(r["Result"].strip()) and r["Result"]!="PENDING" for k in ("R3","R4") for r in rows[k]),
        feature_columns={k:len([c for c in rows[k][0] if c.startswith("f_")]) for k in ("F3","F4")},
        freeze_times={k:sorted({r["Frozen_UTC"] for r in rows[k]}) for k in ("R3","R4")},
        quote_snapshot_times=sorted({r["snapshot_as_of_utc"] for r in rows["quotes"]}),
        quote_start_times=sorted({r["start_utc"] for r in rows["quotes"]}),
        quote_live_values=sorted({r["live"] for r in rows["quotes"]}),
        quote_physical_values=sorted({r["physical_game"] for r in rows["quotes"]}),
        quote_status_counts=dict(Counter(r["quote_status"] for r in rows["quotes"])),
        quote_event_count=len({r["event_id"] for r in rows["quotes"]}),
        certified_untouched=0,admissions=0,graded_games=0,
        limitation="Byte and structural checks only; no snapshot/source registration/provider/history/features authentication, admission lock, outcomes or model performance.")
    if not paired:raise ValueError("unpaired identities")
    maxdiff=0.;shape=True;b2b=True;finite=True
    for ident in ids:
        for lab,f in (("R3","F3"),("R4","F4")):
            rr=grouped[lab][ident];ff=grouped[f][ident]
            shape &= len(rr)==3 and {r["Market"] for r in rr}=={"Spread","Total","Moneyline"} and len(ff)==1
            if len(ff)!=1:continue
            for col in ("Model_Home_Margin","Predicted_Total","Structural_Home_Win_P"):
                nums=[float(r[col]) for r in ff+rr];finite &= all(math.isfinite(v) for v in nums)
                maxdiff=max(maxdiff,max(nums)-min(nums))
            b2b &= all(float(r["Home_B2B"])==float(ff[0]["f_home_b2b"]) and float(r["Away_B2B"])==float(ff[0]["f_away_b2b"]) for r in rr)
        b2b &= all(grouped["F3"][ident][0][c]==grouped["F4"][ident][0][c] for c in ("f_home_b2b","f_away_b2b"))
    out.update(three_market_one_feature_shape=shape,finite_predictions=finite,
        max_structural_prediction_difference=maxdiff,b2b_consistent=b2b)
    return out
if __name__=="__main__":print(json.dumps(inspect(json.load(sys.stdin)),indent=2,sort_keys=True))
