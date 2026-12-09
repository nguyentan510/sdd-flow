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

if __name__ == "__main__":
    unittest.main()
