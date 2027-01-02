"""Static qualification of two private NBA research scripts; never import or execute them."""
import ast
import hashlib
import json
from pathlib import Path

CONFIG_SHA256 = "df214c5ce427f4d39a86afd2fa301f3498e5eef77617a55e9b9e7b37f8d04771"
SOURCE_PINS = {
    "ablation.py": "a557e9ee04e5e6029438c58162840dc673752b02a66d714847010314ad216e15",
    "reduced.py": "2f8453b4333bc926a7656d027d9ea3903bd21937598c74888c8e8c935b0cc78b",
}

def audit(directory, config_path):
    config_bytes = Path(config_path).read_bytes()
    if hashlib.sha256(config_bytes).hexdigest() != CONFIG_SHA256:
        raise ValueError("Frozen configuration pin")
    models = json.loads(config_bytes)["models"]
    baseline = {
        "LogisticRegression_C": models["moneyline_structural"]["C"],
        "margin_Ridge_alpha": models["spread_structural"]["alpha"],
        "total_Ridge_alpha": models["total_structural"]["alpha"],
    }
    sources = []
    for name, pin in SOURCE_PINS.items():
        raw = (Path(directory) / name).read_bytes()
        if hashlib.sha256(raw).hexdigest() != pin:
            raise ValueError("Candidate source pin: " + name)
        tree = ast.parse(raw)
        constructors = []
        fit_calls = 0
        input_members = []
        for node in ast.walk(tree):
            if not isinstance(node, ast.Call):
                continue
            if isinstance(node.func, ast.Name) and node.func.id in ("LogisticRegression", "Ridge"):
                constructors.append({
                    "constructor": node.func.id,
                    "keywords": {k.arg: ast.literal_eval(k.value) for k in node.keywords},
                })
            if isinstance(node.func, ast.Attribute):
                if node.func.attr == "fit":
                    fit_calls += 1
                if node.func.attr == "endswith" and len(node.args) == 1 and isinstance(node.args[0], ast.Constant):
                    value = node.args[0].value
                    if isinstance(value, str) and value.endswith(".csv"):
                        input_members.append(value)
        logistic = [c for c in constructors if c["constructor"] == "LogisticRegression"]
        ridge = [c for c in constructors if c["constructor"] == "Ridge"]
        if len(logistic) != 1 or len(ridge) != 1 or fit_calls != 1:
            raise ValueError("Unsupported source structure")
        candidate = {"LogisticRegression_C": logistic[0]["keywords"]["C"],
                     "margin_Ridge_alpha": ridge[0]["keywords"]["alpha"],
                     "total_Ridge_alpha": ridge[0]["keywords"]["alpha"]}
        differences = {k: {"candidate": candidate[k], "frozen": baseline[k]}
                       for k in baseline if candidate[k] != baseline[k]}
        sources.append({
            "name": name, "sha256": pin, "bytes": len(raw), "constructors": constructors,
            "input_member_suffixes": sorted(set(input_members)),
            "static_fit_call_sites_not_executions": fit_calls,
            "configuration_differences": differences,
            "classification": "DIFFERENT_RESEARCH_CONFIGURATION_NOT_ORIGINAL_EXECUTION_PROOF",
            "original_execution_verified": False,
        })
    return {
        "status": "STATIC_SOURCE_AUDIT_COMPLETE",
        "frozen_config_sha256": CONFIG_SHA256, "frozen_configuration": baseline,
        "sources": sources, "candidate_source_files": len(sources),
        "original_execution_records_verified": 0,
        "source_code_imported_or_executed": False, "models_fit": 0, "data_rows_read": 0,
        "target_finals_read": 0, "new_model_evaluations": 0, "certified_untouched_pairs": 0,
        "limitation": "Code declarations differ from the frozen configuration. Neither source code nor storage timestamps certify original executed training membership or model-selection chronology.",
    }

if __name__ == "__main__":
    import sys
    print(json.dumps(audit(sys.argv[1], sys.argv[2]), indent=2, sort_keys=True))
