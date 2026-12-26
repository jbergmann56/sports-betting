"""Static guard: every name an NFL check script reads is defined (12/25: verify_saved returned an undefined `pins`).

The daily checks run after each scheduled NFL run on the PC, where a NameError only shows up in the log. Their unit
tests patch verify_saved, so this checks the source instead: each name read inside a function must be an argument, a
name assigned in that function, a module-level name or a builtin.
"""
import ast
import builtins
import unittest
from pathlib import Path

SCRIPTS = ("scripts/verify_nfl_run.py", "scripts/verify_nfl_schedule.py")


def undefined_names(path):
    tree = ast.parse(Path(path).read_text(encoding="utf-8"))
    module = set(dir(builtins)) | {"__file__", "__name__", "__doc__", "__spec__", "__package__"}
    for node in tree.body:
        if isinstance(node, (ast.FunctionDef, ast.ClassDef)):
            module.add(node.name)
        elif isinstance(node, (ast.Import, ast.ImportFrom)):
            module.update((a.asname or a.name).split(".")[0] for a in node.names)
        else:
            module.update(n.id for n in ast.walk(node) if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Store))
    missing = []
    for fn in (n for n in ast.walk(tree) if isinstance(n, (ast.FunctionDef, ast.Lambda))):
        a = fn.args
        local = {x.arg for x in a.args + a.kwonlyargs + a.posonlyargs} | {x.arg for x in (a.vararg, a.kwarg) if x}
        for n in ast.walk(fn):
            if isinstance(n, ast.Name) and isinstance(n.ctx, (ast.Store, ast.Del)):
                local.add(n.id)
            elif isinstance(n, (ast.Import, ast.ImportFrom)):
                local.update((x.asname or x.name).split(".")[0] for x in n.names)
            elif isinstance(n, (ast.FunctionDef, ast.ExceptHandler)) and n is not fn and getattr(n, "name", None):
                local.add(n.name)
            elif isinstance(n, ast.arg):
                local.add(n.arg)
        for n in ast.walk(fn):
            if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Load) and n.id not in local | module:
                missing.append(f"{path}:{n.lineno} {n.id}")
    return missing


class ScriptNames(unittest.TestCase):
    def test_nfl_check_scripts_read_only_defined_names(self):
        for path in SCRIPTS:
            self.assertEqual(undefined_names(path), [], path)

    def test_the_guard_catches_an_undefined_name(self):
        import tempfile
        with tempfile.TemporaryDirectory() as d:
            bad = Path(d) / "bad.py"
            bad.write_text("def f(a):\n    b = a\n    return dict(pins=pins)\n", encoding="utf-8")
            self.assertEqual([x.split(" ")[1] for x in undefined_names(bad)], ["pins"])


if __name__ == "__main__":
    unittest.main()
