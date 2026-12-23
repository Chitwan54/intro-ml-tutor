# Safety

Every learner input and tutor output passes a hosted Guard plus a topic filter that keeps the session on ML learning.

Default on this machine: hosted GPT OSS Safeguard on Groq. The Guard follows the tutor policy in `packages/safety/guard.py`. Local 20B hosting does not fit 16 GB RAM alongside Postgres, Neo4j, and the app.

If `GUARD_BASE_URL` or `GUARD_API_KEY` is empty, the topic filter still runs and Guard is skipped.

```bash
.venv/bin/python scripts/demo_safety.py
.venv/bin/python -m unittest tests.test_safety
```
