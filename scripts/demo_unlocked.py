#!/usr/bin/env python3
"""Show unlocked concepts for a learner who knows only the first node."""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from packages.curriculum.graph import unlocked_concepts


def main() -> None:
    known = ["what_is_ml"]
    unlocked = unlocked_concepts(known)
    print(f"known: {', '.join(known)}")
    print("unlocked:")
    for concept in unlocked:
        print(f"  - {concept['id']}: {concept['title']}")


if __name__ == "__main__":
    main()
