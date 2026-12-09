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

    # ---- layout v2: milestones, area ids, evidence relative to the milestone folder
    def _t2(self, spec_reqs=("REQ-001", "REQ-002"), road=None, ev_reqs=("REQ-001",), evidence="logs/T-M1-001.txt", archived=False):
        import tempfile, json
        d = Path(tempfile.mkdtemp()); s = d / ".sdd"; m = s / "milestones/M1"; (m / "logs").mkdir(parents=True)
        (s / "spec.md").write_text("---\nspec_version: 1\n---\n" + "\n".join("### %s t" % r for r in spec_reqs))
        (s / "roadmap.md").write_text(road or "## M1 a  (status: active)\n- REQ: REQ-001\n## M2 b\n- REQ: REQ-002\n")
        (m / "logs/T-M1-001.txt").write_text("ok")
        ev = {"spec_version": 1, "requirements": [{"id": r, "checks": ["T-M1-001"]} for r in ev_reqs],
              "checks": [{"id": "T-M1-001", "status": "PASS", "command": "x", "exit_code": 0, "evidence": evidence}], "critical_blockers": []}
        (m / "verification.json").write_text(json.dumps(ev))
        if archived:
            (s / "archive").mkdir(); (m).rename(s / "archive/M1")
        return d
    def _run(self, d, *extra, ev=".sdd/milestones/M1/verification.json"):
        import subprocess
        ev = str(Path(d) / ev)
        return subprocess.run([sys.executable, "-I", str(Path(v.__file__).resolve()), ev, "--root", str(d), *extra], cwd="/", capture_output=True, text=True)
    def test_milestone_ignores_other_milestone_reqs(self):
        d = self._t2()
        r = self._run(d)  # whole-spec check: REQ-002 is absent from this evidence
        self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
        r = self._run(d, "--milestone", "M1")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
    def test_milestone_still_requires_its_own_reqs(self):
        d = self._t2(road="## M1 a\n- REQ: REQ-001, REQ-002\n")
        self.assertEqual(self._run(d, "--milestone", "M1").returncode, 2)
    def test_milestone_unknown_or_no_roadmap(self):
        d = self._t2()
        r = self._run(d, "--milestone", "M9")
        self.assertEqual(r.returncode, 2); self.assertIn("M9", r.stderr)
        (d / ".sdd/roadmap.md").unlink()
        self.assertEqual(self._run(d, "--milestone", "M1").returncode, 2)
    def test_evidence_relative_to_milestone_folder_survives_archive(self):
        d = self._t2(archived=True)
        r = self._run(d, "--milestone", "M1", ev=".sdd/archive/M1/verification.json")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
    def test_missing_relative_evidence_still_fails(self):
        d = self._t2(evidence="logs/nope.txt")
        self.assertEqual(self._run(d, "--milestone", "M1").returncode, 11)
    def test_milestone_reqs_parser_and_area_ids(self):
        rd = "## M1 a\n- REQ: REQ-ORD-001, REQ-002\n- Goal: mentions REQ-009 here\n## Later\n- REQ: REQ-005\n"
        self.assertEqual(v.milestone_reqs(rd, "M1"), {"REQ-ORD-001", "REQ-002"})
        self.assertIsNone(v.milestone_reqs(rd, "M2"))
        d = base(); d["requirements"] = [{"id": "REQ-ORD-001", "checks": ["T-1"]}]
        self.assertEqual(v.evaluate(d, spec_text="### REQ-ORD-001 x")[0], "VERIFIED")
        with self.assertRaises(v.Invalid): v.evaluate(d, spec_text="### REQ-ORD-001 x\n### REQ-INV-002 y")
    def test_shipped_template_is_valid(self):
        import json
        t = json.loads((Path(v.__file__).resolve().parents[1] / "assets/templates/verification.json").read_text())
        self.assertEqual(v.evaluate(t, spec_text="### REQ-001 a\n### REQ-002 b")[0], "VERIFIED")
    def test_na_check_does_not_block(self):
        d = base(); d["checks"].append({"id": "T-lint", "kind": "na", "status": "NOT_RUN", "command": "lint: not configured", "exit_code": None, "evidence": "no linter in this project"})
        self.assertEqual(v.evaluate(d)[0], "VERIFIED")
        d["checks"][1].update(status="FAIL", exit_code=1)  # a failing check cannot hide behind kind na
        with self.assertRaises(v.Invalid): v.evaluate(d)
        d["checks"][1].pop("kind")  # without kind na the NOT_RUN unlinked check gives PARTIAL
        d["checks"][1].update(status="NOT_RUN", exit_code=None)
        self.assertEqual(v.evaluate(d)[0], "PARTIAL")
    def test_placeholder_run_at_is_partial(self):
        d = base(); d["checks"][0]["run_at"] = "2026-01-01T00:00:00Z"
        r = v.evaluate(d); self.assertEqual(r[0], "PARTIAL"); self.assertIn("run_at", r[1][0])
        d["checks"][0]["run_at"] = "yesterday"
        self.assertEqual(v.evaluate(d)[0], "PARTIAL")
        d["checks"][0]["run_at"] = "2026-12-09T08:41:07Z"
        self.assertEqual(v.evaluate(d)[0], "VERIFIED")

if __name__ == "__main__":
    unittest.main()
