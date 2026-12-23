#!/usr/bin/env python3
"""Show one LangGraph tutor turn, including the classified signal."""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from packages.curriculum.graph import seed_curriculum
from packages.memory.db import connect
from packages.memory.store import create_learner, init_schema
from packages.tutor.graph import run_policy_turn

LEARNER_ID = "learner_graph"


def reset_learner(learner_id: str) -> None:
    with connect() as conn:
        conn.execute("DELETE FROM episodic_turns WHERE learner_id = %s", (learner_id,))
        conn.execute("DELETE FROM semantic_facts WHERE learner_id = %s", (learner_id,))
        conn.execute("DELETE FROM sessions WHERE learner_id = %s", (learner_id,))
        conn.execute("DELETE FROM mastery WHERE learner_id = %s", (learner_id,))
        conn.commit()


def show(label: str, message: str) -> None:
    result = run_policy_turn(LEARNER_ID, message)
    print(f"\n{label}")
    print(f"  learner: {message}")
    print(f"  path: {' -> '.join(result['path'])}")
    print(f"  signal: {result['signal']}")
    if result.get("signal_rationale"):
        print(f"  rationale: {result['signal_rationale']}")
    print(f"  tutor: {result['tutor_reply']}")
    print(f"  scored: {result['scored']} mastery: {result['prior']:.4f} -> {result['mastery']:.4f}")


def main() -> None:
    init_schema()
    seed_curriculum()
    create_learner(LEARNER_ID, "Graph Demo")
    reset_learner(LEARNER_ID)

    show("ask for the answer", "Just tell me what machine learning is.")
    show(
        "correct attempt",
        "Machine learning is when a program finds patterns in examples instead of following only hand-written rules.",
    )


if __name__ == "__main__":
    main()
