# sdd-flow standard (layout v2): terms, tree, names, IDs, traceability, reading budget
This file is normative for every T2 project and the naming of T1. Milestone lifecycle: `references/milestones.md`. More than one person or model: `references/team.md`.

## 1. Terms (one meaning each; use exactly these words in files)
| Term | Meaning |
|---|---|
| tier | T0 fix, T1 feature, T2 product (size of process) |
| mode | `solo` (one person/model at a time) or `team` (several people or models at the same time); only T2 |
| spec | what the product must do: requirements (REQ), non-functional (NFR), assumptions (A), questions (Q) |
| milestone (M) | a demonstrable slice of the product with its own REQ list, tasks, verification and close; `M1`, `M2`... |
| roadmap | `.sdd/roadmap.md`: all milestones, goal, REQ list, "done when", status |
| task (TASK) | one vertical slice of work inside one milestone, with its test written first |
| check (T-) | one command run as evidence (test, lint, build); `T-...-red` = the failing run before the code |
| evidence | the log file of a check + its row in `verification.json` |
| verdict | VERIFIED / PARTIAL / BLOCKED, computed per milestone |
| decision (D) | a choice with reasons, append-only |
| STATE | `.sdd/STATE.md`, the index and entry point (not a diary) |
| handle | short name of a person/agent seat: `[a-z][a-z0-9-]{1,19}` (`tan`, `kho-codex`) |
| area | 2-5 capital letters naming an owned part of the product (`ORD`, `INV`); team mode only |
| lead | the one handle that owns STATE.md, roadmap.md, constitution.md (solo: the user's seat) |
| claim | writing your handle in a task's Owner column and committing it before work starts |
| close | finishing a milestone: Verify, user acceptance, summary, move to `archive/` |

## 2. Tree
```
AGENTS.md                      # entry for all tools, <= 60 lines. CLAUDE.md = one line: @AGENTS.md
.sdd/
  STATE.md                     # index, <= 40 lines. Overwritten, never a log
  constitution.md              # stable rules: commands, stack limits, conventions, done
  roadmap.md                   # milestones (T2 always; <= 80 lines)
  spec.md                      # all REQ/NFR/A/Q, one file until ~300 lines (then see milestones.md)
  plan.md                      # architecture, contracts, security, rollback
  decisions.md                 # D-xxx blocks, append-only
  interactions.md              # HIL record: created at the first recorded form, one yaml block per I-id, append-only
  milestones/<M>/              # ONLY the milestone being built (normally one)
    tasks.md  verification.json  report.md  logs/<check-id>.txt
  state/<handle>.md            # team mode only: one personal file per seat, <= 30 lines
  archive/<M>/                 # closed milestone: summary.md + its tasks, verification.json, report.md, logs/
  features/<slug>/             # T1 only: spec.md + tasks.md (T1 keeps verification.json, logs/, report.md and a <= 15-line STATE.md in .sdd/)
```
T1 STATE.md: `assets/templates/STATE-t1.md`. Solo T2: no `state/`. T1: no roadmap, milestones or state/. T2 always uses `milestones/M1/` even for one milestone (one shape, no later migration).
Legacy v1.2 flat T2 (`.sdd/tasks.md`, `.sdd/verification.json`): still works; migrate when convenient, in ONE separate commit `chore(sdd): migrate to layout v2`: `mkdir -p .sdd/milestones/M1`, `git mv` only the files that exist (tasks.md, verification.json, report.md, logs/) into it, create roadmap.md with all REQ in M1 (set status of finished work), add `Mode`, `Layout: 2`, `Current milestone` to STATE.md. Old IDs (`TASK-001`, `T-001`) stay valid and are never renumbered (the lint only warns about them); new IDs use the new grammar. Legacy milestone with unfinished tasks = status `active`, "Done when" copied from the spec goal; solo `Lead` = `user`; adding an A-xxx assumption does not bump spec_version; a clean worktree at `../<repo>-wt` is allowed. Only fix the row you work on and list other doubtful REQ links in STATE.md "Open questions". A task row that links the wrong REQ: fix the row and note it in decisions.md.

## 3. Naming
- Files and folders: lowercase ASCII kebab-case, no spaces or diacritics. Fixed uppercase names only: `AGENTS.md`, `CLAUDE.md`, `STATE.md`. Milestone folder: `M<number>` (no padding). Feature slug and handle: kebab-case.
- Content may be in the user's language. Keys, field labels, status words, IDs and `GIVEN/WHEN/THEN` stay English so grep works in any language.
- Logs: `<check-id>.txt`, e.g. `logs/T-M1-001.txt`, `logs/T-M1-001-red.txt`.
- Branch (team): `<handle>/<task-id>-<slug>`, e.g. `tan/TASK-M1-ORD-003-create-order`. Solo: any scoped branch.
- Tag at milestone close: `sdd-<M>`, e.g. `sdd-M1` (create locally; ask before pushing).
- Commit: `<type>(<scope>): <subject> [<TASK-id>]` and footer `Refs: <REQ-ids>`; types from Conventional Commits (`feat fix test refactor docs chore`). State-only: `chore(sdd): <what>`. Claim: `chore(sdd): claim <TASK-id> [<handle>]`.

## 4. ID grammar (an ID is a single greppable token; never reused)
`AREA` = `[A-Z][A-Z0-9]{1,4}` and must not look like a milestone (`M1`). `NNN` = 3+ digits.
| Kind | Grammar | Defined in (line starts with it) |
|---|---|---|
| Requirement | `REQ-[AREA-]NNN` | `spec.md`: `### REQ-001 title` |
| Non-functional | `NFR-[AREA-]NNN` | `spec.md` |
| Assumption / Question | `A-[AREA-]NNN` / `Q-[AREA-]NNN` | `spec.md` |
| Task | `TASK-<M>-[AREA-]NNN` (T1: `TASK-NNN`) | table row in `milestones/<M>/tasks.md` |
| Check | `T-<M>-[AREA-]NNN`, red run `...-red`; suite-wide checks `T-<M>-full`, `-lint`, `-typecheck`, `-build`, with an optional `-<handle>` suffix in team mode (T1: `T-NNN`, `T-full`...) | `verification.json` |
| Decision | `D-[AREA-]NNN` | `decisions.md`: `## D-001 date title` |
| Interaction | `I-[AREA-]NNN` | `interactions.md` |
| Milestone | `M<number>` | `roadmap.md`: `## M1 title` |
- A REQ is global and keeps its ID if it moves to another milestone (the roadmap decides the milestone, not the ID). A task belongs to one milestone; moving it = new ID, old row marked `superseded-by`.
- Counters: solo = one counter per kind (per milestone for TASK/T). Team = one counter per kind **and area**; use your own AREA on every new ID, so two seats cannot create the same ID.
- A REQ added by a team seat is written with `status: proposed` (not yet in any milestone) until the lead assigns it (team.md). Removed items stay with `status: removed` or `superseded-by`. T1 IDs are scoped to their feature folder; cite them as `<slug>/REQ-001` outside it.

## 5. Traceability chain: REQ -> task -> test -> evidence -> commit
1. **REQ -> task:** every task row lists its REQs; every active REQ of the open milestone is in some task row.
2. **task -> test:** the row's Test column names the check ID and the test file. The test itself carries the REQ ID as written (comment or title: `# REQ-001`, `it("REQ-001 creates an order")`).
3. **test -> evidence:** `verification.json` check with the same ID; `evidence` = `logs/<check-id>.txt` (path relative to the milestone folder, so `git mv` to archive keeps it valid).
4. **evidence -> commit:** `verification.json` `commit_sha`; each work commit carries `[TASK-id]` and `Refs: REQ-...`.
5. **Search recipes** (run from the repo root):
   - where defined: `grep -rn "^### REQ-ORD-003\|^| TASK-M1-ORD-003 " .sdd`
   - everything about it: `grep -rn "REQ-ORD-003" . --exclude-dir=.git --exclude-dir=node_modules`
   - commits: `git log --oneline --grep="TASK-M1-ORD-003"`
   - what is open: `grep -n "| doing \|| todo " .sdd/milestones/*/tasks.md`; who holds a task: `grep -n "| <handle> |" .sdd/milestones/*/tasks.md`
   - lint the structure: `python3 -I <skill_dir>/scripts/check_layout.py --root .`

## 6. Reading budget (read little, but enough)
Start of session, in this order, stop when you have the next action:
1. `AGENTS.md` (<= 60 lines) and `.sdd/STATE.md` (<= 40 lines).
2. Team: `.sdd/state/<your-handle>.md` (<= 30 lines).
3. `.sdd/constitution.md` (T2) for commands.
4. `.sdd/milestones/<current>/tasks.md` (<= 40 rows). Open only the rows you will touch.
5. The REQ blocks of those tasks by grep (`grep -n -A8 "^### REQ-001" .sdd/spec.md`), not the whole spec. Read `plan.md` or a decision only when a task or REQ names it. Active decisions: `grep -n "status: active" .sdd/decisions.md`.
6. Never read or edit `archive/` unless STATE.md or the user points to it (the only edit ever allowed: Reopen appends one line to `archive/<M>/summary.md`); read its `summary.md` first, and only then a specific file. (Reopening a closed REQ needs only its stub in spec.md and the summary: milestones.md "Reopen".)
Caps (the lint reports them): STATE.md 40 lines, state/<handle>.md 30, tasks.md 40 rows, roadmap.md 80, AGENTS.md 60. Over a cap = compress or split (milestones.md section "Compress"), never raise the cap.
Spec changes: bump `spec_version`, add one line under "Changes" (date, REQ, reason, affected tasks/tests), re-run Analyze. Keep `.sdd/` out of public commits if it holds business-sensitive content; ask the user.
