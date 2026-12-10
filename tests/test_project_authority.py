"""Check shared policy references without claiming model certification."""
from pathlib import Path
import re
import unittest

ROOT = Path(__file__).resolve().parents[1]


class ProjectAuthorityTests(unittest.TestCase):
    def test_assistant_authority_links(self):
        for name in ("AGENTS.md", "CLAUDE.md"):
            with self.subTest(entry_point=name):
                content = (ROOT / name).read_text(encoding="utf-8")
                self.assertIn("## Authoritative project settings", content)
                links = re.findall(r"\]\(([^)]+)\)", content)
                self.assertIn("docs/engineering-policy.md", links)
                self.assertTrue((ROOT / "docs/engineering-policy.md").is_file())

    def test_required_workflow_documents_exist(self):
        content = (ROOT / "docs/engineering-policy.md").read_text(encoding="utf-8")
        paths = re.findall(r"`(docs/[^`]+\.md)`", content)
        paths = [path for path in paths if "<sport>" not in path]
        self.assertTrue(paths)
        for path in paths:
            with self.subTest(document=path):
                self.assertTrue((ROOT / path).is_file())


if __name__ == "__main__":
    unittest.main()
