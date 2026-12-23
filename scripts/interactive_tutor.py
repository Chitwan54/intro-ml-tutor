#!/usr/bin/env python3
"""Talk to the tutor yourself and watch every BKT probability update."""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from packages.curriculum.graph import seed_curriculum, unlocked_concepts
from packages.learner.bkt import DEFAULT_PARAMS
from packages.memory.db import connect
from packages.memory.store import (
    create_learner,
    end_session,
    get_mastery,
    init_schema,
    start_session,
)
from packages.tutor.turn import draft_reply, known_concept_ids, run_turn, select_concept

LEARNER_ID = "learner_you"


def reset_learner(learner_id: str) -> None:
    with connect() as conn:
        conn.execute("DELETE FROM episodic_turns WHERE learner_id = %s", (learner_id,))
        conn.execute("DELETE FROM semantic_facts WHERE learner_id = %s", (learner_id,))
        conn.execute("DELETE FROM sessions WHERE learner_id = %s", (learner_id,))
        conn.execute("DELETE FROM mastery WHERE learner_id = %s", (learner_id,))
        conn.commit()


def print_bkt(result: dict) -> None:
    concept_id = result["concept"]["id"]
    print(f"\nBKT update for {concept_id}")
    print(f"  prior P(knows)         = {result['prior']:.4f}")
    if not result["scored"]:
        print("  no attempt scored; probabilities stay put")
        print(f"  P(knows)               = {result['mastery']:.4f}")
        return

    label = "correct" if result["correct"] else "incorrect"
    print(f"  answer                 = {label}")
    print(f"  P(observation)         = {result['p_observation']:.4f}")
    print(f"  P(knows | answer)      = {result['posterior']:.4f}")
    print(f"  P(knows) after learn   = {result['mastery']:.4f}")


def ask_score() -> bool | None:
    while True:
        raw = input(
            "Score this turn? [c]orrect / [i]ncorrect / [s]kip if you did not attempt: "
        ).strip().lower()
        if raw in {"c", "correct"}:
            return True
        if raw in {"i", "incorrect"}:
            return False
        if raw in {"s", "skip"}:
            return None
        print("Please type c, i, or s.")


def main() -> None:
    init_schema()
    seed_curriculum()
    create_learner(LEARNER_ID, "You")
    reset_learner(LEARNER_ID)
    session_id = start_session(LEARNER_ID)

    print("Interactive Intro ML tutor")
    print(
        "BKT params: "
        f"guess={DEFAULT_PARAMS.guess:.2f} "
        f"slip={DEFAULT_PARAMS.slip:.2f} "
        f"learn_rate={DEFAULT_PARAMS.learn_rate:.2f}"
    )
    print("Type a message to the tutor. Type quit to stop.\n")

    while True:
        try:
            concept = select_concept(LEARNER_ID)
        except RuntimeError as exc:
            print(exc)
            break

        mastery = get_mastery(LEARNER_ID, concept["id"])
        print(f"concept: {concept['id']} — {concept['title']}")
        print(f"current P(knows) = {mastery:.4f}")
        learner_message = input("you: ").strip()
        if learner_message.lower() in {"quit", "exit", "q"}:
            end_session(session_id)
            break
        if not learner_message:
            print("Type a message, or quit.\n")
            continue

        print("tutor is thinking...")
        drafted = draft_reply(LEARNER_ID, learner_message)
        print(f"tutor: {drafted['tutor_reply']}")
        if drafted["blocked"]:
            run_turn(
                LEARNER_ID,
                learner_message,
                signal="blocked",
                tutor_reply=drafted["tutor_reply"],
                concept=drafted["concept"],
                session_id=session_id,
            )
            print("This turn was blocked by the safety check. Mastery stays put.\n")
            continue

        correct = ask_score()
        signal = "asking_for_answer" if correct is None else ("correct" if correct else "incorrect")
        result = run_turn(
            LEARNER_ID,
            learner_message,
            signal=signal,
            correct=correct,
            tutor_reply=drafted["tutor_reply"],
            concept=drafted["concept"],
            session_id=session_id,
        )
        print_bkt(result)

        known = known_concept_ids(LEARNER_ID)
        unlocked = unlocked_concepts(known)
        print(f"known: {', '.join(known) or 'none'}")
        print("unlocked: " + (", ".join(item["id"] for item in unlocked) or "none"))
        print()


if __name__ == "__main__":
    main()
