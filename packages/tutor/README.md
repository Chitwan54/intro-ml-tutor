# Tutor policy

LangGraph loop: `select_concept` → `read_signal` → `scaffold` → `update_mastery`.

Socratic rule: ask first, hint if stuck, explain only after an attempt.

`read_signal` asks Grok to label the turn as `correct`, `incorrect`, `partial`, `stuck`, or `asking_for_answer`. Only `correct` and `incorrect` update BKT. Concept choice stays in Neo4j. Turns persist in Postgres.

Safety checks the learner message and the tutor reply. A blocked turn skips the classifier and the tutor model. A new session loads semantic summary, last-session turns, and mastery.

```bash
.venv/bin/python scripts/demo_langgraph_turn.py
.venv/bin/python scripts/demo_socratic_turn.py
.venv/bin/python scripts/interactive_tutor.py
.venv/bin/python -m unittest tests.test_tutor tests.test_signal tests.test_graph
```
