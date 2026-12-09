# Project instructions for AI coding agents
(Keep this file under 60 lines. Codex and Antigravity read AGENTS.md; Claude Code reads CLAUDE.md which imports this file.)

## What this project is
<2-3 lines: product, users, language of the UI>

## How to start every session
1. Read `.sdd/STATE.md` first (index), your `.sdd/state/<handle>.md` if Mode is team, then `.sdd/constitution.md` (T2; T1 uses Commands below), then only the files STATE.md lists: the current milestone's tasks.md and the REQ blocks of your task (grep). Do not read `.sdd/archive/` unless told.
2. Mọi việc không nhỏ đều dùng skill `sdd-flow` (use the `sdd-flow` skill for any non-trivial work). If your tool has no skills, follow `.agents/skills/sdd-flow/SKILL.md` by reading it.
3. At the end of the session update `.sdd/STATE.md` (solo) or only your `.sdd/state/<handle>.md` (team).
4. Commits: `type(scope): subject [TASK-id]` + footer `Refs: REQ-ids`. Team mode: claim a task in tasks.md and push before starting; branch `<handle>/<task-id>-<slug>`.

## Commands
- Install: `<cmd>`   - Test: `<cmd>`   - Lint: `<cmd>`   - Build: `<cmd>`   - Run: `<cmd>`

## Rules
- Do not push, deploy, publish, spend money, or delete data without asking.
- Never put secrets in files or chat; use environment variables (names listed in `.env.example`).
- Do not weaken or delete tests to make them pass.
- Do not invent results; report what was actually run.
- Ask decisions through the Human Interaction Layer (HIL): structured forms when your tool has one (Claude Code: AskUserQuestion); otherwise numbered text choices. Never ask for secrets.
