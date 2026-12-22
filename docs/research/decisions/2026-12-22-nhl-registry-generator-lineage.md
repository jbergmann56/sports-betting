# Lineage of the similarly named prospective challenger registry

PR #80 base bca444d870f795b3872c108f17540896bbc9712f. Follow the registry builder's input declarations in the private structural package. The code loads the structural model manifest and the segment evidence gate, then constructs six tracks crossed with two challengers. The only separate ZIP referenced by the package README for the original workbook audit is NHL_ANALYSIS_AND_AUDIT_BUNDLE.zip, whose workbook payload was [already checked](2026-12-21-nhl-registry-recheck-workbook-payload.md). The two inputs that determine selected fields and nomination status are present in this package.

Replay those decisions without importing the builder or loading model binaries. All twelve exported rows' ordered schema fields, nomination indicators, frozen status and production-promotion flags reconcile. The 160 gate records have exactly one true nomination: ML_outcome with OffsetLinear, facet champion_cell. The gate's nominated segment text is the same Week 8+ near-equal ratings and strength gap under 0.5 printed in the registry. All eleven other registry combinations have an empty nomination field. The source defines the nominated label literally; its agreement with the evidence gate is a separate check from the boolean nomination. This identifies the origin of the [twelve-row candidate](2026-12-22-nhl-registry-candidate-chronology.md) and closes that builder as a path to the requested historical dispatch rules.

Member SHA-256: builder 8aff094bec673cb9a974cd5ba002b2b3d70b654c828d3553cec02686147407ef; model manifest b9b6a16b8efdfe9fa2d38fe9eef8308b38966adb3cf8786e4f67eef8308065b0; evidence gate 4f7e7965af4201c1b9f1a8df0b4da07cdb608084e4f24fa32abc9bef082d1261; exported registry 51a7152c44982ed2119e8e457994821b9c2b9c3c5950382f68cefe316c65d9c1. No historical holdout scores were computed, no discovery candidates chosen and no model promoted. The original dated v0.1 rules and dispatch remain missing. Search independent dated releases; additional copies of this identified builder or CSV do not resolve the gap.

December 22 dated Drive filename search returned no native NHL export. Eleven pairs remain pending. Verification passed 34 scoped NHL research tests and ten registry audit tests using unittest discovery in scripts/research (test_nhl*.py) and tests (test_nhl*registry*audit.py).

## Reproduction

```python
from pathlib import Path
import csv, json, hashlib, io, zipfile
from collections import Counter
zpath=Path.home()/"Downloads/NHL_SEGMENT_CHAMPION_CHALLENGER_PACKAGE.zip"
def digest(b):return hashlib.sha256(b).hexdigest()
assert digest(zpath.read_bytes())=="cf369649bcd18e23375f5903d1bcb89d38db06e0208b00d4a5539d344913ab96"
with zipfile.ZipFile(zpath) as z:
    names=["nhl_validation/build_prospective_registry.py"]+["outputs/nhl_segments_2025/"+s for s in ("NHL_SEGMENT_MODEL_MANIFEST.json","NHL_SEGMENT_EVIDENCE_GATE.csv","NHL_PROSPECTIVE_CHALLENGER_REGISTRY.csv")]
    code,meta,gate,registry=[z.read(n) for n in names]
def records(b):return list(csv.DictReader(io.StringIO(b.decode("utf-8-sig"))))
manifest=json.loads(meta)
gate_rows=records(gate)
rows=records(registry)
print(Counter(r["nominated"] for r in gate_rows))
positive={(r["track"],r["challenger"]) for r in gate_rows if r["nominated"].lower()=="true"}
assert len(rows)==len({(r["track"],r["challenger"]) for r in rows})==12
for r in rows:
    t=r["track"];key=t,r["challenger"]
    fields=manifest["schemas"][t][manifest["selected_schemas"][t]]
    assert r["selected_structural_fields"].split(" "+chr(8594)+" ")==fields
    expected="Frozen qualified shadow" if key in positive else ("Research only "+chr(8212)+" price validation blocked" if t.endswith("_price") else "Diagnostic challenger "+chr(8212)+" no frozen nomination")
    assert r["frozen_status"]==expected
    assert bool(r["frozen_nominated_cell"])==(key in positive)
    assert r["production_promotion"]=="False"
print(len(gate_rows),positive)
print([(r['facet'],r['segment']) for r in gate_rows if r['nominated'].lower()=='true'])
print(dict(zip(names,map(digest,(code,meta,gate,registry)))))
```
