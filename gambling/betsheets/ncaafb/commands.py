"""`python -m gambling ncaafb <tool> ...`: one entry point for the NCAAFB operational tools.

Each tool forwards its arguments unchanged to its module's ``main`` (``python -m
gambling.betsheets.ncaafb.<module>`` keeps working). Nothing here selects a scorer,
changes a release role, writes the database or grants wagering authority.
"""
from __future__ import annotations

import importlib
import inspect
import sys

TOOLS: dict[str, tuple[str, str]] = {
    "chronology": ("chronology", "Provisional season schedule from recorded ESPN observations (R13 schema)"),
    "score": ("score_cli", "Score a pasted Bovada board with the pinned R13 runtime (research only)"),
    "ml": ("ml_rule", "Original W8+ moneyline rule from a board CSV + published-SRS receipt (research only)"),
    "r13": ("r13_bridge", "Verify or run the checksum-pinned R13 archive directly"),
}


def _module_name(module: str) -> str:
    return f"gambling.betsheets.ncaafb.{module}"


def run(tool: str, argv: list[str]) -> int:
    module = importlib.import_module(_module_name(TOOLS[tool][0]))
    saved = sys.argv
    sys.argv = [f"python -m gambling ncaafb {tool}", *argv]
    try:
        takes_argv = bool(inspect.signature(module.main).parameters)
        result = module.main(argv) if takes_argv else module.main()  # r13_bridge.main() reads sys.argv
    except SystemExit as exc:
        code = exc.code
        return code if isinstance(code, int) else (0 if code is None else 1)
    finally:
        sys.argv = saved
    return result if isinstance(result, int) else 0
