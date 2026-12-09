# sdd-build: Plan, Tasks, Analyze, Build

## Plan (T2; T1 = 5 lines inside spec.md)
Use `assets/templates/plan.md`. Prefer the existing stack and least complexity; compare alternatives only when choosing a new one, record each choice in `decisions.md` (D-xxx). Cover contracts incl. errors, authorization (server-side), input validation, secrets via env vars, failure behavior of dependencies, rollback. Read `references/architecture-security.md` for security and AI-app checks. Production assets (Docker, CI, health endpoints, backups) only if the user or tier T2 calls for them: see `references/delivery.md`.

## Tasks
Use `assets/templates/tasks.md`. Vertical slices (each ends with something runnable), each linked to REQ IDs, with its first test named. Parallelize only independent slices and only if the tool supports it.

## Analyze (hard gate, no code before it passes)
Check: every REQ is testable and has a task and a test; no task without a REQ; no contradiction between spec, plan, tasks; permissions, privacy, accessibility, error paths covered; dependencies compatible. Record gaps in a short `## Analyze` section (3-5 lines: gaps found, fixed or not) at the end of spec.md (T1) or plan.md (T2), fix them, update all affected files together. Critical gap unresolved = stop and ask with a form (blueprint F5). Loosening a test assertion needs form F7. Changing an assertion because the approved spec changed is not loosening: no F7, but list the assertion diff in the report. Changing it only to make a failing test pass is loosening.

## Build (per task)
1. Write the task's test first; run it; confirm it fails for the right reason; log it as a separate check `T-<n>-red` with `"kind": "red"`, status FAIL (`.sdd/logs/`); the GREEN run is check `T-<n>` (ids are unique).
2. Implement the smallest change; run the targeted test until PASS.
3. Run the full suite, lint, typecheck, build from `constitution.md`. Fix root causes; never weaken, delete, or skip tests; any loosened assertion is listed and needs user confirmation.
4. Mocks and unverified external services are labeled as such; real integrations only when authorized.
5. Task done checklist: (a) status in tasks.md = done + evidence path, (b) verification.json check added, (c) STATE.md active task + next action, (d) new/changed REQ: bump spec_version, add a line under "Changes", put the REQ under "## Requirements" (before NFR/Assumptions/Changes).
After 3 attempts without progress on one blocker (same blocker = same failing test or same root cause, even if the fix attempts differ): reassess; if no safe alternative mark blocked, continue independent tasks. If the cause is a defect in a third-party dependency, do not patch around it silently: ask with F5 (pin/upgrade, workaround, or defer the REQ as `scope: out` with a reason). Review the diff for scope creep, secrets, debug bypasses before finishing a slice.
Deliver, as relevant: source, `.env.example` (names only), migrations, lockfile, README with run/test commands.
