"""`python -m gambling nfl <tool> ...`: one entry point for the standalone NFL tools.

Each tool forwards its arguments unchanged to the existing module entry point
(``python -m gambling.betsheets.nfl.<module>`` keeps working). Nothing here selects a
scorer, changes a release role, writes a database or grants wagering authority. The
pipeline commands (`daily NFL`, `morning NFL`, `nfl-schedule`) are separate and unchanged.
"""
from __future__ import annotations

import importlib
import inspect
import runpy
import sys

# tool name -> (module, one-line help). Modules are under gambling.betsheets.nfl unless dotted.
TOOLS: dict[str, tuple[str, str]] = {
    "authority-replay": ("authority_v1_runner", "Replay the pinned NFL Authority V1 archived contract (no database, no network)"),
    "external-replay": ("external_v1", "Explicit external capture replay with pinned V1 (no live authorization)"),
    "manual-run": ("manual_run", "Manual-paste NFL V1 orchestration (research and audit only)"),
    "preflight": ("operational_preflight", "Audit-only preflight of a pasted board (never scores)"),
    "nfelo-ingest": ("nfelo_ingest", "Optional native nfelo ingestion (independent of the frozen scorer)"),
    "archive": ("scoring_archive", "Content-addressed archive of completed NFL runs"),
    "refresh": ("refresh", "Refresh history/reference from explicit reviewed weekly observations"),
    "attribution": ("wager_attribution", "Explicit wager attribution audit (no database writes)"),
    "cash-reference": ("cash_reference", "Read-only adapter for the Bovada settlement export"),
    "phase-y-export": ("recovered_phase_y_export", "Portable exporter for recovered Phase Y research evidence"),
    "feature-cutoff": ("gambling.models.nfl.nfl_feature_cutoff", "Schedule-cutoff audit for recovered NFL features (research only)"),
}


def _module_name(module: str) -> str:
    return module if "." in module else f"gambling.betsheets.nfl.{module}"


def run(tool: str, argv: list[str]) -> int:
    """Run the tool's module as `python -m gambling nfl <tool> ARGV...` and return its exit code."""
    module_name = _module_name(TOOLS[tool][0])
    saved = sys.argv
    sys.argv = [f"python -m gambling nfl {tool}", *argv]
    try:
        module = importlib.import_module(module_name)
        main = getattr(module, "main", None)
        if callable(main):
            takes_argv = bool(inspect.signature(main).parameters)
            result = main(argv) if takes_argv else main()  # else it reads sys.argv
        else:  # script-style module: its work sits under `if __name__ == "__main__"`
            sys.modules.pop(module_name, None)  # run it fresh, without runpy's re-execution warning
            runpy.run_module(module_name, run_name="__main__", alter_sys=False)
            result = 0
    except SystemExit as exc:
        code = exc.code
        return code if isinstance(code, int) else (0 if code is None else 1)
    finally:
        sys.argv = saved
    return result if isinstance(result, int) else 0
