import pathlib
import re
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
REPO = ROOT.parents[1]


class DocsConsistency(unittest.TestCase):
    def test_versions_match(self):
        skill = (ROOT / "SKILL.md").read_text(encoding="utf-8")
        onefile = (REPO / "editions" / "SKILL-onefile.md").read_text(encoding="utf-8")
        readme = (REPO / "README.md").read_text(encoding="utf-8")
        v = re.search(r"\(v(\d+\.\d+\.\d+)\)", skill).group(1)
        self.assertIn(f"sdd-flow v{v} (single-file", onefile)
        self.assertTrue(readme.startswith(f"# sdd-flow v{v}"))

    def test_response_standard_wired(self):
        skill = (ROOT / "SKILL.md").read_text(encoding="utf-8")
        self.assertIn("references/response.md", skill)
        self.assertTrue((ROOT / "references" / "response.md").is_file())
        self.assertTrue((ROOT / "assets" / "templates" / "subagent-report.md").is_file())
        resp = (ROOT / "references" / "response.md").read_text(encoding="utf-8")
        for label in ("Cần bạn", "Đang ở", "Đã xong", "Tiếp theo", "Lưu ý"):
            self.assertIn(label, resp)
        onefile = (REPO / "editions" / "SKILL-onefile.md").read_text(encoding="utf-8")
        self.assertIn("Response standard (RS)", onefile)

    def test_group_a_rules_present(self):
        resume = (ROOT / "phases" / "resume.md").read_text(encoding="utf-8")
        build = (ROOT / "phases" / "build.md").read_text(encoding="utf-8")
        resp = (ROOT / "references" / "response.md").read_text(encoding="utf-8")
        onefile = (REPO / "editions" / "SKILL-onefile.md").read_text(encoding="utf-8")
        self.assertIn("Baseline check", resume)
        self.assertIn("One task at a time", build)
        self.assertIn("RS-6", resp)
        self.assertIn("Baseline check", onefile)
        self.assertIn("Notification budget", onefile)


if __name__ == "__main__":
    unittest.main()
