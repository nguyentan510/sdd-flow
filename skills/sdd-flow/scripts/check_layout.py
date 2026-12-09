#!/usr/bin/env python3
"""Lint the .sdd/ layout (v2): size caps, ID grammar, duplicate IDs, REQ <-> roadmap <-> tasks links, team claims.

Exit: 0 no errors (warnings may print), 1 errors, 2 no .sdd/ found. Read-only. See references/layout.md.
"""
import argparse
import re
import sys
from pathlib import Path

AREA = r"(?:[A-Z][A-Z0-9]{1,4}-)?"
GRAMMAR = {
    "REQ": re.compile(r"^REQ-" + AREA + r"\d{3,}$"),
    "D": re.compile(r"^D-" + AREA + r"\d{3,}$"),
    "TASK": re.compile(r"^TASK-(?:M\d+-)?" + AREA + r"\d{3,}$"),
}
REQ_TOKEN = re.compile(r"\bREQ-" + AREA + r"\d{3,}\b")
CAPS = {"STATE.md": 40, "roadmap.md": 80}
STATE_PERSON_CAP, TASK_ROWS_CAP = 30, 40


class Lint:
    def __init__(self):
        self.errors, self.warns = [], []

    def err(self, m):
        self.errors.append(m)

    def warn(self, m):
        self.warns.append(m)


def lines(p):
    return p.read_text(encoding="utf-8").splitlines()


