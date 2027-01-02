# Parlay research 04:00 CT checkpoint — December 29, 2026
Research night beginning December 28; opening plan unchanged. Entry 94c290510f3f36c9b7dc6aadbfdfa03a0fee253d; PR31 closed unmerged, PR95 open draft. Entry Research path guard and Verify repository contracts workflows completed successfully (runs 52486441208, 52486441228); neither establishes consolidated research execution.

## E5.1 — full declared source inventory and workspace handoff
Hypothesis: a complete pinned dependency manifest removes repeated source discovery and makes single-workspace execution reproducible. Baseline: 41/260 last top-level, 27/158 last legacy group, previous night 268 cumulatively separate; 19 permanent self-test additions tonight, total 287. No new regression assertions were executed this hour. Direct git ls-remote failed to resolve github.com; scratch directory empty. An initial batched connector request exceeded its tool-call limit; retried in four smaller batches successfully.

Audited parent replay inventory, identity adapter, unified legacy runner, legacy runner/extension and nightly report specifications. Enumerated 24 research script/module files and six Markdown files containing executable synthetic fixtures. All 30 were fetched at the entry commit. Recomputed Git blob SHA-1 from UTF-8 content, using blob header with byte length, in independent JavaScript implementation (standard abc SHA-1 known-answer check passed). 30/30 computed hashes matched returned metadata, 29/29 preexisting embedded source pins matched, remaining adapter pinned by entry metadata. No missing declared source or fingerprint mismatches. This is source verification, not assertion execution or proof of historical empirical custody.

Manifest committed at b9ab211e9d1ebaac000daab80cebeda41b80ec70, scripts/research/parlay/replay_workspace_manifest_20261229.json; readback confirmed 30 distinct paths, 260 core cases plus 8+10+9 self-tests. Manifest's verification field describes the earlier metadata stage; this report records subsequent independent byte checks. No private records, no duplicated source payloads or workflow changes.

### Reproduction on an authorized clone
From the repository checkout containing the manifest and pinned source commit, with Python, Node and OpenSSL installed, use the following to materialize only allowlisted research files. This recipe has not been executed against a full checkout in this environment. A failed command is not a certification; retain actual JSON output and exit codes. Run three self-test commands separately to avoid double counting.
```python
import hashlib, json, pathlib, subprocess, tempfile, sys
manifest = json.loads(pathlib.Path("scripts/research/parlay/replay_workspace_manifest_20261229.json").read_text())
root = pathlib.Path(tempfile.mkdtemp(prefix="parlay-pinned-"))
assert len({f["path"] for f in manifest["files"]}) == len(manifest["files"]) == 30
for f in manifest["files"]:
    p = pathlib.PurePosixPath(f["path"])
    assert not p.is_absolute() and ".." not in p.parts
    assert p.parts[:3] in (("scripts","research","parlay"), ("docs","research","implementations"))
    obj = manifest["source_commit"] + ":" + str(p)
    sha = subprocess.check_output(["git","rev-parse",obj], text=True).strip()
    assert sha == f["blob_sha"]
    raw = subprocess.check_output(["git","cat-file","blob",sha])
    assert hashlib.sha1(b"blob %d\0" % len(raw) + raw).hexdigest() == sha
    target = root / p
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes(raw)
base = root / "scripts/research/parlay"
runs = [("replay_identity_20261229.py",["--root",str(root)]),
        ("replay_inventory_20261228.py",["--self-test"]),
        ("replay_child_status_20261228.py",["--self-test"]),
        ("replay_identity_20261229.py",["--self-test"])]
for name,args in runs:
    result = subprocess.run([sys.executable,"-B",str(base/name),*args],cwd=root,capture_output=True,text=True)
    print(name, args, "exit",result.returncode, result.stdout, result.stderr)
```
Acceptance: one top-level run 260/260, 0 blocked/failed/error, all expected child suite identities, then separate 27/27 self-tests. Ordinary CI success is not equivalent. Reconcile any undeclared dynamic dependencies rather than claiming closure from manifest alone.

## E1/E2/E3/E4
Drive metadata search modified after Dec29 09:00 UTC, names Phase 7/parlay/scoreboard/availability/review: zero returned, not exhaustive. Public Dec29 primary booster and static specials agree on four soccer promotions; static booster endpoint still displays older Dec28 promotions. Sources https://www.bovada.lv/sports/specials/parlay-booster ; https://static.bovada.lv/sports/specials ; https://static.bovada.lv/sports/specials/parlay-booster ; https://www.bovada.lv/sports . Promotions/individual prices/stale pages excluded, no independent standard combined offer receipts admitted. Current carried inventory: 95 candidate games, 204 singles quote sides, 34 forward games (10 strict, 1 supplemental, 7 provisional, 16 pending), 60 strict/6 supplemental/42 provisional settlement sides. Phase6 Joint Analog vs Phase7 Joint Tilt; declared feature cutoff Dec15 16:18 CT, quote capture Dec19 21:41 CT, commitment Dec19 22:48 CT; historical feature availability and quote executability unverified. No new empirical joint scores, dependence estimates, matched-risk measures or actual cash P&L.

## Status and next
Formal completion 7/16 (43.75%). E5.1 declared source retrieval/hash verification complete; local materialization and consolidated execution blocked. E5.2 partial process integration verified, full success path pending. E1/E2 partial, E3 pending eligible observations, E4 blocked authentic combined offers, E5.3 pending consolidated CI. 287 tests inventory unchanged; last integrated 41/260 unchanged. Next: run manifest recipe once in authorized Git checkout or a research-only execution environment; do not repeat isolated replays or add test inventory for its own sake. If unavailable, advance independent empirical provenance work. No production, champions, scoring, sizing, wagering, promotion, or personal data changes.
