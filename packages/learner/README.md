# Learner model

Bayesian Knowledge Tracing keeps one mastery probability per concept.

After each answer:

1. Evidence update: revise `P(knows)` given correct or incorrect.
2. Learning update: the attempt itself may teach the skill.

Default priors:

- initial mastery: `0.10`
- guess: `0.20`
- slip: `0.10`
- learn rate: `0.15`

Step 2 implements this in isolation. Persistence comes later.

```bash
python3 scripts/demo_bkt.py
python3 -m unittest tests.test_bkt
```