def table_rows(p):
    """Yield dicts keyed by lower-case header for each data row of the markdown tables in file p."""
    head = None
    for ln in lines(p):
        if not ln.startswith("|"):
            head = None
            continue
        cells = [c.strip() for c in ln.strip().strip("|").split("|")]
        if head is None:
            head = [c.lower() for c in cells]
        elif not set("".join(cells)) <= set("-: "):
            yield dict(zip(head, cells))


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--root", default=".")
    a = ap.parse_args(argv)
    sdd = Path(a.root) / ".sdd"
    if not sdd.is_dir():
        print("no .sdd/ under " + a.root, file=sys.stderr)
        return 2
    L = Lint()
    state = sdd / "STATE.md"
    team = False
    if not state.is_file():
        L.err("STATE.md missing")
    else:
        n = len(lines(state))
        if n > CAPS["STATE.md"]:
            L.err("STATE.md has %d lines (cap %d): it is an index, move detail out" % (n, CAPS["STATE.md"]))
        team = bool(re.search(r"Mode:\s*team", state.read_text(encoding="utf-8")))
    roadmap = sdd / "roadmap.md"
    if roadmap.is_file() and len(lines(roadmap)) > CAPS["roadmap.md"]:
        L.warn("roadmap.md over %d lines" % CAPS["roadmap.md"])
    for p in sorted((sdd / "state").glob("*.md")):
        if len(lines(p)) > STATE_PERSON_CAP:
            L.err("%s over %d lines" % (p.relative_to(sdd), STATE_PERSON_CAP))
    # definitions
    defs = {}  # id -> first file
    spec = sdd / "spec.md"
    spec_reqs = set()
    proposed = set()

    def define(kind, i, p, scoped=False):
        if not GRAMMAR[kind].match(i):
            L.err("%s: bad %s id %r" % (p.relative_to(sdd), kind, i))
        key = (i, p.parent if scoped else None)
        if key in defs:
            L.err("duplicate id %s (%s and %s)" % (i, defs[key].relative_to(sdd), p.relative_to(sdd)))
        defs.setdefault(key, p)

    spec_files = [spec]  # archived full bodies (archive/<M>/spec-<M>.md) are not definitions: stubs in spec.md are
    for sp in spec_files:
        if sp.is_file():
            for ln in lines(sp):
                m = re.match(r"^#{2,4}\s+(REQ-\S+)", ln)
                if m:
                    i = m.group(1)
                    define("REQ", i, sp)
                    spec_reqs.add(i)
                    if re.search(r"status:\s*proposed", ln):
                        proposed.add(i)
    if spec.is_file() and len(lines(spec)) > 300:
        L.warn("spec.md has %d lines (cap ~300): stub done REQs at close, or split the milestone" % len(lines(spec)))
    dec = sdd / "decisions.md"
    if dec.is_file():
        for ln in lines(dec):
            m = re.match(r"^##\s+(D-\S+)", ln)
            if m:
                define("D", m.group(1), dec)
    task_files = sorted(sdd.glob("milestones/*/tasks.md")) + sorted(sdd.glob("archive/*/tasks.md")) \
        + sorted(sdd.glob("features/*/tasks.md")) + [p for p in [sdd / "tasks.md"] if p.is_file()]
    task_req = {}
    for tf in task_files:
        ms = tf.parent.name if tf.parent.parent.name in ("milestones", "archive") else None
        scoped = tf.parent.parent.name == "features"
        rows = 0
        for r in table_rows(tf):
            i = r.get("id", "")
            if not i.startswith("TASK-"):
                continue
            rows += 1
            define("TASK", i, tf, scoped)
            if ms and re.match(r"^TASK-\d+$", i):
                L.warn("%s: legacy task id %s (kept, never renumber; new ids use TASK-%s-NNN)" % (tf.relative_to(sdd), i, ms))
            elif ms and not i.startswith("TASK-%s-" % ms):
                L.err("%s: task %s does not carry milestone %s" % (tf.relative_to(sdd), i, ms))
            status = r.get("status", "").lower()
            owner = r.get("owner", "")
            if team and status.startswith("doing"):
                if not owner:
                    L.err("%s: %s is doing without Owner (claim it first)" % (tf.relative_to(sdd), i))
                elif not (sdd / "state" / (owner + ".md")).is_file():
                    L.err("%s: owner %r of %s has no state/%s.md" % (tf.relative_to(sdd), owner, i, owner))
            for q in REQ_TOKEN.findall(r.get("req", "")):
                task_req.setdefault(i, set()).add(q)
                if spec.is_file() and not scoped and q not in spec_reqs:
                    L.err("%s: %s references unknown %s" % (tf.relative_to(sdd), i, q))
        if rows > TASK_ROWS_CAP and tf.parent.parent.name == "milestones":
            L.warn("%s has %d task rows (cap %d): split the milestone" % (tf.relative_to(sdd), rows, TASK_ROWS_CAP))
    # roadmap <-> spec
    if roadmap.is_file():
        owner_of = {}
        cur = None
        for ln in lines(roadmap):
            m = re.match(r"^##\s+(M\d+|Later)\b", ln)
            if m:
                cur = m.group(1)
            elif cur and ln.lstrip("- ").startswith("REQ:"):
                for q in REQ_TOKEN.findall(ln):
                    if q in owner_of and owner_of[q] != cur:
                        L.err("%s is in both %s and %s in roadmap.md" % (q, owner_of[q], cur))
                    owner_of[q] = cur
        for q in sorted(spec_reqs - set(owner_of)):
            if q in proposed:
                L.warn("%s is proposed: the lead must assign it to a milestone" % q)
            else:
                L.err("%s is in spec but in no milestone of roadmap.md" % q)
        for q in sorted(set(owner_of) - spec_reqs):
            L.err("%s is in roadmap.md but not defined in spec" % q)
        for tid, reqs in sorted(task_req.items()):
            m = re.match(r"TASK-(M\d+)-", tid)
            for q in sorted(reqs):
                if m and owner_of.get(q) not in (None, m.group(1)):
                    L.warn("%s (milestone %s) works on %s which belongs to %s" % (tid, m.group(1), q, owner_of[q]))
    for m in L.warns:
        print("warn:", m)
    for m in L.errors:
        print("error:", m)
    print("layout: %d error(s), %d warning(s)" % (len(L.errors), len(L.warns)))
    return 1 if L.errors else 0


if __name__ == "__main__":
    sys.exit(main())
