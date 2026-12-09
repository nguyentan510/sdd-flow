#!/usr/bin/env bash
# Usage: ./install.sh /path/to/your/project
# Copies the sdd-flow skill into .agents/skills (Codex, Antigravity) and .claude/skills (Claude Code),
# and creates AGENTS.md + CLAUDE.md only if they do not exist. Never overwrites existing files.
set -eu
here="$(cd "$(dirname "$0")" && pwd)"
dst="${1:?usage: install.sh <project-dir>}"
[ -d "$dst" ] || { echo "not a directory: $dst" >&2; exit 1; }
for target in .agents/skills .claude/skills; do
  mkdir -p "$dst/$target"
  if [ -e "$dst/$target/sdd-flow" ]; then echo "skip (exists): $target/sdd-flow"; else cp -R "$here/skills/sdd-flow" "$dst/$target/sdd-flow"; echo "installed: $target/sdd-flow"; fi
done
[ -e "$dst/AGENTS.md" ] && echo "skip (exists): AGENTS.md" || { cp "$here/skills/sdd-flow/assets/templates/AGENTS.md" "$dst/AGENTS.md"; echo "created AGENTS.md (fill in the <...> parts)"; }
[ -e "$dst/CLAUDE.md" ] && echo "skip (exists): CLAUDE.md: add the line @AGENTS.md to it" || { printf '@AGENTS.md\n' > "$dst/CLAUDE.md"; echo "created CLAUDE.md"; }
