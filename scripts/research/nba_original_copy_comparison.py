"""Compare three original archived copies with pinned DB and provider hashes; no CSV values."""
import base64,hashlib,json,sys
NAMES={"forecasts.csv","forecasts_r3.csv","run_archive.json"}
def compare(blobs,expected,provider):
    if set(blobs)!=NAMES or set(expected)!=NAMES or set(provider)!=NAMES:raise ValueError("exact original copy set")
    out={}
    for name in sorted(NAMES):
        raw=blobs[name];h=hashlib.sha256(raw).hexdigest()
        if not isinstance(raw,bytes) or h!=expected[name]["sha256"] or len(raw)!=expected[name]["bytes"]:raise ValueError("registered original pin")
        if h!=provider[name]["sha256"] or len(raw)!=provider[name]["bytes"]:raise ValueError("provider original pin")
        out[name]=dict(bytes=len(raw),sha256=h,registered_pin_match=True,provider_pin_match=True)
    return dict(copies=out,original_copies_matched=3,original_copy_bytes=sum(len(v) for v in blobs.values()),
        forecast_values_parsed=0,admissions=0,graded_games=0,certified_untouched=0,
        limitation="Byte equivalence only; provider modification times are recorded metadata, not independent pregame archival authenticity or training exclusion.")
def controls():
    b={n:b"fictional" for n in NAMES};h=hashlib.sha256(b"fictional").hexdigest()
    e={n:dict(bytes=9,sha256=h) for n in NAMES};p={n:dict(v) for n,v in e.items()}
    assert compare(b,e,p)["original_copies_matched"]==3
    cases=[]
    c=dict(b);c["forecasts.csv"]=b"Fictional";cases.append((c,e,p))
    q={n:dict(v) for n,v in p.items()};q["forecasts.csv"]["sha256"]="0"*64;cases.append((b,e,q))
    c=dict(b);del c["run_archive.json"];cases.append((c,e,p))
    c=dict(b);c["extra.csv"]=b"x";cases.append((c,e,p))
    for args in cases:
        try:compare(*args)
        except ValueError:pass
        else:raise AssertionError("invalid copy evidence accepted")
    return dict(groups_passed=5,negative_controls=4,fictional=True)
if __name__=="__main__":
    payload=json.load(sys.stdin)
    print(json.dumps(dict(comparison=compare({n:base64.b64decode(v,validate=True) for n,v in payload["blobs"].items()},payload["expected"],payload["provider"]),controls=controls()),sort_keys=True))
