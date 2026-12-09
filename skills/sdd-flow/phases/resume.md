# sdd-resume

## Start of session
1. Read `AGENTS.md`, `.sdd/STATE.md`, `.sdd/constitution.md` (T2 only; for T1 the commands are in AGENTS.md). Then read only what STATE.md lists (active task, relevant REQs, latest decisions).
2. Reconcile with reality: `git status`, `git log -5`, compare HEAD with "Last verified commit". Uncommitted changes or commits not in STATE.md = someone worked outside the process: summarize them, do not discard. Another person's uncommitted changes: work on a new branch, stage and commit only the files you changed by name, never `git add -A`, `reset` or `stash` them away.
3. Commits that only touch `.sdd/` (e.g. the STATE update itself) are not "work outside the process". If STATE.md Phase is Analyze or spec_version in STATE.md differs from spec.md, run Analyze (`phases/build.md`) before coding.
4. Tell the user in 3 lines: where we are, what is next, anything blocked. Before F6, check whether the Next action was already done by the outside commits (compare `git log` with the active task); if spec changed, run Analyze first and say so in the 3 lines. Confirm with form F6 (continue / change direction / review spec first) when a form tool exists, then continue from "Next action". Open questions (Q-xxx) left in STATE.md because no form was available: ask them now.

## End of session (or before context runs out)
Overwrite STATE.md (<= 60 lines): phase, active task, next action (one concrete step), blockers, open questions, last verified commit, read-first list; prepend one line to "Last 5 sessions" (done / failed attempts / surprises). Move finished tasks and old evidence to `.sdd/archive/` when tasks.md exceeds ~30 rows. Record any new decision in `decisions.md`.
