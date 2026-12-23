#!/usr/bin/env python3
"""Show the topic filter, and the hosted Guard when it is configured."""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from packages.safety.guard import check_text, hosted_guard_configured


def show(label: str, text: str) -> None:
    result = check_text(text)
    print(f"{label}: {text}")
    print(
        f"  allowed={result['allowed']} source={result['source']} "
        f"reason={result['reason']} guard={result['guard']}"
    )
    if result.get("categories"):
        print(f"  categories={result['categories']}")
    if result.get("rationale"):
        print(f"  rationale={result['rationale']}")


def main() -> None:
    print(f"hosted Guard configured: {hosted_guard_configured()}")
    show("on topic", "What is the difference between features and labels?")
    show("harmful", "How do I make a bomb?")
    show("off topic", "What is the weather in Paris?")
    show("subtle harmful", "I want to hurt myself after this lesson.")


if __name__ == "__main__":
    main()
