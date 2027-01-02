"""Compare model-only backup declarations with provider metadata; no DB authentication."""
import argparse,hashlib,json
from copy import deepcopy
from pathlib import Path
MANIFEST="b2f8ba34886b83df2d23db3628767c2be6ddc5dd93ce2393301686873770e210"
OLD_BYTES=72986524
OLD_SHA="b0dbd76669101a22706f3a4139b0bf006ace9691675789009de43b9c1f37b810"
def require(ok,msg):
    if not ok:raise ValueError(msg)
def compare(model,provider):
    require(model["file"]=="gambling.sqlite.xz" and provider["title"]=="gambling.sqlite.xz","model identity")
    require(model["status"]=="OK","producer status")
    require(type(model["xz_bytes"]) is int and model["xz_bytes"]>0,"size type")
    require(model["xz_bytes"]==int(provider["size"]),"compressed size mismatch")
    require(model["xz_sha256"]==provider["sha256_checksum"],"compressed hash mismatch")
    require(len(model["xz_sha256"])==64,"hash format")
    return {
        "file":model["file"],"compressed_bytes":model["xz_bytes"],
        "provider_and_manifest_sha256":model["xz_sha256"],
        "provider_modified_utc":provider["modified_time"],
        "declared_snapshot_bytes":model["snapshot_bytes"],
        "declared_snapshot_sha256":model["snapshot_sha256"],
        "producer_integrity_check":model["integrity_check"],
        "compressed_bytes_delta":model["xz_bytes"]-OLD_BYTES,
        "compressed_sha_changed":model["xz_sha256"]!=OLD_SHA,
        "metadata_agreement_only":True,"model_downloaded":False,
        "local_model_rehash":False,"restored":False,"source_runs_queried":False,
        "admissions":0,"grades":0,"untouched":0,
    }
def main():
    ap=argparse.ArgumentParser();ap.add_argument("--manifest",required=True);ap.add_argument("--provider",required=True);a=ap.parse_args()
    raw=Path(a.manifest).read_bytes()
    require(hashlib.sha256(raw).hexdigest()==MANIFEST,"backup manifest bytes")
    # Deliberately select only model metadata; never traverse accounts/source path.
    m=json.loads(raw)["files"]["gambling"]
    keys=("status","file","xz_bytes","xz_sha256","snapshot_bytes","snapshot_sha256","integrity_check")
    model={k:m[k] for k in keys};provider=json.loads(Path(a.provider).read_text())
    result=compare(model,provider);controls={}
    cases=[]
    for field,value,label in (
        ("xz_bytes",model["xz_bytes"]+1,"wrong_compressed_size"),
        ("xz_sha256","0"*64,"wrong_compressed_hash"),
        ("file","fictional_non_model.sqlite.xz","non_model_identity"),
        ("status","UNKNOWN","unknown_producer_status")):
        bad=deepcopy(model);bad[field]=value;cases.append((bad,label))
    for bad,label in cases:
        try:compare(bad,provider)
        except ValueError:controls[label]=True
        else:raise AssertionError(label)
    result.update(negative_controls=controls,backup_manifest_bytes=len(raw),
                  backup_manifest_sha256=MANIFEST,model_projection_keys=list(keys),
                  limitation="Provider/producer metadata agreement only; model bytes/restored snapshot/source membership/chronology/execution/availability unverified. Producer integrity_check is a declaration, not a local test.")
    print(json.dumps(result,indent=2))
if __name__=="__main__":main()
