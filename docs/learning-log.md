# Learning log

Record what each build step taught. Newest entries go at the top.

## 2026-12-23 — Step 8 LangGraph tutor loop

- One turn is now a LangGraph state machine: select concept, read signal, scaffold, update mastery.
- Grok classifies the learner turn. The learner no longer scores themselves.
- Only `correct` and `incorrect` update BKT. Asking for the answer, stuck, and partial stay unscored.
- A blocked safety check skips the classifier and the tutor model.

## 2026-12-23 — Hosted Guard switched to GPT OSS Safeguard

- Groq no longer hosts Llama Guard 4, so the hosted Guard is now GPT OSS Safeguard 20B.
- Safeguard follows a written tutor policy and returns JSON: `violation`, `category`, and `rationale`.
- Env names are generic `GUARD_*` values, so the model behind the Guard can change later.
- The topic filter still runs first. If the Guard URL or key is empty, Guard is skipped.

## 2026-12-23 — Steps 6 and 7 safety and cross-session memory

- Safety sits around the model: topic filter first, then the hosted Guard when a key is configured.
- A harmful request is blocked before Grok is called, and mastery does not change.
- Episodic memory still stores every turn. Repeated asks for the answer promote to a semantic preference.
- A new session loads the semantic summary, last-session turns, and current mastery.

## 2026-12-23 — Step 5 first Socratic LLM turn

- Wired the tutor to SpaceXSI / xAI with a strict ask-first prompt.
- The policy is a conversation rule: ask first, hint if stuck, explain only after an attempt.
- Scoring stays in BKT. The model writes the reply; it does not update mastery.
- An opening “just tell me” turn is stored without a BKT update. A later correct attempt still moves mastery from 0.10 to 0.4333.
- A live Grok turn asked a guiding question instead of lecturing, then followed up after a correct attempt.
- After that correct attempt, mastery moved from 0.10 to 0.4333 and Neo4j unlocked `data_and_labels`.

## 2026-12-23 — Step 4 Postgres learner state

- Stored learners, per-concept mastery, and episodic turns in Postgres.
- A correct `train_test_split` answer now persists BKT mastery from 0.10 to 0.4333.
- Turns are scoped by learner id, so one learner cannot read another learner's history.
- Memory is rows in a database, not markdown files.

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
