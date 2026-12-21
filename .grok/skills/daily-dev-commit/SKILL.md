---
name: daily-dev-commit
description: Keep intro-ml-tutor work on the dev branch and preserve the daily 21:00 commit-and-push job. Use when committing, pushing, changing branches, editing scripts/daily-dev-commit.sh, or when the user mentions daily commit, launchd, or /daily-dev-commit.
---

# Daily dev commit

Work on `dev`. Merge to `main` only for reviewed milestones.

The machine already has a launchd job that runs `scripts/daily-dev-commit.sh` every day at 21:00 local time. That script commits dirty work on `dev` and pushes to GitHub.

When this skill applies:

1. Stay on `dev` unless the user asks to merge a reviewed milestone to `main`.
2. Do not disable, unload, or rewrite the daily launchd job unless the user asks.
3. Do not commit `.env` or other secrets.
4. Do not force-push.
5. If the user asks for a manual snapshot, run `scripts/daily-dev-commit.sh` from the repo root.
