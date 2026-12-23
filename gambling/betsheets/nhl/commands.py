"""`python -m gambling nhl <tool> ...`: one entry point for the NHL V11 research tools.

Each tool forwards its arguments unchanged to the existing module entry point
(``python -m gambling.betsheets.nhl.<module>`` keeps working). Nothing here
selects a scorer, changes a release role or grants wagering authority. The
`daily NHL` pipeline still runs the frozen Day-0 scorer; V11 stays research.
"""
from __future__ import annotations

import importlib
import inspect
import sys

# tool name -> (module, one-line help). Module mains are called with the forwarded argv.
TOOLS: dict[str, tuple[str, str]] = {
    "v11-runtime": ("v11_runtime", "Register, verify or run the pinned V11 research runtime"),
    "v11-bridge": ("v11_bridge", "Verify or inspect the private V11 release archive"),
    "v11-state": ("v11_state", "Immutable NHL chronology/paper checkpoint"),
    "paste": ("run_paste", "Offline V11 pasted-board replay (score + Excel + display view)"),
    "paste-with-history": ("run_with_history", "Historical update, then the pasted-board runner"),
    "daily-update": ("daily_update", "Update historical state before the pasted-board runner"),
    "results-update": ("results_update", "Stage a date range of completed results (V11 importer)"),
    "completed-results": ("completed_results", "Normalize completed-score API evidence"),
    "schedule": ("official_schedule", "Normalize a saved official NHL schedule response"),
    "parse-board": ("pasted_board", "Strict parser for a copied Bovada main-line board"),
    "capture-intake": ("capture_intake", "Adapt a shared Bovada capture into saved-input research"),
    "puckcast": ("puckcast", "Capture and validate PuckCast forecasts"),
    "momentum": ("momentum", "Parse a saved MomentumNHL page into a V11 external spec"),
    "morning": ("morning", "Scheduled V11 run: finals, schedule, baselines, capture, score, record"),
    "delivery": ("delivery", "Retryable Excel delivery from a verified scoring run"),
    "display": ("display_delivery", "Read-only in-chat view of the pinned scoring ledger"),
}


def run(tool: str, argv: list[str]) -> int:
    """Call ``gambling.betsheets.nhl.<module>.main`` with ``argv`` as its command line."""
    module_name, _ = TOOLS[tool]
    module = importlib.import_module(f"gambling.betsheets.nhl.{module_name}")
    saved = sys.argv
    sys.argv = [f"python -m gambling nhl {tool}", *argv]
    try:
        takes_argv = bool(inspect.signature(module.main).parameters)
        result = module.main(argv) if takes_argv else module.main()  # else it reads sys.argv
    except SystemExit as exc:
        code = exc.code
        return code if isinstance(code, int) else (0 if code is None else 1)
    finally:
        sys.argv = saved
    return result if isinstance(result, int) else 0
