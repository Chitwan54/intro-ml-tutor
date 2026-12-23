"""Socratic tutor policy.

LangGraph will later run: read_signal → select_concept → scaffold → update_mastery.
Step 5 implements scaffold only: a conversation rule, separate from scoring.
"""

from __future__ import annotations

from typing import Any, Callable

from packages.tutor.llm import generate_tutor_reply

GRAPH_NODES = ("read_signal", "select_concept", "scaffold", "update_mastery")

SOCRATIC_SYSTEM_PROMPT = """You are an Intro to Machine Learning tutor.

Socratic rule:
- Ask first.
- Hint if the learner is stuck.
- Explain only after the learner has attempted an answer.

Stay on the current concept. Keep replies short: one question, or one hint plus one question.
Do not dump a lecture. Do not give the full answer on the first turn.
If the learner asks you to just tell them, ask a guiding question instead.
"""


def build_user_prompt(
    concept: dict[str, str],
    learner_message: str,
    mastery: float,
    history: list[dict[str, Any]] | None = None,
) -> str:
    lines = [
        f"Current concept: {concept['title']} ({concept['id']})",
        f"Concept summary: {concept['summary']}",
        f"Learner mastery P(knows): {mastery:.4f}",
        "",
        "Recent turns:",
    ]
    if history:
        for turn in history[-4:]:
            lines.append(f"- Learner: {turn['learner_message']}")
            lines.append(f"  Tutor: {turn['tutor_reply']}")
    else:
        lines.append("- none yet")
    lines.extend(["", f"Learner message: {learner_message}"])
    return "\n".join(lines)


def scaffold_reply(
    concept: dict[str, str],
    learner_message: str,
    mastery: float,
    history: list[dict[str, Any]] | None = None,
    generate: Callable[[str, str], str] = generate_tutor_reply,
) -> str:
    """Return a Socratic tutor reply for the current concept."""
    user_prompt = build_user_prompt(concept, learner_message, mastery, history)
    reply = generate(SOCRATIC_SYSTEM_PROMPT, user_prompt).strip()
    if not reply:
        raise RuntimeError("Tutor model returned an empty reply.")
    return reply
