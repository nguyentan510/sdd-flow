#!/usr/bin/env python3
"""Validate the structure and consistency of .sdd/verification.json.

Verdict (exit code): 0 VERIFIED, 10 PARTIAL, 11 BLOCKED, 2 invalid input.
It checks reported evidence, NOT that the commands truly ran: read the logs too.
"""
import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

STATUSES = ("PASS", "FAIL", "NOT_RUN")
REQ_RE = re.compile(r"\bREQ-(?:[A-Z][A-Z0-9]{1,4}-)?\d+\b")
MS_RE = re.compile(r"^##\s+(M\d+)\b.*$", re.M)


def milestone_reqs(roadmap_text, ms):
    """REQ ids listed on the `- REQ:` lines of milestone `ms` in roadmap.md; None if the milestone is absent."""
    heads = list(MS_RE.finditer(roadmap_text))
    for h in heads:
        if h.group(1) == ms:
            nxt = re.search(r"^## ", roadmap_text[h.end():], re.M)  # any heading ends the block (also `## Later`)
            end = h.end() + nxt.start() if nxt else len(roadmap_text)
            block = roadmap_text[h.end():end]
            return set(REQ_RE.findall("\n".join(l for l in block.splitlines() if l.lstrip("- ").startswith("REQ:"))))
    return None


class Invalid(Exception):
    pass


def _str(v, what):
    if not isinstance(v, str) or not v.strip():
        raise Invalid(what + ": non-empty string required")
    return v


def changed_outside_sdd(root, old, new):
    """True if files outside .sdd/ changed between commits (or if that cannot be determined)."""
    try:
        r = subprocess.run(["git", "-C", str(root or "."), "diff", "--name-only", old, new],
                           capture_output=True, text=True, timeout=20)
    except (OSError, subprocess.SubprocessError):
        return True
    if r.returncode != 0:
        return True
    return any(f and not f.startswith(".sdd/") for f in r.stdout.splitlines())


def evaluate(data, spec_text=None, root=None, head=None, only_reqs=None, evidence_dir=None):
    """Return (verdict, notes). Raise Invalid on malformed input."""
    if not isinstance(data, dict):
        raise Invalid("top level must be an object")
    for k in ("requirements", "checks", "critical_blockers"):
        if not isinstance(data.get(k), list):
            raise Invalid("missing list: " + k)
    reqs, checks, blockers = data["requirements"], data["checks"], data["critical_blockers"]
    if not checks:
        raise Invalid("checks must not be empty")
    notes = []
    status = {}
    for c in checks:
        if not isinstance(c, dict):
            raise Invalid("check must be an object")
        cid = _str(c.get("id"), "check id")
        if cid in status:
            raise Invalid("duplicate check id: " + cid)
        st = c.get("status")
        if st not in STATUSES:
            raise Invalid("invalid status for " + cid)
        _str(c.get("command"), cid + " command")
        _str(c.get("evidence"), cid + " evidence")
        ec = c.get("exit_code")
        is_int = type(ec) is int
        if st == "PASS" and not (is_int and ec == 0):
            raise Invalid(cid + ": PASS requires exit_code 0")
        if st == "FAIL" and not (is_int and ec != 0):
            raise Invalid(cid + ": FAIL requires a non-zero integer exit_code")
        if st == "NOT_RUN" and ec is not None:
            raise Invalid(cid + ": NOT_RUN requires exit_code null")
        if st != "NOT_RUN" and "run_at" in c:  # absent = old evidence files, accepted; present must look real
            ra = c["run_at"]
            if not (isinstance(ra, str) and re.match(r"^\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ$", ra)) or ra.endswith("T00:00:00Z"):
                notes.append(cid + ": run_at missing or a placeholder (use date -u +%FT%TZ at run time)")
        if st != "NOT_RUN" and root is not None:
            p = Path(c["evidence"])
            if not p.is_absolute():
                p = Path(root) / p
                if not p.is_file() and evidence_dir is not None:  # path relative to the evidence file (survives git mv to archive/)
                    p = Path(evidence_dir) / c["evidence"]
            if not p.is_file() or p.stat().st_size == 0:
                notes.append(cid + ": evidence file missing or empty (" + c["evidence"] + ")")
                st = "FAIL"
        status[cid] = st
    for b in blockers:
        _str(b, "critical blocker")
    used = set()
    seen = set()
    per_req = {}
    for r in reqs:
        if not isinstance(r, dict):
            raise Invalid("requirement must be an object")
        rid = _str(r.get("id"), "requirement id")
        if rid in seen:
            raise Invalid("duplicate requirement id: " + rid)
        seen.add(rid)
        scope = r.get("scope", "in")
        if scope not in ("in", "out"):
            raise Invalid(rid + ": scope must be in or out")
        links = r.get("checks", [])
        if not isinstance(links, list):
            raise Invalid(rid + ": checks must be a list")
        if scope == "out":
            _str(r.get("reason"), rid + " reason for out of scope")
            continue
        if not links:
            raise Invalid(rid + ": in-scope requirement needs at least one check")
        for x in links:
            if x not in status:
                raise Invalid(rid + ": unknown check " + str(x))
            used.add(x)
        sts = [status[x] for x in links]
        per_req[rid] = "FAIL" if "FAIL" in sts else ("NOT_RUN" if "NOT_RUN" in sts else "PASS")
    if not per_req:
        raise Invalid("no in-scope requirements")
    if spec_text is not None:
        expected = set(REQ_RE.findall(spec_text))
        if only_reqs is not None:  # milestone verify: other milestones' REQs are not required here
            expected &= only_reqs
            for x in sorted(only_reqs - set(REQ_RE.findall(spec_text))):
                notes.append(x + ": listed in roadmap milestone but not defined in spec (not checked)")
        missing = sorted(expected - seen)
        if missing:
            raise Invalid("REQ in spec but absent from evidence: " + ", ".join(missing))
    red = {c["id"] for c in checks if c.get("kind") == "red"}
    # kind "na": a check that does not apply (e.g. no linter configured): listed with its reason, NOT_RUN, ignored by the verdict
    na = {c["id"] for c in checks if c.get("kind") == "na" and c.get("status") == "NOT_RUN"}
    for c in checks:
        if c.get("kind") == "na" and c["id"] not in na:
            raise Invalid(c["id"] + ": kind na must have status NOT_RUN")
    unlinked_fail = unlinked_notrun = False
    for cid in status:
        if cid not in used and cid not in red and cid not in na:
            notes.append(cid + ": check linked to no in-scope requirement (" + status[cid] + ")")
            # lint/build/typecheck checks are mandatory even when no REQ links them
            unlinked_fail |= status[cid] == "FAIL"
            unlinked_notrun |= status[cid] == "NOT_RUN"
    if spec_text is not None:
        m = re.search(r"^spec_version:\s*(\d+)", spec_text, re.M)
        if m and data.get("spec_version") != int(m.group(1)):
            notes.append("stale: evidence spec_version %r != spec spec_version %s" % (data.get("spec_version"), m.group(1)))
    if head and data.get("commit_sha") and data["commit_sha"] != head:
        # committing the evidence itself moves HEAD; only code/spec changes outside .sdd/ make it stale
        if changed_outside_sdd(root, data["commit_sha"], head):
            notes.append("commit_sha differs from current HEAD and files outside .sdd/ changed: evidence stale")
    stale = any("stale" in n for n in notes)
    if blockers or unlinked_fail or "FAIL" in per_req.values():
        verdict = "BLOCKED"
    elif "NOT_RUN" in per_req.values() or unlinked_notrun or stale or any("missing" in n for n in notes):
        verdict = "PARTIAL"
    else:
        verdict = "VERIFIED"
    return verdict, notes


