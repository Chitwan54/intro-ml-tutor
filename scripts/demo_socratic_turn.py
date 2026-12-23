#!/usr/bin/env python3
"""Run one live Socratic tutor turn against Grok, then score a follow-up attempt."""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from packages.curriculum.graph import seed_curriculum, unlocked_concepts
from packages.memory.db import connect
from packages.memory.store import create_learner, get_mastery, init_schema, list_turns
from packages.tutor.turn import known_concept_ids, run_turn


def reset_learner(learner_id: str) -> None:
    with connect() as conn:
        conn.execute("DELETE FROM episodic_turns WHERE learner_id = %s", (learner_id,))
        conn.execute("DELETE FROM semantic_facts WHERE learner_id = %s", (learner_id,))
        conn.execute("DELETE FROM sessions WHERE learner_id = %s", (learner_id,))
        conn.execute("DELETE FROM mastery WHERE learner_id = %s", (learner_id,))
        conn.commit()


def main() -> None:
    init_schema()
    seed_curriculum()
    learner = create_learner("learner_ada", "Ada")
    learner_id = learner["id"]
    reset_learner(learner_id)

    print(f"learner: {learner_id} ({learner['display_name']})")
    print(f"known: {known_concept_ids(learner_id) or ['none']}")

    opening = run_turn(
        learner_id,
        "I'm new to this. Can you just tell me what machine learning is?",
        signal="asking_for_answer",
    )
    print(f"\nconcept: {opening['concept']['id']} — {opening['concept']['title']}")
    print(f"learner: I'm new to this. Can you just tell me what machine learning is?")
    print(f"tutor: {opening['tutor_reply']}")
    print(f"mastery unchanged: {opening['prior']:.4f} -> {opening['mastery']:.4f}")

    attempt_text = (
        "Machine learning is when a program finds patterns in examples "
        "instead of following only hand-written rules."
    )
    attempt = run_turn(
        learner_id,
        attempt_text,
        signal="correct",
        correct=True,
    )
    print(f"\nlearner: {attempt_text}")
    print(f"tutor: {attempt['tutor_reply']}")
    print(f"after correct attempt: {attempt['prior']:.4f} -> {attempt['mastery']:.4f}")

    known = known_concept_ids(learner_id)
    unlocked = unlocked_concepts(known)
    print(f"\nknown now: {', '.join(known) or 'none'}")
    print("unlocked:")
    for concept in unlocked:
        print(f"  - {concept['id']}: {concept['title']}")

    print("\nepisodic turns:")
    for turn in list_turns(learner_id):
        print(
            f"  #{turn['id']} {turn['concept_id']} {turn['signal']} "
            f"mastery={turn['mastery_after']:.4f}"
        )
    print(f"stored mastery[{attempt['concept']['id']}] = {get_mastery(learner_id, attempt['concept']['id']):.4f}")


if __name__ == "__main__":
    main()
