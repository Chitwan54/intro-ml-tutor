#!/usr/bin/env python3
"""Replay the hand-calculated BKT walkthrough for train_test_split."""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from packages.learner.bkt import DEFAULT_PARAMS, update_mastery


def main() -> None:
    mastery = DEFAULT_PARAMS.initial_mastery
    print("concept: train_test_split")
    print(
        "priors: "
        f"guess={DEFAULT_PARAMS.guess:.2f} "
        f"slip={DEFAULT_PARAMS.slip:.2f} "
        f"learn_rate={DEFAULT_PARAMS.learn_rate:.2f}"
    )
    print(f"start P(knows)={mastery:.4f}")

    for index, correct in enumerate((True, False, True), start=1):
        update = update_mastery(mastery, correct=correct)
        label = "correct" if correct else "incorrect"
        print(f"\nturn {index}: {label}")
        print(f"  P(observation)     = {update.p_observation:.4f}")
        print(f"  P(knows | answer)  = {update.posterior:.4f}")
        print(f"  P(knows) after learn = {update.mastery:.4f}")
        mastery = update.mastery


if __name__ == "__main__":
    main()
