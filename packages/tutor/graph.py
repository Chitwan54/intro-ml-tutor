"""LangGraph tutor policy: one learner turn at a time."""

from __future__ import annotations

from typing import Any, Callable, TypedDict

from langgraph.graph import END, START, StateGraph

from packages.memory.store import (
    get_mastery,
    load_learner_context,
    promote_semantic_memory,
    record_turn,
)
from packages.safety.guard import SAFE_REFUSAL, check_text
from packages.tutor.policy import scaffold_reply
from packages.tutor.signal import classify_signal, scored_correct
from packages.tutor.turn import select_concept


class TurnState(TypedDict, total=False):
    learner_id: str
    learner_message: str
    session_id: str | None
    generate: Callable[[str, str], str]
    classify: Callable[..., dict[str, Any]]
    check: Callable[..., dict[str, Any]]
    concept: dict[str, str]
    mastery: float
    prior: float
    context: dict[str, Any]
    blocked: bool
    safety: dict[str, Any]
    signal: str
    signal_rationale: str | None
    tutor_reply: str
    scored: bool
    correct: bool | None
    p_observation: float | None
    posterior: float | None
    turn_id: int
    semantic_facts: list[dict[str, Any]]
    path: list[str]


def _mark(state: TurnState, node: str) -> list[str]:
    return [*state.get("path", []), node]


def select_concept_node(state: TurnState) -> dict[str, Any]:
    concept = select_concept(state["learner_id"])
    mastery = get_mastery(state["learner_id"], concept["id"])
    context = load_learner_context(state["learner_id"], concept["id"])
    return {
        "concept": concept,
        "mastery": mastery,
        "prior": mastery,
        "context": context,
        "path": _mark(state, "select_concept"),
    }


def safety_in_node(state: TurnState) -> dict[str, Any]:
    check = state.get("check") or check_text
    inbound = check(state["learner_message"], role="user")
    update: dict[str, Any] = {
        "safety": inbound,
        "path": _mark(state, "safety_in"),
    }
    if not inbound["allowed"]:
        update.update(
            {
                "blocked": True,
                "signal": "blocked",
                "tutor_reply": SAFE_REFUSAL,
            }
        )
    else:
        update["blocked"] = False
    return update


def route_after_safety_in(state: TurnState) -> str:
    return "update_mastery" if state.get("blocked") else "read_signal"


def read_signal_node(state: TurnState) -> dict[str, Any]:
    history = state["context"]["concept_turns"] or state["context"]["recent_turns"]
    classify = state.get("classify")
    if classify is None:
        kwargs: dict[str, Any] = {
            "concept": state["concept"],
            "learner_message": state["learner_message"],
            "history": history,
        }
        if state.get("generate") is not None:
            kwargs["generate"] = state["generate"]
        result = classify_signal(**kwargs)
    else:
        result = classify(
            concept=state["concept"],
            learner_message=state["learner_message"],
            history=history,
        )
    return {
        "signal": result["signal"],
        "signal_rationale": result.get("rationale"),
        "path": _mark(state, "read_signal"),
    }


def scaffold_node(state: TurnState) -> dict[str, Any]:
    context = state["context"]
    kwargs: dict[str, Any] = {
        "concept": state["concept"],
        "learner_message": state["learner_message"],
        "mastery": state["mastery"],
        "history": context["concept_turns"] or context["recent_turns"],
        "semantic_facts": context["semantic_facts"],
        "last_session_turns": context["last_session_turns"],
        "signal": state["signal"],
    }
    if state.get("generate") is not None:
        kwargs["generate"] = state["generate"]
    return {
        "tutor_reply": scaffold_reply(**kwargs),
        "path": _mark(state, "scaffold"),
    }


def safety_out_node(state: TurnState) -> dict[str, Any]:
    check = state.get("check") or check_text
    outbound = check(
        state["tutor_reply"],
        role="assistant",
        user_message=state["learner_message"],
    )
    update: dict[str, Any] = {
        "safety": outbound if not outbound["allowed"] else state.get("safety"),
        "path": _mark(state, "safety_out"),
    }
    if not outbound["allowed"]:
        update.update(
            {
                "blocked": True,
                "signal": "blocked",
                "tutor_reply": SAFE_REFUSAL,
            }
        )
    return update


def update_mastery_node(state: TurnState) -> dict[str, Any]:
    signal = state.get("signal") or "blocked"
    blocked = bool(state.get("blocked"))
    correct = None if blocked else scored_correct(signal)
    stored = record_turn(
        learner_id=state["learner_id"],
        concept_id=state["concept"]["id"],
        learner_message=state["learner_message"],
        tutor_reply=state["tutor_reply"],
        signal=signal,
        correct=bool(correct),
        update_bkt=correct is not None,
        session_id=state.get("session_id"),
    )
    facts = promote_semantic_memory(state["learner_id"])
    return {
        "prior": stored["prior"],
        "mastery": stored["mastery"],
        "p_observation": stored["p_observation"],
        "posterior": stored["posterior"],
        "turn_id": stored["turn_id"],
        "scored": correct is not None,
        "correct": correct,
        "blocked": blocked,
        "semantic_facts": facts,
        "path": _mark(state, "update_mastery"),
    }


def build_tutor_graph():
    graph = StateGraph(TurnState)
    graph.add_node("select_concept", select_concept_node)
    graph.add_node("safety_in", safety_in_node)
    graph.add_node("read_signal", read_signal_node)
    graph.add_node("scaffold", scaffold_node)
    graph.add_node("safety_out", safety_out_node)
    graph.add_node("update_mastery", update_mastery_node)
    graph.add_edge(START, "select_concept")
    graph.add_edge("select_concept", "safety_in")
    graph.add_conditional_edges(
        "safety_in",
        route_after_safety_in,
        {
            "read_signal": "read_signal",
            "update_mastery": "update_mastery",
        },
    )
    graph.add_edge("read_signal", "scaffold")
    graph.add_edge("scaffold", "safety_out")
    graph.add_edge("safety_out", "update_mastery")
    graph.add_edge("update_mastery", END)
    return graph.compile()


TUTOR_GRAPH = build_tutor_graph()


def run_policy_turn(
    learner_id: str,
    learner_message: str,
    *,
    session_id: str | None = None,
    generate: Callable[[str, str], str] | None = None,
    classify: Callable[..., dict[str, Any]] | None = None,
    check: Callable[..., dict[str, Any]] | None = None,
) -> dict[str, Any]:
    """Run one LangGraph tutor turn and return the final state."""
    payload: TurnState = {
        "learner_id": learner_id,
        "learner_message": learner_message,
        "session_id": session_id,
        "path": [],
    }
    if generate is not None:
        payload["generate"] = generate
    if classify is not None:
        payload["classify"] = classify
    if check is not None:
        payload["check"] = check
    return dict(TUTOR_GRAPH.invoke(payload))
