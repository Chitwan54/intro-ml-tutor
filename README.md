# Intro ML Tutor

Adaptive personal tutor for **Intro to Machine Learning**. The first goal is learning how real agentic products are built. The second is a consumer product that can be pitched.

This repo currently holds the Phase 0 scaffold: architecture, package boundaries, local infra, and the daily `dev` commit job. The tutor loop is not implemented yet.

## Architecture

See [docs/architecture.md](docs/architecture.md).

- Next.js web app
- FastAPI backend
- LangGraph tutor policy
- Bayesian knowledge tracing learner model
- Neo4j curriculum graph
- Postgres for learners, sessions, mastery, and memory
- Llama Guard 4 + topic filter
- SpaceXSI / xAI (`grok-4.7`) as the tutor LLM

## Branches

- `main` — reviewed milestones only
- `dev` — daily working branch

## Local setup

```bash
cp .env.example .env
# This machine uses Colima as the Docker runtime
colima start --cpu 2 --memory 4
docker compose -f infra/docker-compose.yml up -d
```

Python API and Next.js app stubs live in `apps/`. Implementation starts in Phase 1.

## Daily commit

A launchd job runs `scripts/daily-dev-commit.sh` every day at 21:00 local time. If there are changes on `dev`, it commits and pushes to GitHub.
