# Human Interaction Layer (HIL)

HIL is sdd-flow's own name for every point where the AI needs a human. It is not an industry standard name; it maps onto existing concepts:
- **Human-in-the-loop (HITL):** the agent pauses for a human to approve or supply information.
- **MCP elicitation:** server asks the user via the client; `form` mode (flat schema: string, number, boolean, enum, multi-select enum) or `url` mode (sensitive things, outside the client); response actions `accept` / `decline` / `cancel`. MCP forbids asking passwords, API keys, tokens, payment credentials in form mode.
- **AG-UI interrupt:** a run ends paused; `reason` = `tool_call` | `input_required` | `confirmation`; response `resolved` | `cancelled`; a denial is carried in the payload.
- **Claude Code `AskUserQuestion`:** see the forms file linked from SKILL.md section 4.

## Glossary
| Term | Meaning in sdd-flow |
|---|---|
| Interaction | One request for a human response |
| Form | One round of 1-4 Questions asked together |
| Question | One decision: header (<= 12 chars), text, 2-4 Options |
| Option | Label + one-line description; exactly one is Recommended |
| Gate | A blocking Interaction: no response, no progress |
| Intake | Interaction that collects information (`input_required`) |
| Approval | Interaction that asks for confirmation (`confirmation`) |
| Risk gate | Approval for push, deploy, publish, spend, delete, or anything outside the workspace |
| Response status | `resolved` (chose), `declined` (explicit no), `cancelled` (dismissed) |
| Open question | Could not ask (no form tool, background run): written as Q-xxx in STATE.md |
| Text fallback | Numbered text choices when no form tool exists |
Semantics: `declined` or `cancelled` on a Risk gate = no. On a reversible question: use the Recommended option and log it as an assumption.

## Interaction catalog (form blueprints: the forms file linked from SKILL.md)
| Form | Kind | Phase | Blocks? | Recorded in |
|---|---|---|---|---|
| F1 Tier | Intake | session start | no | STATE |
| F2 Intake interview | Intake | Specify | yes if key info missing | spec Clarifications / Assumptions |
| F3 Spec approval | Approval | Specify | **yes** | spec Changes, STATE |
| F4 Risk gate | Risk gate | Build / Verify | **yes** | decisions.md |
| F5 Blocker decision | Intake / Approval | any | yes | decisions.md, STATE |
| F6 Resume | Approval | Resume | no | STATE |
| F7 Test loosening | Approval | Build | **yes** | report.md, decisions.md |

## Interaction record (T2: append to `.sdd/interactions.md`; T1/T0: record in the file named above)
Template: `assets/templates/interactions.md`. Fields: `id` (I-001, never reused), `form`, `kind` (intake | approval | risk_gate), `phase`, `asked_at`, `questions` (header, text, multi, options), `status` (resolved | declined | cancelled | open), `answer` (verbatim), `recorded_in`, `channel` (AskUserQuestion | other form tool | text-fallback).
Invariants: never store secrets; `open` only with a matching Q-xxx in STATE.md; a Risk gate without an answer counts as no; the log is append-only.
