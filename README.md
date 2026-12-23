# Intro ML Tutor

Adaptive personal tutor for **Intro to Machine Learning**. The first goal is learning how real agentic products are built. The second is a consumer product that can be pitched.

This repo is being built step by step. BKT, the Neo4j curriculum, Postgres learner state, safety, session memory, and the LangGraph tutor loop are in place. The FastAPI/Next.js loop is still ahead.

## Architecture

See [docs/architecture.md](docs/architecture.md).

- Next.js web app
- FastAPI backend
- LangGraph tutor policy
- Bayesian knowledge tracing learner model
- Neo4j curriculum graph
- Postgres for learners, sessions, mastery, and memory
- Hosted Guard (GPT OSS Safeguard) + topic filter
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

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/python scripts/demo_langgraph_turn.py
```

## Daily commit

A launchd job runs `scripts/daily-dev-commit.sh` every day at 21:00 local time. If there are changes on `dev`, it commits and pushes to GitHub.
