"""Bayesian Knowledge Tracing for one concept.

BKT keeps one number per concept: P(knows), the probability the learner
currently knows that skill. After each answer it does two updates:

1. Evidence: revise P(knows) given correct or incorrect.
2. Learning: the attempt itself may teach the skill.
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class BKTParams:
    guess: float = 0.2
    slip: float = 0.1
    learn_rate: float = 0.15
    initial_mastery: float = 0.1

    def __post_init__(self) -> None:
        for name in ("guess", "slip", "learn_rate", "initial_mastery"):
            value = getattr(self, name)
            if not 0.0 <= value <= 1.0:
                raise ValueError(f"{name} must be between 0 and 1, got {value}")


DEFAULT_PARAMS = BKTParams()


@dataclass(frozen=True)
class BKTUpdate:
    prior: float
    correct: bool
    p_observation: float
    posterior: float
    mastery: float


def update_mastery(
    p_knows: float,
    correct: bool,
    params: BKTParams = DEFAULT_PARAMS,
) -> BKTUpdate:
    """Apply one BKT update and return the intermediate values."""
    if not 0.0 <= p_knows <= 1.0:
        raise ValueError(f"p_knows must be between 0 and 1, got {p_knows}")

    p_unknown = 1.0 - p_knows

    if correct:
        p_observation = p_knows * (1.0 - params.slip) + p_unknown * params.guess
        posterior = (p_knows * (1.0 - params.slip)) / p_observation
    else:
        p_observation = p_knows * params.slip + p_unknown * (1.0 - params.guess)
        posterior = (p_knows * params.slip) / p_observation

    mastery = posterior + (1.0 - posterior) * params.learn_rate
    return BKTUpdate(
        prior=p_knows,
        correct=correct,
        p_observation=p_observation,
        posterior=posterior,
        mastery=mastery,
    )
