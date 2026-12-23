"""Classify a learner turn before the tutor replies."""

from __future__ import annotations

import json
import re
from typing import Any, Callable

from packages.tutor.llm import generate_tutor_reply

SIGNALS = (
    "correct",
    "incorrect",
    "partial",
    "stuck",
    "asking_for_answer",
)
SCORED_SIGNALS = {"correct", "incorrect"}

SIGNAL_SYSTEM_PROMPT = """You classify one learner turn in an Intro to Machine Learning tutor.

Return JSON only, with this exact shape:
{"signal": "<label>", "rationale": "<short reason>"}

Allowed labels:
- asking_for_answer: the learner wants the answer and has not attempted one
- stuck: the learner tried or engaged, but cannot proceed
- partial: the learner attempted an answer that is only partly right
- incorrect: the learner attempted an answer that is wrong
- correct: the learner attempted an answer that is right

If the learner asks you to just tell them, use asking_for_answer.
If they say they do not know, use stuck.
Do not mark a non-attempt as incorrect.
"""

_JSON_OBJECT = re.compile(r"\{.*\}", re.DOTALL)


def parse_signal_output(text: str) -> dict[str, Any]:
    raw = text.strip()
    if not raw:
        raise RuntimeError("Signal classifier returned an empty result.")

    match = _JSON_OBJECT.search(raw)
    if not match:
        raise RuntimeError(f"Signal classifier returned an unexpected result: {raw[:200]}")

    try:
        payload = json.loads(match.group(0))
    except json.JSONDecodeError as exc:
        raise RuntimeError("Signal classifier returned invalid JSON.") from exc

    signal = str(payload.get("signal", "")).strip()
    if signal not in SIGNALS:
        raise RuntimeError(f"Signal classifier returned an unknown label: {signal}")
    return {"signal": signal, "rationale": payload.get("rationale")}


def build_signal_prompt(
    concept: dict[str, str],
    learner_message: str,
    history: list[dict[str, Any]] | None = None,
) -> str:
    last_tutor = "none yet"
    if history:
        last_tutor = history[-1]["tutor_reply"]
    return "\n".join(
        [
            f"Current concept: {concept['title']} ({concept['id']})",
            f"Concept summary: {concept['summary']}",
            f"Last tutor reply: {last_tutor}",
            f"Learner message: {learner_message}",
        ]
    )


def classify_signal(
    concept: dict[str, str],
    learner_message: str,
    history: list[dict[str, Any]] | None = None,
    generate: Callable[[str, str], str] = generate_tutor_reply,
) -> dict[str, Any]:
    prompt = build_signal_prompt(concept, learner_message, history)
    return parse_signal_output(generate(SIGNAL_SYSTEM_PROMPT, prompt))


def scored_correct(signal: str) -> bool | None:
    if signal == "correct":
        return True
    if signal == "incorrect":
        return False
    return None
