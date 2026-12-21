# Learning log

Record what each build step taught. Newest entries go at the top.

## 2026-12-22 — Step 1 local setup

- Installed Colima plus the Docker CLI. Colima runs a Linux VM; Docker talks to that VM.
- Started Postgres and Neo4j from `infra/docker-compose.yml`.
- Postgres is the learner/memory store. Neo4j is the curriculum graph store.
- Created `.env` from `.env.example`. `.env` is gitignored. `XAI_API_KEY` is still empty.

## 2026-12-22 — Phase 0 scaffold

- Chose Intro ML as the subject, with learning agentic products as the main goal.
- Kept the capstone shape: Socratic policy, BKT, curriculum graph, memory, safety.
- Split stores: Neo4j for the curriculum graph, Postgres for learner state.
- Llama Guard 4 stays in the design, hosted by default because this 16 GB Mac cannot comfortably run the 12B model next to the rest of the stack.
- Working branch is `dev`. `main` is for reviewed milestones.
