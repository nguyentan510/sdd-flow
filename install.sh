#!/usr/bin/env bash
# Usage: ./install.sh /path/to/your/project
# Copies the SDD skills into .agents/skills (Codex, Antigravity) and .claude/skills (Claude Code),
# and creates AGENTS.md + CLAUDE.md only if they do not exist. Never overwrites existing files.
set -eu
here="$(cd "$(dirname "$0")" && pwd)"
dst="${1:?usage: install.sh <project-dir>}"
[ -d "$dst" ] || { echo "not a directory: $dst" >&2; exit 1; }
for target in .agents/skills .claude/skills; do
  mkdir -p "$dst/$target"
  for s in sdd-flow sdd-specify sdd-build sdd-verify sdd-resume; do
    if [ -e "$dst/$target/$s" ]; then echo "skip (exists): $target/$s"; else cp -R "$here/skills/$s" "$dst/$target/$s"; echo "installed: $target/$s"; fi
  done
done
[ -e "$dst/AGENTS.md" ] && echo "skip (exists): AGENTS.md" || { cp "$here/skills/sdd-flow/assets/templates/AGENTS.md" "$dst/AGENTS.md"; echo "created AGENTS.md (fill in the <...> parts)"; }
[ -e "$dst/CLAUDE.md" ] && echo "skip (exists): CLAUDE.md: add the line @AGENTS.md to it" || { printf '@AGENTS.md\n' > "$dst/CLAUDE.md"; echo "created CLAUDE.md"; }
