---
name: sdd-verify
description: Final phase of SDD. Compares actual behavior with every in-scope requirement, records command evidence, runs the bundled evidence validator and reports VERIFIED, PARTIAL or BLOCKED. Use at the end of a slice or milestone, before claiming work is done, or as a standalone review of whether a project meets its spec.
---
# sdd-verify

1. List in-scope REQs from the spec (`scope: in`; deferred ones `scope: out` with a reason).
2. Run, don't assume: tests, lint, typecheck, build, applicable security/dependency checks; for UI exercise real interactions. For each, save raw output to `.sdd/logs/<T-id>.txt` (redact secrets) and add a check to `verification.json` (template: `../sdd-flow/assets/templates/verification.json`): exact command, exit_code (int; null if NOT_RUN), run_at, evidence = that log path. Statuses: PASS (exit 0), FAIL (non-zero exit), NOT_RUN (reason in evidence, exit_code null). A mocked provider test never proves a live integration: mark live checks NOT_RUN.
3. Record `commit_sha` (git HEAD) and `spec_version`. Evidence older than the last code or spec change is stale: rerun.
4. Validate (read-only script, do not edit it to get a pass):
   `python3 -I <skill-dir>/scripts/verify_evidence.py .sdd/verification.json --spec .sdd/spec.md --root .`
   Exit 0 VERIFIED, 10 PARTIAL, 11 BLOCKED, 2 invalid file. The script checks structure, that log files exist, and that all spec REQs are listed; it cannot prove the commands really ran, so also read the logs yourself.
5. Write `.sdd/report.md` (regenerated): verdict, requirement-to-check table, commands and results, assumptions, risks, blockers, run instructions, deployment status (never imply a deploy without evidence), next steps. Never equate local tests with production readiness.
6. Report in the user's language; non-technical users get Works / Works partly / Stuck (see `../sdd-flow/references/plain-language.md`). Update STATE.md.
