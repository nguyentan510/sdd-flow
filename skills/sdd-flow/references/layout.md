# Shared layout (all tools read the same files)
```
AGENTS.md                 # tool-neutral entry, <= 60 lines (template in assets/templates/AGENTS.md)
CLAUDE.md                 # one line: @AGENTS.md
.agents/skills/           # skills for Codex, Antigravity
.claude/skills/           # same skills copied for Claude Code
.sdd/
  STATE.md                # <= 60 lines, overwritten each session: phase, active task, next action, blockers, last verified commit, read-first list
  constitution.md         # T2: stable rules: test/lint/build commands, stack limits, conventions, forbidden actions, definition of done
  spec.md                 # T2 product spec (T1: features/<name>/spec.md)
  plan.md                 # T2 architecture, contracts, security, rollback
  tasks.md                # T2 tasks (T1: features/<name>/tasks.md)
  decisions.md            # append-only short ADRs: D-001 date, context, decision, consequence, status (active/superseded-by)
  verification.json       # evidence (see phases/verify.md)
  logs/                   # raw command output referenced by evidence (gitignore if sensitive)
  report.md               # regenerated at verify, never appended
  archive/                # finished tasks, old STATE history, old evidence, summarized
```
ID grammar: REQ-001 requirement, TASK-001 task, T-001 check, D-001 decision. IDs are never reused; a removed requirement is marked `status: removed` or `superseded-by`.
T1 paths: `.sdd/features/<name>/{spec.md,tasks.md}`; everything else of T1 stays in `.sdd/` (STATE.md, verification.json, logs/, report.md). T1 has no constitution.md: put test/lint/build commands in `AGENTS.md`. T2 with no repo yet (order still Specify, Plan, Tasks, Analyze, then Build): create the project folder first and put `.sdd/` inside it (ask where if unclear).
Spec changes: bump `spec_version` in the spec header, add one line to the "Changes" section (date, REQ, reason, affected tasks/tests), then re-run Analyze.
Keep `.sdd/` out of public commits if it contains business-sensitive content; ask the user.
