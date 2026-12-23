"""One tutor turn: pick an unlocked concept, ask Grok, optionally score with BKT."""

from __future__ import annotations

from typing import Any, Callable

from packages.curriculum.concepts import CONCEPTS
from packages.curriculum.graph import unlocked_concepts
from packages.memory.store import get_mastery, list_mastery, list_turns, record_turn
from packages.tutor.policy import scaffold_reply

KNOWN_THRESHOLD = 0.40
CONCEPT_BY_ID = {concept["id"]: concept for concept in CONCEPTS}


def known_concept_ids(learner_id: str, threshold: float = KNOWN_THRESHOLD) -> list[str]:
    return [
        concept_id
        for concept_id, p_knows in list_mastery(learner_id).items()
        if p_knows >= threshold
    ]


def select_concept(learner_id: str) -> dict[str, str]:
    """Pick the unlocked concept with the lowest mastery."""
    unlocked = unlocked_concepts(known_concept_ids(learner_id))
    if not unlocked:
        raise RuntimeError("No unlocked concepts remain for this learner.")

    ranked = sorted(
        unlocked,
        key=lambda item: (get_mastery(learner_id, item["id"]), item["id"]),
    )
    chosen = ranked[0]
    concept = CONCEPT_BY_ID[chosen["id"]]
    return {
        "id": concept["id"],
        "title": concept["title"],
        "summary": concept["summary"],
    }


def draft_reply(
    learner_id: str,
    learner_message: str,
    generate: Callable[[str, str], str] | None = None,
) -> dict[str, Any]:
    """Choose a concept and get a Socratic reply without writing mastery yet."""
    concept = select_concept(learner_id)
    mastery = get_mastery(learner_id, concept["id"])
    history = [
        turn for turn in list_turns(learner_id) if turn["concept_id"] == concept["id"]
    ]
    kwargs: dict[str, Any] = {
        "concept": concept,
        "learner_message": learner_message,
        "mastery": mastery,
        "history": history,
    }
    if generate is not None:
        kwargs["generate"] = generate
    return {
        "concept": concept,
        "tutor_reply": scaffold_reply(**kwargs),
        "prior": mastery,
    }


def run_turn(
    learner_id: str,
    learner_message: str,
    *,
    signal: str,
    correct: bool | None = None,
    generate: Callable[[str, str], str] | None = None,
    tutor_reply: str | None = None,
    concept: dict[str, str] | None = None,
) -> dict[str, Any]:
    """Run one Socratic turn. Score with BKT only when `correct` is provided."""
    if tutor_reply is None or concept is None:
        drafted = draft_reply(learner_id, learner_message, generate=generate)
        concept = drafted["concept"]
        tutor_reply = drafted["tutor_reply"]

    stored = record_turn(
        learner_id=learner_id,
        concept_id=concept["id"],
        learner_message=learner_message,
        tutor_reply=tutor_reply,
        signal=signal,
        correct=bool(correct),
        update_bkt=correct is not None,
    )
    return {
        "concept": concept,
        "tutor_reply": tutor_reply,
        "prior": stored["prior"],
        "mastery": stored["mastery"],
        "p_observation": stored["p_observation"],
        "posterior": stored["posterior"],
        "turn_id": stored["turn_id"],
        "scored": correct is not None,
        "correct": correct,
    }
