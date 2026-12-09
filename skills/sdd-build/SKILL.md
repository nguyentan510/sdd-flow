---
name: sdd-build
description: Middle phases of SDD, from an approved spec to working code. Covers plan, task slicing, analyze gate, and test-first implementation in small verified slices. Use after sdd-specify is approved, when implementing a T1/T2 feature, or when resuming build work from .sdd/tasks.md.
---
# sdd-build: Plan, Tasks, Analyze, Build

## Plan (T2; T1 = 5 lines inside spec.md)
Use `../sdd-flow/assets/templates/plan.md`. Prefer the existing stack and least complexity; compare alternatives only when choosing a new one, record each choice in `decisions.md` (D-xxx). Cover contracts incl. errors, authorization (server-side), input validation, secrets via env vars, failure behavior of dependencies, rollback. Read `references/architecture-security.md` for security and AI-app checks. Production assets (Docker, CI, health endpoints, backups) only if the user or tier T2 calls for them: see `references/delivery.md`.

## Tasks
Use `../sdd-flow/assets/templates/tasks.md`. Vertical slices (each ends with something runnable), each linked to REQ IDs, with its first test named. Parallelize only independent slices and only if the tool supports it.

## Analyze (hard gate, no code before it passes)
Check: every REQ is testable and has a task and a test; no task without a REQ; no contradiction between spec, plan, tasks; permissions, privacy, accessibility, error paths covered; dependencies compatible. Record gaps in the artifact, fix them, update all affected files together. Critical gap unresolved = stop and ask.

## Build (per task)
1. Write the task's test first; run it; confirm it fails for the right reason; log it as a check with status FAIL (`.sdd/logs/`).
2. Implement the smallest change; run the targeted test until PASS.
3. Run the full suite, lint, typecheck, build from `constitution.md`. Fix root causes; never weaken, delete, or skip tests; any loosened assertion is listed and needs user confirmation.
4. Mocks and unverified external services are labeled as such; real integrations only when authorized.
5. Mark the task done with its evidence path; update STATE.md (active task, next action).
After 3 attempts without progress on one blocker: reassess; if no safe alternative mark blocked, continue independent tasks. Review the diff for scope creep, secrets, debug bypasses before finishing a slice.
Deliver, as relevant: source, `.env.example` (names only), migrations, lockfile, README with run/test commands.
