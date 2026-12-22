# Curriculum graph

Neo4j holds the concept map. The LLM teaches the selected concept.

Step 3 seeds 10 intro-ML concepts and prerequisite edges, then asks which concepts are unlocked.

A concept is unlocked when every prerequisite is already known, and the concept itself is not yet known.

```bash
.venv/bin/python scripts/seed_curriculum.py
.venv/bin/python scripts/demo_unlocked.py
.venv/bin/python -m unittest tests.test_curriculum
```
