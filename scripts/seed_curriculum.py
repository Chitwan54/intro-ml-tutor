#!/usr/bin/env python3
"""Seed the Step 3 intro-ML curriculum graph into Neo4j."""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from packages.curriculum.graph import seed_curriculum


def main() -> None:
    counts = seed_curriculum()
    print(f"seeded {counts['concepts']} concepts and {counts['edges']} prerequisite edges")


if __name__ == "__main__":
    main()