CODES = {"VERIFIED": 0, "PARTIAL": 10, "BLOCKED": 11}


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("evidence")
    ap.add_argument("--spec", help="spec.md to cross-check REQ ids (default: auto-detect under .sdd/)")
    ap.add_argument("--root", help="project root; evidence paths are checked against it")
    ap.add_argument("--milestone", help="T2: verify only this milestone (e.g. M1); its REQ list is read from .sdd/roadmap.md")
    ap.add_argument("--head", help="current git HEAD sha (default: git rev-parse HEAD in --root)")
    a = ap.parse_args(argv)
    root = Path(a.root or ".")
    if not a.spec:  # auto-detect: T2 .sdd/spec.md, or the only T1 .sdd/features/*/spec.md
        found = [p for p in [root / ".sdd" / "spec.md"] if p.is_file()] + sorted(root.glob(".sdd/features/*/spec.md"))
        if len(found) > 1:
            print("Invalid evidence: several specs found (" + ", ".join(str(p) for p in found)
                  + "); pass --spec <path> to choose which one this evidence covers", file=sys.stderr)
            return 2
        if len(found) == 1:
            a.spec = str(found[0])
        else:
            print("note: --spec not given and not auto-detected; REQ cross-check skipped")
    if not a.head:  # detect stale evidence by default when inside a git repo
        try:
            r = subprocess.run(["git", "-C", str(root), "rev-parse", "HEAD"], capture_output=True, text=True, timeout=10)
            if r.returncode == 0:
                a.head = r.stdout.strip()
        except (OSError, subprocess.SubprocessError):
            pass
    only = None
    if a.milestone:
        rm = root / ".sdd" / "roadmap.md"
        if not rm.is_file():
            print("Invalid evidence: --milestone needs " + str(rm), file=sys.stderr)
            return 2
        only = milestone_reqs(rm.read_text(encoding="utf-8"), a.milestone)
        if only is None:
            print("Invalid evidence: milestone " + a.milestone + " not found in roadmap.md", file=sys.stderr)
            return 2
    try:
        data = json.loads(Path(a.evidence).read_text(encoding="utf-8"))
        spec = Path(a.spec).read_text(encoding="utf-8") if a.spec else None
        verdict, notes = evaluate(data, spec, a.root, a.head, only, Path(a.evidence).resolve().parent)
    except (Invalid, ValueError, OSError, RecursionError) as e:
        print("Invalid evidence:", e, file=sys.stderr)
        return 2
    for n in notes:
        print("note:", n)
    print(verdict + " (reported evidence; not independent verification)")
    return CODES[verdict]


if __name__ == "__main__":
    sys.exit(main())
