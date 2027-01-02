"""Static trace of recovered-fold labels; no candidate audit or model code execution."""
import ast
import hashlib
import json
from pathlib import Path

PINS = {
    "NBA_V27_1_CURRENT_EXECUTION_MANIFEST.json": "2502c403018b7b8fe9e26909ab8d1086f3e6b8ecd71b0956d32b163e7c968f3b",
    "nba_v27_1_recovery_audit.py": "15639f14fb1c34e4eb4af47fb34997c0f3c3ca0f368dc7a0ee252d03d4fa259c",
}
DECLARED = ("audit_date", "original_fold_id_in_master",
            "original_game_level_prediction_ledger_recovered",
            "original_game_level_selection_ledger_recovered", "production_status")

def trace(directory):
    blobs = {n: (Path(directory) / n).read_bytes() for n in PINS}
    for name, expected in PINS.items():
        if hashlib.sha256(blobs[name]).hexdigest() != expected:
            raise ValueError("Source pin: " + name)
    manifest = json.loads(blobs["NBA_V27_1_CURRENT_EXECUTION_MANIFEST.json"])
    tree = ast.parse(blobs["nba_v27_1_recovery_audit.py"])
    definitions = {target.id: node.value for node in tree.body if isinstance(node, ast.Assign)
                   for target in node.targets if isinstance(target, ast.Name)}
    summary = definitions["summary"]
    declarations = {k.value: v.value for k,v in zip(summary.keys,summary.values)
                    if isinstance(k,ast.Constant) and k.value in DECLARED and isinstance(v,ast.Constant)}
    headers = []
    placeholders = []
    for node in ast.walk(tree):
        if (isinstance(node,ast.Call) and isinstance(node.func,ast.Attribute)
                and node.func.attr == "writerow" and node.args and isinstance(node.args[0],ast.List)):
            elements = node.args[0].elts
            if all(isinstance(x,ast.Constant) and isinstance(x.value,str) for x in elements):
                values = [x.value for x in elements]
                if "Original_Fold_ID" in values:
                    headers.append({"line":node.lineno,"column_index":values.index("Original_Fold_ID")})
            if len(elements)>3 and isinstance(elements[3],ast.Constant) and elements[3].value == "NOT_IN_MASTER":
                placeholders.append({"line":node.lineno,"column_index":3,"value":"NOT_IN_MASTER"})
    if len(headers)!=1 or len(placeholders)!=1 or headers[0]["column_index"]!=placeholders[0]["column_index"]:
        raise ValueError("Fold-label source shape")
    if set(declarations)!=set(DECLARED):
        raise ValueError("Declaration source shape")
    return {
        "classification":"SOURCE_PLACEHOLDER_NOT_ORIGINAL_EXECUTED_MEMBERSHIP",
        "source_pins":[{"name":n,"bytes":len(blobs[n]),"sha256":PINS[n]} for n in PINS],
        "manifest_declarations":{k:manifest[k] for k in ("run_date","release","frozen_authority","walk_forward","required_before_production")},
        "original_fold_header_source":headers[0],"written_fold_placeholder_source":placeholders[0],
        "recovery_script_literal_declarations_not_executed_findings":declarations,
        "candidate_source_code_imported_or_executed":False,
        "generated_population_file_read":False,"original_membership_verified":False,
        "data_rows_read":0,"new_model_evaluations":0,"target_finals_read":0,
        "certified_untouched_pairs":0,
        "limitation":"This traces what pinned source code would write. It does not execute the source, inspect the generated population, prove a historical run occurred, or prove original records are absent elsewhere.",
    }

if __name__ == "__main__":
    import sys
    print(json.dumps(trace(sys.argv[1]),indent=2,sort_keys=True))
