#!/bin/sh
# Copies the skill to ~/.claude/skills/job-apply. An existing one is moved aside only with --force.
set -eu
src="$(cd "$(dirname "$0")" && pwd)/skills/job-apply"
root="${CLAUDE_CONFIG_DIR:-$HOME/.claude}"
dest="$root/skills/job-apply"
if [ -e "$dest" ]; then
  if [ "${1:-}" != "--force" ]; then
    echo "$dest already exists. Run ./install.sh --force to back it up and replace it."
    exit 1
  fi
  mkdir -p "$root/skills-backup"
  mv "$dest" "$root/skills-backup/job-apply-$(date +%Y%m%d-%H%M%S)"
fi
mkdir -p "$root/skills"
cp -R "$src" "$dest"
echo "Installed. Now: pip install -r $dest/requirements.txt"
echo "Then open Claude Code and run: /job-apply setup"
