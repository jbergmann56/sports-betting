"""`python -m gambling nhl <tool>` forwards to the existing NHL module entry points."""
import contextlib
import importlib
import io
import unittest
from unittest import mock

from gambling import cli
from gambling.betsheets.nhl import commands


class NhlCliGroupTests(unittest.TestCase):
    def test_every_tool_module_has_a_main(self):
        for tool, (module, _) in commands.TOOLS.items():
            mod = importlib.import_module(f"gambling.betsheets.nhl.{module}")
            self.assertTrue(callable(getattr(mod, "main", None)), tool)

    def test_help_exits_zero_for_every_tool(self):
        for tool in commands.TOOLS:
            with contextlib.redirect_stdout(io.StringIO()) as out:
                self.assertEqual(cli.main(["nhl", tool, "--help"]), 0, tool)
            self.assertIn(f"python -m gambling nhl {tool}", out.getvalue(), tool)

    def test_arguments_are_forwarded_unchanged(self):
        seen = {}

        def fake_main(argv=None):
            seen["argv"] = argv
            return 3

        with mock.patch("gambling.betsheets.nhl.run_paste.main", fake_main):
            self.assertEqual(cli.main(["nhl", "paste", "--date", "2026-11-28", "--x"]), 3)
        self.assertEqual(seen["argv"], ["--date", "2026-11-28", "--x"])

    def test_sys_argv_mains_see_forwarded_arguments(self):
        import sys
        seen = {}

        def fake_main():
            seen["argv"] = list(sys.argv[1:])

        with mock.patch("gambling.betsheets.nhl.v11_state.main", fake_main):
            self.assertEqual(cli.main(["nhl", "v11-state", "--actor", "me"]), 0)
        self.assertEqual(seen["argv"], ["--actor", "me"])

    def test_missing_required_argument_is_a_usage_error(self):
        with contextlib.redirect_stderr(io.StringIO()):
            self.assertEqual(cli.main(["nhl", "v11-runtime"]), 2)

    def test_unknown_tool_is_rejected(self):
        with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit):
            cli.main(["nhl", "no-such-tool"])

    def test_daily_nhl_scorer_is_unchanged(self):
        # the group is an entry point only; `daily NHL` still runs the frozen Day-0 pipeline
        from gambling.pipeline import nhl as pipeline
        self.assertIs(pipeline.d0, importlib.import_module("gambling.models.nhl.day0_legacy"))


if __name__ == "__main__":
    unittest.main()
