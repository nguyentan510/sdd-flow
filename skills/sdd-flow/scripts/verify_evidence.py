#!/usr/bin/env python3
"""Validate the structure and consistency of .sdd/verification.json.

Verdict (exit code): 0 VERIFIED, 10 PARTIAL, 11 BLOCKED, 2 invalid input.
It checks reported evidence, NOT that the commands truly ran: read the logs too.
"""
import argparse
import json
import re
import sys
from pathlib import Path

STATUSES = ("PASS", "FAIL", "NOT_RUN")
REQ_RE = re.compile(r"\bREQ-\d+\b")


class Invalid(Exception):
    pass


def _str(v, what):
    if not isinstance(v, str) or not v.strip():
        raise Invalid(what + ": non-empty string required")
    return v


def evaluate(data, spec_text=None, root=None, head=None):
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
        if st != "NOT_RUN" and root is not None:
            p = Path(c["evidence"])
            if not p.is_absolute():
                p = Path(root) / p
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
        missing = sorted(set(REQ_RE.findall(spec_text)) - seen)
        if missing:
            raise Invalid("REQ in spec but absent from evidence: " + ", ".join(missing))
    for cid in status:
        if cid not in used:
            notes.append(cid + ": orphan check (linked to no in-scope requirement)")
    if head and data.get("commit_sha") and data["commit_sha"] != head:
        notes.append("commit_sha differs from current HEAD: evidence may be stale")
    stale = any("stale" in n for n in notes)
    if blockers or "FAIL" in per_req.values():
        verdict = "BLOCKED"
    elif "NOT_RUN" in per_req.values() or stale or any("missing" in n for n in notes):
        verdict = "PARTIAL"
    else:
        verdict = "VERIFIED"
    return verdict, notes


CODES = {"VERIFIED": 0, "PARTIAL": 10, "BLOCKED": 11}


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("evidence")
    ap.add_argument("--spec", help="spec.md to cross-check REQ ids")
    ap.add_argument("--root", help="project root; evidence paths are checked against it")
    ap.add_argument("--head", help="current git HEAD sha to detect stale evidence")
    a = ap.parse_args(argv)
    try:
        data = json.loads(Path(a.evidence).read_text(encoding="utf-8"))
        spec = Path(a.spec).read_text(encoding="utf-8") if a.spec else None
        verdict, notes = evaluate(data, spec, a.root, a.head)
    except (Invalid, ValueError, OSError, RecursionError) as e:
        print("Invalid evidence:", e, file=sys.stderr)
        return 2
    for n in notes:
        print("note:", n)
    print(verdict + " (reported evidence; not independent verification)")
    return CODES[verdict]


if __name__ == "__main__":
    sys.exit(main())
