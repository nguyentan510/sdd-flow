---
name: sdd-resume
description: Resume or hand over an SDD project in a new session, new context window or different AI tool. Reads the project state files, reconciles them with git, and continues from the recorded next action. Use at the start of any session in a repo that has .sdd/, when the user says continue, tiep tuc, or what's next, or before ending a session to write the handoff.
---
# sdd-resume

## Start of session
1. Read `AGENTS.md`, `.sdd/STATE.md`, `.sdd/constitution.md`. Then read only what STATE.md lists (active task, relevant REQs, latest decisions).
2. Reconcile with reality: `git status`, `git log -5`, compare HEAD with "Last verified commit". Uncommitted changes or commits not in STATE.md = someone worked outside the process: summarize them, do not discard.
3. If spec_version in STATE.md differs from spec.md, run Analyze (`sdd-build`) before coding.
4. Tell the user in 3 lines: where we are, what is next, anything blocked. Continue from "Next action" unless the user redirects.

## End of session (or before context runs out)
Overwrite STATE.md (<= 60 lines): phase, active task, next action (one concrete step), blockers, open questions, last verified commit, read-first list; prepend one line to "Last 5 sessions" (done / failed attempts / surprises). Move finished tasks and old evidence to `.sdd/archive/` when tasks.md exceeds ~30 rows. Record any new decision in `decisions.md`.
