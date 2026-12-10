"""`python -m gambling nfl <tool>` forwards to the existing standalone NFL tool entry points."""
import contextlib
import importlib
import io
import sys
import unittest
from unittest import mock

from gambling import cli
from gambling.betsheets.nfl import commands
from tests.test_nba_adapter import MODEL_ENV

# feature-cutoff imports numpy at module level; the offline CI job installs only openpyxl
NEEDS_MODEL_ENV = {"feature-cutoff"}


def _tools():
    return [t for t in commands.TOOLS if MODEL_ENV or t not in NEEDS_MODEL_ENV]


class NflCliGroupTests(unittest.TestCase):
    def test_every_tool_module_imports(self):
        for tool in _tools():
            importlib.import_module(commands._module_name(commands.TOOLS[tool][0]))

    def test_eleven_tools_and_no_name_clash_with_pipeline_commands(self):
        self.assertEqual(len(commands.TOOLS), 11)
        for reserved in ("daily", "morning", "nfl-schedule"):
            self.assertNotIn(reserved, commands.TOOLS)

    def test_help_exits_zero_for_every_tool(self):
        for tool in _tools():
            with contextlib.redirect_stdout(io.StringIO()) as out:
                self.assertEqual(cli.main(["nfl", tool, "--help"]), 0, tool)
            self.assertIn(f"python -m gambling nfl {tool}", out.getvalue(), tool)

    def test_arguments_are_forwarded_unchanged_to_a_main_taking_argv(self):
        seen = {}

        def fake_main(argv=None):
            seen["argv"] = argv
            return 3

        with mock.patch("gambling.betsheets.nfl.cash_reference.main", fake_main):
            self.assertEqual(cli.main(["nfl", "cash-reference", "--x", "1", "--flag"]), 3)
        self.assertEqual(seen["argv"], ["--x", "1", "--flag"])

    def test_sys_argv_mains_see_forwarded_arguments(self):
        seen = {}

        def fake_main():
            seen["argv"] = list(sys.argv[1:])
            seen["prog"] = sys.argv[0]

        with mock.patch("gambling.betsheets.nfl.scoring_archive.main", fake_main):
            self.assertEqual(cli.main(["nfl", "archive", "--out", "d"]), 0)
        self.assertEqual(seen["argv"], ["--out", "d"])
        self.assertEqual(seen["prog"], "python -m gambling nfl archive")

    def test_script_style_module_runs_under_main_guard(self):
        # refresh.py and wager_attribution.py have no main(); missing required args is a usage error (exit 2)
        for tool in ("refresh", "attribution"):
            with contextlib.redirect_stderr(io.StringIO()):
                self.assertEqual(cli.main(["nfl", tool]), 2, tool)

    def test_sys_argv_is_restored(self):
        before = list(sys.argv)
        with contextlib.redirect_stdout(io.StringIO()):
            cli.main(["nfl", "preflight", "--help"])
        self.assertEqual(sys.argv, before)

    def test_unknown_tool_is_a_usage_error(self):
        with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit) as ctx:
            cli.main(["nfl", "no-such-tool"])
        self.assertEqual(ctx.exception.code, 2)


if __name__ == "__main__":
    unittest.main()
