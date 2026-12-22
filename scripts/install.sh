#!/usr/bin/env bash
set -euo pipefail
REPO_DIR="$(cd "$(dirname "$0")/.." && pwd)"
CLAUDE_DIR="$HOME/.claude"

echo "Syncing skills..."
# --delete stays inside each repo skill, so skills installed from elsewhere survive.
mkdir -p "$CLAUDE_DIR/skills"
for skill in "$REPO_DIR"/skills/*/; do
  skill="${skill%/}"
  rsync -av --delete "$skill" "$CLAUDE_DIR/skills/"
done

echo "Syncing references..."
mkdir -p "$CLAUDE_DIR/references"
rsync -av "$REPO_DIR/references/" "$CLAUDE_DIR/references/"

echo "Syncing commands..."
rsync -av --delete "$REPO_DIR/commands/" "$CLAUDE_DIR/commands/"

echo "Syncing agents..."
rsync -av --delete "$REPO_DIR/agents/" "$CLAUDE_DIR/agents/"

echo "Done."
