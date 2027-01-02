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

EXPECTED={
    "forecasts.csv": {
        "bytes": 12640,
        "sha256": "e41920a268de1f6bc1ea0f8bc4f406002e67be82dfef018078b4ac64e121c6fa"
    },
    "forecasts_r3.csv": {
        "bytes": 12220,
        "sha256": "5823166d5f0825ab159bdec3d9f459e9aaf56aa572df1038d759f70eeb40eabc"
    },
    "run_archive.json": {
        "bytes": 7344,
        "sha256": "cd3b731e7d3c97c0d13cfe625977080e721e467c52fde7d2448070b3265dee04"
    }
}
def main():
    from pathlib import Path
    import argparse
    ap=argparse.ArgumentParser();ap.add_argument("--private-dir",required=True)
    root=Path(ap.parse_args().private_dir)
    provider=json.loads((root/"provider.json").read_text())
    blobs={n:(root/n).read_bytes() for n in NAMES}
    result=compare(blobs,EXPECTED,provider)
    def rejects(b,e,p):
        try:compare(b,e,p)
        except ValueError:return True
        return False
    changed=dict(blobs);changed["forecasts.csv"]+=b" "
    badprovider={n:dict(v) for n,v in provider.items()};badprovider["forecasts_r3.csv"]["sha256"]="0"*64
    missing=dict(blobs);del missing["run_archive.json"]
    extra=dict(blobs);extra["extra.csv"]=b"x"
    controls={"changed_actual_forecast_bytes":rejects(changed,EXPECTED,provider),
              "changed_actual_provider_pin":rejects(blobs,EXPECTED,badprovider),
              "missing_actual_index":rejects(missing,EXPECTED,provider),
              "extra_copy":rejects(extra,EXPECTED,provider)}
    if not all(controls.values()):raise AssertionError("negative control accepted")
    result.update(positive_control=True,negative_controls=controls,
                  script_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest())
    print(json.dumps(result,sort_keys=True,indent=2))
if __name__=="__main__":main()
