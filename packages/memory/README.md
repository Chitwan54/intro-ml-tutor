# Memory

Postgres stores learner state.

- `learners`: who is studying
- `mastery`: BKT `P(knows)` per learner and concept
- `episodic_turns`: every recorded turn

Every read and write is scoped by `learner_id`. Semantic memory comes later.

An opening Socratic turn can be stored with `update_bkt=False`, so asking for the answer does not count as a wrong attempt.

```bash
.venv/bin/python scripts/demo_learner_state.py
.venv/bin/python -m unittest tests.test_memory
```
