# Milestones: split, run, close, compress (T2)
Read when you create the roadmap, open a milestone, close one, or a file passes its cap. Terms and caps: the layout file (linked from SKILL.md 2b).

## Split (at Specify, after the user approved the spec)
- A milestone is a slice the user can see working and accept. Size: <= ~25 tasks (tasks.md cap is 40 rows) and about 1-3 weeks. Bigger = split it; never add sub-levels.
- M1 is the thinnest end-to-end path that proves the product. Order the rest by value and dependency. Only the open milestone gets tasks; later ones keep goal + REQ list + "done when" (rolling plan).
- Every active REQ belongs to exactly one milestone. REQs you will not do now go to a milestone named `Later` with status `planned`, or are marked `scope: out` with a reason at Verify. A new REQ added mid-project goes to the open milestone only after F3 approval, otherwise to a later one (team: proposed by a seat, assigned by the lead after F3).
- "Done when" is observable (what the user can do or see), not "tasks finished".
- Status values: `planned | active | closing | done | dropped`. One `active` milestone at a time in solo mode; team mode may run several only if their REQ sets do not overlap.

## Open a milestone
1. Set it `active` in roadmap.md, STATE.md "Current milestone".
2. Create `milestones/<M>/tasks.md` from the template, vertical slices for its REQs only, then run Analyze for this milestone (phases/build.md). Plan changes for it go in plan.md + decisions.md.

## Close a milestone (in this order)
1. Verify the milestone: `python3 -I <skill_dir>/scripts/verify_evidence.py .sdd/milestones/<M>/verification.json --root . --milestone <M>`. The last milestone also runs the full test suite as a check (regression of everything).
2. Verdict must be VERIFIED, or PARTIAL/BLOCKED items are consciously moved: unfinished REQ -> next milestone (roadmap line moved, `scope: out` in this evidence with reason "moved to M2").
3. Ask the user to accept it (form F3, "Nghiệm thu <M>?"). Record the answer in interactions.md or the report. No acceptance = stay `closing`.
4. Write `summary.md` from the template (<= 10 lines) and `git mv .sdd/milestones/<M> .sdd/archive/<M>`; the summary goes in `archive/<M>/summary.md`.
5. Roadmap: status `done`, add the commit range with real shas (never the word HEAD) or the tag. Tag locally: `git tag sdd-<M>` on the last commit of the milestone, after the final `.sdd` commit, never `-f` (ask before pushing).
6. Spec: leave the REQ headings, set `status: done (<M>)`. If spec.md is > ~300 lines, move the full body of done REQs to `archive/<M>/spec-<M>.md` and keep one stub line per REQ: `### REQ-001 title (status: done, <M>, details: archive/M1/spec-M1.md)`. Stubs keep the ID greppable.
7. Decisions: move `superseded` blocks to `archive/<M>/decisions-superseded.md`; keep `active` ones in decisions.md.
8. STATE.md: Current milestone = next one (or `none`), Last verified commit, Next action = open the next milestone. Run `check_layout.py`.

## Reopen a REQ of a closed milestone (the user changes behavior that was VERIFIED)
Archive is never edited. Keep the REQ id; get F3 approval of the new behavior; bump `spec_version`, add a line under "Changes" (date, REQ, reason). Put the REQ (status `active`, note `reopened from M1`) in the open milestone's line of roadmap.md and remove it from the closed milestone's REQ line only by adding "Reopened: REQ-002 -> M2 (spec v3)" under that milestone (so history stays true). Create new tasks and checks in the open milestone (new IDs); the old checks stay in the archive as history and are not rerun. Run Analyze for the open milestone. Add one line to `archive/<M>/summary.md`: `Reopened REQ-002 in M2 (spec v3)`. Read only the REQ stub and summary.md of the closed milestone, never its tasks, logs or verification.json.

## Compress (when a file passes its cap)
| File | When | What to do | Reread later? |
|---|---|---|---|
| STATE.md > 40 lines | any time | it is an index: move detail to the owner's state file or the task row; keep only pointers, the cap is a signal you stored history in it | no |
| tasks.md > 40 rows | mid-milestone | split the milestone (new `M<n+1>` with the remaining REQs); do not archive rows of an open milestone except `done` rows older than the last 10: move them to `milestones/<M>/tasks-done.md` ("last 10" = the 10 most recently finished rows; kept for audit, not read) | only to audit |
| decisions.md > ~30 active | any time | move superseded to `archive/decisions-superseded.md` (project level; at close, a milestone's own go to `archive/<M>/`); merge related active ones only by adding a new decision that supersedes them | by grep |
| verification.json > ~100 checks | at close | it is closed with its milestone; never carry checks to the next one | audit only |
| spec.md > ~300 lines | at close; or when the milestone is open and nothing is done yet | stub done REQs (step 6); if nothing is done yet the milestone is too big: split it (rule below) | by grep of the ID |
| "Last sessions" lists | every session | keep 3 lines; older lines are deleted (git history keeps them) | no |
Rule of thumb for a summary: facts the next milestone needs (contracts, data shape, decisions D-ids, known debt, how to run), not a story. Never delete: IDs, evidence of closed milestones, decisions.

STATE.md detail that must survive (e.g. a blocker) goes in the task row or `decisions.md`, then the line is deleted from STATE. "Done" for a REQ means its task rows are done; evidence only matters at Verify.
**Oversized open milestone** (> 25 tasks or > 20 REQ, or STATE/tasks/spec keep passing caps): after compressing, propose a split with F3: done REQs stay in the current milestone and it closes at its next Verify; the unfinished REQs move to `M<n+1>` in roadmap.md (REQ ids unchanged); the user approves before you move anything. If the milestone cannot close (tasks still todo, no evidence), say so and do not invent evidence.
