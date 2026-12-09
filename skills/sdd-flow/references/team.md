# Several people or models on one repo (Mode: team)
Read when STATE.md says `Mode: team`, or when a second person or a second tool starts working. The same person using Claude in the morning and Codex in the afternoon, one after the other, is still **solo**: same handle, the second tool reads STATE and continues. Two sessions at the same time = two handles (`tan-claude`, `tan-codex`).

## Turn it on
1. Lead sets `Mode: team` in STATE.md, fills "Areas" (`ORD = tan`, `INV = kho`) and "Who holds what".
2. Each seat creates `.sdd/state/<handle>.md` from the template.
3. Add to `.gitattributes`: `.sdd/decisions.md merge=union` and `.sdd/interactions.md merge=union` (append-only files then merge without conflicts).
4. Existing IDs stay as they are; from now on new IDs carry the writer's AREA.

## Who writes what
| File | Writer | Others |
|---|---|---|
| `STATE.md`, `roadmap.md`, `constitution.md`, `spec_version` | lead only | propose in your state file "Proposals" |
| `spec.md` | the area owner may add REQs of their area with `status: proposed`, and NO spec_version bump; the lead runs F3 with the user, then assigns the REQ to a milestone in roadmap.md, sets `active`, bumps `spec_version` and adds the "Changes" line. A request like "merge both sides" or "assign the REQs" is NOT the F3 approval; if the user cannot be asked now, the REQ stays `proposed`, record Q-xxx in STATE.md "Open questions" and tell the user in the status lines | read |
| `state/<handle>.md` | that handle only | read |
| `milestones/<M>/tasks.md` | only the row you own (claimed by you); append new rows with your AREA | read |
| `decisions.md`, `interactions.md` | append your own block | read |
| `verification.json`, `report.md` | whoever runs Verify, on the integrated branch, once | do not edit |
| `milestones/<M>/logs/<check-id>.txt` | the one who ran the check (unique name, no conflicts) | read |

## The four rules
1. **Claim before work.** Set your handle in the task's Owner column and Status `doing`, commit alone (`chore(sdd): claim TASK-M1-ORD-003 [tan]`), push, then start. One owner per task. If the push is rejected, `git pull --rebase`; if someone claimed it first, pick another task. Check `git fetch` then `git show origin/main:.sdd/milestones/<M>/tasks.md | grep "| doing "` before claiming (the local file may be stale). An own claim commit that was rejected can be undone with `git reset --hard` ONLY if it is unpushed and the tree holds nothing else (else `git revert`). Merging `origin/main` into your branch: merge or rebase, either is fine; the empty "who holds what" table keeps its header row only. A claim with no commit referencing the task for 3 days is stale: ask its owner or the lead; never take it silently.
2. **One branch and one state file per seat.** The only direct pushes to the integration branch (`main`) are claim commits and the lead's merges. Work on `<handle>/<task-id>-<slug>`, push that branch; at session end update only `state/<handle>.md` and push it on your branch. The lead merges branches into main (or opens a PR; fast-forward or `--no-ff`, either is fine); when the lead is also a seat, the lead merges their own branch the same way, after `git pull`. Do not commit caches (`__pycache__`, `node_modules`): create `.gitignore` first. A seat that proposes a REQ may add its task row with Status `blocked: awaiting REQ-xxx`; it starts only after the lead assigns the REQ (then Status todo, claim as usual). Analyze for a seat's task: write the 3-5 lines in the task row Evidence note; the lead owns plan.md.
3. **Close the milestone once.** Only the lead closes (milestones.md); Verify runs after all branches of that milestone are merged.
4. **Start of session:** `git fetch`, read `git log origin/<integration> --oneline -10` for commits you have not seen, then STATE.md and your state file. Another seat's commits that are not in STATE.md are normal here: summarize, do not treat as "outside the process".

## Merge conflicts
| File | Resolve by |
|---|---|
| `state/<handle>.md` | should not happen; the owner's version wins |
| `STATE.md` | lead's version wins; re-derive "Who holds what" from tasks.md claims |
| `tasks.md` | keep both sides' rows; if the same ID exists twice, the one not yet merged renumbers (new counter in its AREA) and every reference is updated (`grep -rn <old-id> .`); a row you do not own: keep the owner's version |
| `spec.md` | keep both REQ blocks; same ID twice = renumber yours like tasks; same REQ edited twice = ask the lead, do not guess |
| `verification.json`, `report.md` | discard both, re-run Verify on the merged code |
| `decisions.md` | union merge; duplicate ID: renumber yours |
Never resolve by deleting someone else's lines, `git reset --hard`, `stash`, or `git add -A` over their changes (stage files by name).
A `proposed` REQ with no milestone is allowed by the lint (it only warns); anything else without a milestone is an error. After any merge run `check_layout.py`; it reports duplicate IDs, tasks `doing` without owner, owner without state file.
