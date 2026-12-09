import sys, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import verify_evidence as v


def base():
    return {"requirements": [{"id": "REQ-001", "checks": ["T-1"]}],
            "checks": [{"id": "T-1", "status": "PASS", "command": "x", "exit_code": 0, "evidence": "log"}],
            "critical_blockers": []}


class T(unittest.TestCase):
    def test_verified(self):
        self.assertEqual(v.evaluate(base())[0], "VERIFIED")
    def test_pass_nonzero(self):
        d = base(); d["checks"][0]["exit_code"] = 1
        with self.assertRaises(v.Invalid): v.evaluate(d)
    def test_fail_zero(self):
        d = base(); d["checks"][0].update(status="FAIL", exit_code=0)
        with self.assertRaises(v.Invalid): v.evaluate(d)
    def test_not_run_partial(self):
        d = base(); d["checks"][0].update(status="NOT_RUN", exit_code=None)
        self.assertEqual(v.evaluate(d)[0], "PARTIAL")
    def test_fail_blocked(self):
        d = base(); d["checks"][0].update(status="FAIL", exit_code=2)
        self.assertEqual(v.evaluate(d)[0], "BLOCKED")
    def test_blocker(self):
        d = base(); d["critical_blockers"] = ["x"]
        self.assertEqual(v.evaluate(d)[0], "BLOCKED")
    def test_dup_check(self):
        d = base(); d["checks"].append(dict(d["checks"][0]))
        with self.assertRaises(v.Invalid): v.evaluate(d)
    def test_unknown_link(self):
        d = base(); d["requirements"][0]["checks"] = ["nope"]
        with self.assertRaises(v.Invalid): v.evaluate(d)
    def test_spec_req_omitted(self):
        with self.assertRaises(v.Invalid): v.evaluate(base(), spec_text="REQ-001 REQ-002")
    def test_out_of_scope_needs_reason(self):
        d = base(); d["requirements"].append({"id": "REQ-002", "scope": "out", "checks": []})
        with self.assertRaises(v.Invalid): v.evaluate(d)
        d["requirements"][1]["reason"] = "later"
        self.assertEqual(v.evaluate(d, spec_text="REQ-001 REQ-002")[0], "VERIFIED")
    def test_missing_keys_are_invalid_not_crash(self):
        with self.assertRaises(v.Invalid): v.evaluate({})
        d = base(); del d["checks"][0]["command"]
        with self.assertRaises(v.Invalid): v.evaluate(d)
    def test_missing_evidence_file(self):
        self.assertEqual(v.evaluate(base(), root="/nonexistent-dir")[0], "BLOCKED")
    def test_stale_head(self):
        d = base(); d["commit_sha"] = "a"
        r = v.evaluate(d, head="b")
        self.assertEqual(r[0], "PARTIAL")

    def test_red_check_not_orphan(self):
        d = base(); d["checks"].append({"id": "T-1-red", "kind": "red", "status": "FAIL", "command": "x", "exit_code": 1, "evidence": "log"})
        self.assertEqual(v.evaluate(d)[1], [])
        d["checks"][1].pop("kind")
        r = v.evaluate(d)
        self.assertEqual(r[0], "BLOCKED")  # an unmarked failing check is not ignored
        self.assertTrue(any("linked to no" in n for n in r[1]))
    def test_unlinked_fail_blocks(self):  # Codex P1: failing lint/build must not be VERIFIED
        d = base(); d["checks"].append({"id": "T-lint", "status": "FAIL", "command": "lint", "exit_code": 1, "evidence": "log"})
        self.assertEqual(v.evaluate(d)[0], "BLOCKED")
    def test_unlinked_not_run_partial(self):
        d = base(); d["checks"].append({"id": "T-build", "status": "NOT_RUN", "command": "build", "exit_code": None, "evidence": "why"})
        self.assertEqual(v.evaluate(d)[0], "PARTIAL")
    def test_spec_version_mismatch_is_stale(self):  # Codex P2
        d = base(); d["spec_version"] = 1
        self.assertEqual(v.evaluate(d, spec_text="---\nspec_version: 2\n---\nREQ-001")[0], "PARTIAL")
        self.assertEqual(v.evaluate(d, spec_text="---\nspec_version: 1\n---\nREQ-001")[0], "VERIFIED")
        del d["spec_version"]
        self.assertEqual(v.evaluate(d, spec_text="---\nspec_version: 1\n---\nREQ-001")[0], "PARTIAL")
    def test_cli_from_other_cwd(self):  # Codex P2: script lives in the skill dir, --root is the project
        import subprocess, tempfile, json
        d = Path(tempfile.mkdtemp()); (d / ".sdd/logs").mkdir(parents=True)
        (d / ".sdd/spec.md").write_text("---\nspec_version: 1\n---\nREQ-001"); (d / ".sdd/logs/a.txt").write_text("ok")
        ev = base(); ev["spec_version"] = 1; ev["checks"][0]["evidence"] = ".sdd/logs/a.txt"
        (d / ".sdd/verification.json").write_text(json.dumps(ev))
        r = subprocess.run([sys.executable, "-I", str(Path(v.__file__).resolve()), str(d / ".sdd/verification.json"), "--root", str(d)], cwd="/", capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
    def test_evidence_commit_itself_not_stale(self):
        import subprocess, tempfile, json
        d = Path(tempfile.mkdtemp())
        sh = lambda *a: subprocess.run(a, cwd=d, capture_output=True, text=True, check=True).stdout.strip()
        sh("git", "init", "-q"); sh("git", "config", "user.email", "a@b"); sh("git", "config", "user.name", "a")
        (d / "app.py").write_text("1"); (d / "log").write_text("ok"); sh("git", "add", "-A"); sh("git", "commit", "-qm", "code")
        sha = sh("git", "rev-parse", "HEAD")
        (d / ".sdd").mkdir(); (d / ".sdd/v.json").write_text("{}"); sh("git", "add", "-A"); sh("git", "commit", "-qm", "evidence")
        head = sh("git", "rev-parse", "HEAD"); data = base(); data["commit_sha"] = sha
        self.assertEqual(v.evaluate(data, root=d, head=head)[0], "VERIFIED")
        (d / "app.py").write_text("2"); sh("git", "commit", "-qam", "code2")
        self.assertEqual(v.evaluate(data, root=d, head=sh("git", "rev-parse", "HEAD"))[0], "PARTIAL")
    def test_cli_multiple_specs_requires_spec_flag(self):
        import subprocess, tempfile, json
        d = Path(tempfile.mkdtemp()); (d / ".sdd/logs").mkdir(parents=True)
        for n in ("a", "b"):
            (d / ".sdd/features" / n).mkdir(parents=True)
            (d / ".sdd/features" / n / "spec.md").write_text("---\nspec_version: 1\n---\nREQ-001")
        (d / ".sdd/logs/a.txt").write_text("ok")
        ev = base(); ev["spec_version"] = 1; ev["checks"][0]["evidence"] = ".sdd/logs/a.txt"
        (d / ".sdd/verification.json").write_text(json.dumps(ev))
        cmd = [sys.executable, "-I", str(Path(v.__file__).resolve()), ".sdd/verification.json", "--root", "."]
        r = subprocess.run(cmd, cwd=d, capture_output=True, text=True)
        self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
        self.assertIn("--spec", r.stderr)
        self.assertNotIn("VERIFIED", r.stdout)
        r = subprocess.run(cmd + ["--spec", ".sdd/features/a/spec.md"], cwd=d, capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
    def test_cli_autodetect_t1_spec_and_head(self):
        import subprocess, tempfile, json
        d = Path(tempfile.mkdtemp())
        sh = lambda *a: subprocess.run(a, cwd=d, capture_output=True, text=True, check=True)
        sh("git", "init", "-q"); sh("git", "config", "user.email", "a@b"); sh("git", "config", "user.name", "a")
        (d / ".sdd/features/f").mkdir(parents=True); (d / ".sdd/logs").mkdir()
        (d / ".sdd/features/f/spec.md").write_text("---\nspec_version: 1\n---\nREQ-001")
        (d / ".sdd/logs/T-1.txt").write_text("ok")
        ev = base(); ev["checks"][0]["evidence"] = ".sdd/logs/T-1.txt"; ev["commit_sha"] = "0" * 40; ev["spec_version"] = 1
        (d / ".sdd/verification.json").write_text(json.dumps(ev))
        sh("git", "add", "-A"); sh("git", "commit", "-qm", "x")
        r = subprocess.run([sys.executable, "-I", str(Path(v.__file__)), ".sdd/verification.json", "--root", "."], cwd=d, capture_output=True, text=True)
        self.assertEqual(r.returncode, 10, r.stdout + r.stderr)  # stale: sha differs from HEAD

if __name__ == "__main__":
    unittest.main()
