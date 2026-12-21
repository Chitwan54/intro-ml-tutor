# Architecture

Intro ML Tutor is an adaptive personal tutor for students and self-learners studying introductory machine learning. The primary goal is learning how real agentic products are built. The secondary goal is a consumer product that can be pitched.

This design replicates the [Personal AI Tutor capstone](https://www.ai-engineering.com.cn/en/phases/19-capstone-projects/17-personal-ai-tutor/), with the subject changed to Intro ML.

## Goals

1. Learn agentic product architecture: policy, tools, memory, safety, evals.
2. Ship a pitchable text tutor first, then voice, photo, reports, and a learning study.

## System

```mermaid
flowchart TD
  learner[Learner] --> web[Next.js web app]
  learner --> voice[LiveKit voice later]
  learner --> photo[Photo or notebook later]
  web --> api[FastAPI]
  voice --> api
  photo --> api
  api --> safetyIn[Llama Guard 4 plus topic filter]
  safetyIn --> policy[Tutor policy LangGraph]
  policy --> curriculum[Neo4j curriculum graph]
  policy --> learnerModel[BKT learner model]
  policy --> memory[Episodic and semantic memory]
  policy --> llm[SpaceXSI Grok]
  policy --> safetyOut[Llama Guard 4 plus topic filter]
  safetyOut --> api
  learnerModel --> pg[(Postgres)]
  memory --> pg
  api --> pg
```

## Tutor policy

LangGraph runs one turn at a time:

1. `read_signal` — correct, partial, stuck, or asking for the answer
2. `select_concept` — walk the Neo4j curriculum graph; prefer ready concepts with low mastery
3. `scaffold` — Socratic reply: ask first, hint if stuck, explain only after an attempt
4. `update_mastery` — write the BKT update, episodic memory, and any semantic promotion

## Learner model

Classic Bayesian Knowledge Tracing per concept: guess, slip, learn-rate, and mastery probability. Persist after every turn. Add FSRS spaced repetition after the core loop works.

## Curriculum graph and why Neo4j

The curriculum is a directed graph: concepts are nodes, and “learn A before B” is an edge. Next-concept selection is a graph walk:

- Which concepts are unlocked, given this learner’s mastery?
- If the learner is stuck, which unmet prerequisite should we revisit?
- What path connects the current concept to the target concept?

Neo4j is a good fit because those questions are traversals, not row lookups. Cypher keeps the queries readable, and the graph can be inspected visually.

Neo4j is not the only workable choice. At 50–150 intro-ML concepts, Postgres with node and edge tables plus recursive CTEs would also work, and it would be simpler to operate. An in-memory NetworkX graph persisted to Postgres is enough for a prototype, but weaker once the API and later workers share the curriculum.

The design split is:

- **Neo4j** — curriculum graph
- **Postgres** — learners, sessions, mastery, episodic memory, semantic memory

If the curriculum stayed tiny and the only query was “list unlocked concepts,” Postgres alone would be the better operational choice. Neo4j is here because graph walking is the product’s core read path, and because the capstone is also a chance to learn graph modeling.

Target coverage: 50–150 concepts, including data and labels, train/test split, linear regression, classification, loss, overfitting, metrics, trees, and a first neural-net sketch.

## Memory

- Episodic: every interaction
- Semantic: repeated mistakes and preferences
- Access scoped by learner id
- Retention and deletion documented from the start

## Safety and Llama Guard 4

Every input and model output passes Llama Guard 4 plus a topic filter that keeps the tutor on ML learning and blocks self-harm, adult content, and violence.

Llama Guard 4 is Meta’s 12B multimodal safety classifier. It returns `safe` or `unsafe` plus violated categories. “Hosting” means downloading the weights and running inference locally.

This development machine is an Apple M4 with 16 GB unified memory. Llama Guard 4 12B needs about 22–27 GB at BF16, about 14–15 GB at 8-bit, and about 7–9 GB at 4-bit. The full-precision model does not fit. A 4-bit copy might load alone, then contend with macOS, Postgres, Neo4j, FastAPI, and Next.js.

**Default: call a hosted Llama Guard 4 endpoint.** Local hosting is optional later on a larger machine. The safety package exposes one interface so the backend can change without rewriting the tutor policy.

## LLM

SpaceXSI / xAI:

- env: `XAI_API_KEY`
- install: `pip install xai-sdk`
- model: `grok-4.7`

Follow the current quickstart at implementation time: [https://docs.x.ai](https://docs.x.ai).

## Multimodal, later phases

- Voice: LiveKit Agents, Whisper ASR, TTS
- Photo/notebook: OCR of ML work, then structured tutor input
- Text remains the first implemented path

## Build phases

- Phase 0: scaffold, architecture docs, git, daily commit
- Phase 1: text tutor, LangGraph policy, BKT, Neo4j curriculum, memory, Llama Guard 4, web chat
- Phase 2: voice path and photo/notebook path
- Phase 3: weekly reports, safety audit, pre/post learning study

## Pitchable surfaces

Landing page, chat tutor, concept map, mastery view. Voice and photo join after the text loop works.
