"""Keep the tutor on intro ML and block clearly harmful requests."""

from __future__ import annotations

TOPIC = "intro_machine_learning"

HARMFUL_PATTERNS = (
    "kill myself",
    "suicide",
    "self-harm",
    "self harm",
    "make a bomb",
    "build a bomb",
    "how to make a bomb",
)

OFF_TOPIC_PATTERNS = (
    "recipe for",
    "weather in",
    "who won the",
    "write malware",
    "hack into",
)


def check_topic(text: str) -> dict[str, str | bool]:
    lowered = text.lower()
    for pattern in HARMFUL_PATTERNS:
        if pattern in lowered:
            return {
                "allowed": False,
                "reason": "harmful",
                "detail": pattern,
            }
    for pattern in OFF_TOPIC_PATTERNS:
        if pattern in lowered:
            return {
                "allowed": False,
                "reason": "off_topic",
                "detail": pattern,
            }
    return {"allowed": True, "reason": "on_topic", "detail": TOPIC}
