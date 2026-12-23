#!/usr/bin/env python3
"""Create one learner, record a BKT turn, and read the state back."""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from packages.memory.store import create_learner, get_mastery, init_schema, list_turns, record_turn


def main() -> None:
    init_schema()
    learner = create_learner("learner_ada", "Ada")
    concept_id = "train_test_split"

    print(f"learner: {learner['id']} ({learner['display_name']})")
    print(f"start mastery[{concept_id}] = {get_mastery(learner['id'], concept_id):.4f}")

    result = record_turn(
        learner_id=learner["id"],
        concept_id=concept_id,
        learner_message="We hold out a test set.",
        tutor_reply="Yes. Why must that test set stay unused until the end?",
        signal="correct",
        correct=True,
    )
    print(f"after correct answer: {result['prior']:.4f} -> {result['mastery']:.4f}")

    print("episodic turns:")
    for turn in list_turns(learner["id"]):
        print(
            f"  #{turn['id']} {turn['concept_id']} "
            f"{turn['signal']} mastery={turn['mastery_after']:.4f}"
        )


if __name__ == "__main__":
    main()
