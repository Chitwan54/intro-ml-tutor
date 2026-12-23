# Memory

Postgres stores learner state.

- `learners`: who is studying
- `sessions`: one sitting with the tutor
- `mastery`: BKT `P(knows)` per learner and concept
- `episodic_turns`: every recorded turn
- `semantic_facts`: repeated mistakes and preferences promoted from episodes

Every read and write is scoped by `learner_id`. A new session loads the semantic summary, last-session turns, and current mastery.

An opening Socratic turn can be stored with `update_bkt=False`, so asking for the answer does not count as a wrong attempt.

```bash
.venv/bin/python scripts/demo_learner_state.py
.venv/bin/python scripts/demo_session_memory.py
.venv/bin/python -m unittest tests.test_memory tests.test_session_memory
```
