# Tutor policy

LangGraph loop: `read_signal` → `select_concept` → `scaffold` → `update_mastery`.

Socratic rule: ask first, hint if stuck, explain only after an attempt.

Step 5 calls SpaceXSI / xAI (`grok-4.7`) for the scaffold reply. Scoring stays in BKT. Concept choice stays in Neo4j. Turns persist in Postgres.

Safety checks the learner message and the tutor reply. A new session loads semantic summary, last-session turns, and mastery.

```bash
.venv/bin/python scripts/demo_socratic_turn.py
.venv/bin/python scripts/interactive_tutor.py
.venv/bin/python -m unittest tests.test_tutor
```
