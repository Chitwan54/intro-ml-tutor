# Learning log

Record what each build step taught. Newest entries go at the top.

## 2026-12-22 — Step 3 curriculum graph

- Seeded 10 intro-ML concepts and 12 prerequisite edges in Neo4j.
- The LLM still teaches the concept. Neo4j only stores the map.
- A concept is unlocked when every prerequisite is known and the concept itself is not.
- With only `what_is_ml` known, the unlock query returns `data_and_labels`.

## 2026-12-22 — Step 2 BKT in isolation

- Implemented Bayesian Knowledge Tracing as plain Python, with no LLM and no database.
- One update has two parts: evidence from the answer, then a learn-rate chance.
- Tests replay the hand calculation: 0.10 → 0.4333 → 0.2242 → 0.6305.
- Mastery is a probability, so a correct answer does not jump to 1.0 and a miss does not fall to 0.0.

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
