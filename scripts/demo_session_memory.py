#!/usr/bin/env python3
"""Close one session, then show the summary a new session would load."""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from packages.curriculum.graph import seed_curriculum
from packages.memory.db import connect
from packages.memory.store import (
    create_learner,
    end_session,
    init_schema,
    load_learner_context,
    start_session,
)
from packages.tutor.policy import build_user_prompt
from packages.tutor.turn import run_turn, select_concept

LEARNER_ID = "learner_memory"


def fake_generate(_system_prompt: str, _user_prompt: str) -> str:
    return "What does a program look at when it learns from examples?"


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
    create_learner(LEARNER_ID, "Memory Demo")
    reset_learner(LEARNER_ID)

    first = start_session(LEARNER_ID)
    print(f"session 1: {first}")
    for message in ("Just tell me what ML is.", "Please give me the definition."):
        result = run_turn(
            LEARNER_ID,
            message,
            signal="asking_for_answer",
            generate=fake_generate,
            session_id=first,
        )
        print(f"  learner: {message}")
        print(f"  tutor: {result['tutor_reply']}")
    end_session(first)
    print("session 1 closed")

    second = start_session(LEARNER_ID)
    concept = select_concept(LEARNER_ID)
    context = load_learner_context(LEARNER_ID, concept["id"])
    print(f"\nsession 2: {second}")
    print("semantic summary:")
    for fact in context["semantic_facts"]:
        print(f"  - {fact['kind']}: {fact['summary']} (n={fact['evidence_count']})")
    print("last session turns:")
    for turn in context["last_session_turns"]:
        print(f"  - {turn['learner_message']}")

    prompt = build_user_prompt(
        concept,
        "I'm back. Where were we?",
        result["mastery"],
        history=context["concept_turns"],
        semantic_facts=context["semantic_facts"],
        last_session_turns=context["last_session_turns"],
    )
    print("\nsession-start prompt:")
    print(prompt)
    end_session(second)


if __name__ == "__main__":
    main()
