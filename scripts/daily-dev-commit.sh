#!/usr/bin/env bash
set -euo pipefail

export PATH="/usr/bin:/bin:/usr/sbin:/sbin:/opt/homebrew/bin:${PATH:-}"
export GIT_TERMINAL_PROMPT=0

REPO_ROOT="$(cd "$(dirname "$0")/.." && pwd)"
LOG_DIR="${HOME}/Library/Logs/intro-ml-tutor"
mkdir -p "$LOG_DIR"
LOG_FILE="${LOG_DIR}/daily-dev-commit.log"

log() {
  printf '%s %s\n' "$(date '+%Y-%m-%d %H:%M:%S')" "$*" | tee -a "$LOG_FILE"
}

cd "$REPO_ROOT"

if ! git rev-parse --is-inside-work-tree >/dev/null 2>&1; then
  log "Not a git repository: $REPO_ROOT"
  exit 1
fi

current_branch="$(git branch --show-current)"
if [[ "$current_branch" != "dev" ]]; then
  log "Refusing to commit: current branch is '$current_branch', expected 'dev'"
  exit 1
fi

if git diff --quiet && git diff --cached --quiet && [[ -z "$(git ls-files --others --exclude-standard)" ]]; then
  log "Working tree clean; nothing to commit"
  exit 0
fi

if git ls-files --others --exclude-standard | grep -E '(^|/)\.env($|\.)' >/dev/null; then
  log "Refusing to commit: untracked .env file present"
  exit 1
fi

git add -A

if git diff --cached --quiet; then
  log "Nothing staged after git add; skipping"
  exit 0
fi

if git diff --cached --name-only | grep -E '(^|/)\.env($|\.)' | grep -v '\.env\.example$' >/dev/null; then
  log "Refusing to commit: staged .env file"
  git reset >/dev/null
  exit 1
fi

stamp="$(date '+%Y-%m-%d')"
git commit -m "$(cat <<EOF
Daily dev snapshot ${stamp}

Automatic end-of-day commit of work on the intro-ml-tutor dev branch.
EOF
)"

git push origin dev
log "Committed and pushed daily snapshot to origin/dev"
