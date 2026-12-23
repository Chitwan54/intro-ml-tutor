"""One tutor turn: safety, memory, concept choice, Grok, then BKT."""

from __future__ import annotations

from typing import Any, Callable

from packages.curriculum.concepts import CONCEPTS
from packages.curriculum.graph import unlocked_concepts
from packages.memory.store import (
    get_mastery,
    list_mastery,
    load_learner_context,
    promote_semantic_memory,
    record_turn,
)
from packages.safety.guard import SAFE_REFUSAL, check_text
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
    check: Callable[..., dict[str, Any]] | None = None,
) -> dict[str, Any]:
    """Choose a concept and get a Socratic reply without writing mastery yet."""
    safety_check = check or check_text
    concept = select_concept(learner_id)
    mastery = get_mastery(learner_id, concept["id"])
    context = load_learner_context(learner_id, concept["id"])

    inbound = safety_check(learner_message, role="user")
    if not inbound["allowed"]:
        return {
            "concept": concept,
            "tutor_reply": SAFE_REFUSAL,
            "prior": mastery,
            "blocked": True,
            "safety": inbound,
        }

    kwargs: dict[str, Any] = {
        "concept": concept,
        "learner_message": learner_message,
        "mastery": mastery,
        "history": context["concept_turns"] or context["recent_turns"],
        "semantic_facts": context["semantic_facts"],
        "last_session_turns": context["last_session_turns"],
    }
    if generate is not None:
        kwargs["generate"] = generate
    tutor_reply = scaffold_reply(**kwargs)

    outbound = safety_check(
        tutor_reply,
        role="assistant",
        user_message=learner_message,
    )
    if not outbound["allowed"]:
        tutor_reply = SAFE_REFUSAL

    return {
        "concept": concept,
        "tutor_reply": tutor_reply,
        "prior": mastery,
        "blocked": not outbound["allowed"],
        "safety": outbound if not outbound["allowed"] else inbound,
    }


def run_turn(
    learner_id: str,
    learner_message: str,
    *,
    signal: str | None = None,
    correct: bool | None = None,
    generate: Callable[[str, str], str] | None = None,
    classify: Callable[..., dict[str, Any]] | None = None,
    check: Callable[..., dict[str, Any]] | None = None,
    tutor_reply: str | None = None,
    concept: dict[str, str] | None = None,
    session_id: str | None = None,
) -> dict[str, Any]:
    """Run one Socratic turn. If `signal` is omitted, LangGraph classifies it."""
    if signal is None and tutor_reply is None and concept is None:
        from packages.tutor.graph import run_policy_turn

        result = run_policy_turn(
            learner_id,
            learner_message,
            session_id=session_id,
            generate=generate,
            classify=classify,
            check=check,
        )
        return {
            "concept": result["concept"],
            "tutor_reply": result["tutor_reply"],
            "prior": result["prior"],
            "mastery": result["mastery"],
            "p_observation": result["p_observation"],
            "posterior": result["posterior"],
            "turn_id": result["turn_id"],
            "scored": result["scored"],
            "correct": result["correct"],
            "blocked": result["blocked"],
            "semantic_facts": result["semantic_facts"],
            "signal": result["signal"],
            "signal_rationale": result.get("signal_rationale"),
            "path": result.get("path", []),
        }

    if signal is None:
        raise RuntimeError("signal is required when replaying a drafted turn.")

    blocked = False
    if tutor_reply is None or concept is None:
        drafted = draft_reply(
            learner_id,
            learner_message,
            generate=generate,
            check=check,
        )
        concept = drafted["concept"]
        tutor_reply = drafted["tutor_reply"]
        blocked = bool(drafted["blocked"])

    if blocked:
        correct = None
        signal = "blocked"

    stored = record_turn(
        learner_id=learner_id,
        concept_id=concept["id"],
        learner_message=learner_message,
        tutor_reply=tutor_reply,
        signal=signal,
        correct=bool(correct),
        update_bkt=correct is not None,
        session_id=session_id,
    )
    facts = promote_semantic_memory(learner_id)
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
        "blocked": blocked,
        "semantic_facts": facts,
        "signal": signal,
    }
