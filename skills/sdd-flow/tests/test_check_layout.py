import io, sys, tempfile, unittest
from contextlib import redirect_stdout
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import check_layout as c

TASKS = ("| ID | Slice | REQ | Depends | Owner | Files | Test | Status | Evidence |\n|---|---|---|---|---|---|---|---|---|\n")
SPEC = "### REQ-001 a\n### REQ-002 b\n### REQ-003 c\n"
ROAD = "## M1 x  (status: active)\n- REQ: REQ-001, REQ-002\n## M2 y\n- REQ: REQ-003\n"


def project(state="# STATE\nMode: solo\n", spec=SPEC, road=ROAD, tasks=None, extra=None):
    d = Path(tempfile.mkdtemp())
    s = d / ".sdd"
    (s / "milestones/M1").mkdir(parents=True)
    (s / "STATE.md").write_text(state)
    (s / "spec.md").write_text(spec)
    if road is not None:
        (s / "roadmap.md").write_text(road)
    (s / "milestones/M1/tasks.md").write_text(TASKS + (tasks if tasks is not None else
        "| TASK-M1-001 | a | REQ-001 | - | | f | T-M1-001 | todo | |\n| TASK-M1-002 | b | REQ-002 | - | | f | T-M1-002 | todo | |\n"))
    for rel, txt in (extra or {}).items():
        (s / rel).parent.mkdir(parents=True, exist_ok=True)
        (s / rel).write_text(txt)
    return d


def run(d):
    out = io.StringIO()
    with redirect_stdout(out):
        rc = c.main(["--root", str(d)])
    return rc, out.getvalue()


class T(unittest.TestCase):
    def test_clean(self):
        rc, out = run(project())
        self.assertEqual(rc, 0, out)

    def test_no_sdd(self):
        self.assertEqual(c.main(["--root", tempfile.mkdtemp()]), 2)

    def test_state_cap(self):
        rc, out = run(project(state="x\n" * 41))
        self.assertEqual(rc, 1); self.assertIn("STATE.md has 41", out)

    def test_duplicate_task_id(self):
        rc, out = run(project(tasks="| TASK-M1-001 | a | REQ-001 | - | | f | T | todo | |\n| TASK-M1-001 | b | REQ-002 | - | | f | T | todo | |\n"))
        self.assertEqual(rc, 1); self.assertIn("duplicate id TASK-M1-001", out)

    def test_bad_grammar_and_wrong_milestone(self):
        rc, out = run(project(tasks="| TASK-M2-001 | a | REQ-001 | - | | f | T | todo | |\n| TASK-7 | b | REQ-002 | - | | f | T | todo | |\n"))
        self.assertEqual(rc, 1)
        self.assertIn("does not carry milestone M1", out); self.assertIn("bad TASK id", out)

    def test_req_in_no_milestone_and_in_two(self):
        rc, out = run(project(road="## M1 x\n- REQ: REQ-001, REQ-002\n## M2 y\n- REQ: REQ-002\n"))
        self.assertEqual(rc, 1)
        self.assertIn("REQ-002 is in both M1 and M2", out); self.assertIn("REQ-003 is in spec but in no milestone", out)

    def test_task_unknown_req(self):
        rc, out = run(project(tasks="| TASK-M1-001 | a | REQ-009 | - | | f | T | todo | |\n"))
        self.assertEqual(rc, 1); self.assertIn("unknown REQ-009", out)

    def test_area_ids_ok_and_collision_free(self):
        d = project(spec="### REQ-ORD-001 a\n### REQ-INV-001 b\n", road="## M1 x\n- REQ: REQ-ORD-001, REQ-INV-001\n",
                    tasks="| TASK-M1-ORD-001 | a | REQ-ORD-001 | - | | f | T | todo | |\n| TASK-M1-INV-001 | b | REQ-INV-001 | - | | f | T | todo | |\n")
        rc, out = run(d)
        self.assertEqual(rc, 0, out)

    def test_team_doing_needs_owner_and_state_file(self):
        row = "| TASK-M1-001 | a | REQ-001 | - | %s | f | T | doing | |\n"
        team = "# STATE\nMode: team\n"
        rc, out = run(project(state=team, tasks=row % ""))
        self.assertEqual(rc, 1); self.assertIn("doing without Owner", out)
        rc, out = run(project(state=team, tasks=row % "tan"))
        self.assertEqual(rc, 1); self.assertIn("no state/tan.md", out)
        rc, out = run(project(state=team, tasks=row % "tan", extra={"state/tan.md": "# s\n"}))
        self.assertEqual(rc, 0, out)
        rc, out = run(project(tasks=row % ""))  # solo: no owner needed
        self.assertEqual(rc, 0, out)

    def test_archived_spec_stub_is_not_duplicate(self):
        d = project(extra={"archive/M0/spec-M0.md": "### REQ-001 full body\n"})
        rc, out = run(d)
        self.assertEqual(rc, 0, out)

    def test_t1_features_are_scoped(self):
        d = project(extra={"features/a/tasks.md": TASKS + "| TASK-001 | a | REQ-001 | - | | f | T | todo | |\n",
                           "features/b/tasks.md": TASKS + "| TASK-001 | a | REQ-001 | - | | f | T | todo | |\n"})
        rc, out = run(d)
        self.assertEqual(rc, 0, out)

    def test_legacy_task_ids_warn_not_error(self):
        rc, out = run(project(tasks="| TASK-001 | a | REQ-001 | - | | f | T-001 | todo | |\n| TASK-002 | b | REQ-002 | - | | f | T-002 | todo | |\n"))
        self.assertEqual(rc, 0, out); self.assertIn("legacy task id TASK-001", out)
        rc, out = run(project(tasks="| TASK-M2-001 | a | REQ-001 | - | | f | T | todo | |\n"))  # wrong milestone is still an error
        self.assertEqual(rc, 1)

    def test_proposed_req_is_a_warning_until_assigned(self):
        d = project(spec=SPEC + "### REQ-INV-003 x  (priority: should, status: proposed)\n")
        rc, out = run(d)
        self.assertEqual(rc, 0, out); self.assertIn("REQ-INV-003 is proposed", out)
        rc, out = run(project(spec=SPEC + "### REQ-INV-003 x  (priority: should, status: active)\n"))
        self.assertEqual(rc, 1)

    def test_spec_cap_warns(self):
        rc, out = run(project(spec=SPEC + "filler\n" * 300))
        self.assertEqual(rc, 0, out); self.assertIn("spec.md has", out)

    def test_task_rows_cap_warns(self):
        rows = "".join("| TASK-M1-%03d | a | REQ-001 | - | | f | T | todo | |\n" % i for i in range(1, 43))
        rc, out = run(project(tasks=rows))
        self.assertEqual(rc, 0); self.assertIn("split the milestone", out)


if __name__ == "__main__":
    unittest.main()
