"""Learner state in Postgres: identity, mastery, and episodic turns.

Every read and write is scoped by learner_id.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

from packages.learner.bkt import DEFAULT_PARAMS, update_mastery
from packages.memory.db import connect

SCHEMA_PATH = Path(__file__).with_name("schema.sql")


def init_schema() -> None:
    sql = SCHEMA_PATH.read_text()
    with connect() as conn:
        conn.execute(sql)
        conn.commit()


def create_learner(learner_id: str, display_name: str) -> dict[str, str]:
    with connect() as conn:
        conn.execute(
            """
            INSERT INTO learners (id, display_name)
            VALUES (%s, %s)
            ON CONFLICT (id) DO UPDATE SET display_name = EXCLUDED.display_name
            """,
            (learner_id, display_name),
        )
        conn.commit()
    return {"id": learner_id, "display_name": display_name}


def get_mastery(learner_id: str, concept_id: str) -> float:
    with connect() as conn:
        row = conn.execute(
            """
            SELECT p_knows
            FROM mastery
            WHERE learner_id = %s AND concept_id = %s
            """,
            (learner_id, concept_id),
        ).fetchone()
    if row is None:
        return DEFAULT_PARAMS.initial_mastery
    return float(row[0])


def list_mastery(learner_id: str) -> dict[str, float]:
    with connect() as conn:
        rows = conn.execute(
            """
            SELECT concept_id, p_knows
            FROM mastery
            WHERE learner_id = %s
            ORDER BY concept_id
            """,
            (learner_id,),
        ).fetchall()
    return {row[0]: float(row[1]) for row in rows}


def set_mastery(learner_id: str, concept_id: str, p_knows: float) -> None:
    with connect() as conn:
        conn.execute(
            """
            INSERT INTO mastery (learner_id, concept_id, p_knows, updated_at)
            VALUES (%s, %s, %s, NOW())
            ON CONFLICT (learner_id, concept_id)
            DO UPDATE SET p_knows = EXCLUDED.p_knows, updated_at = NOW()
            """,
            (learner_id, concept_id, p_knows),
        )
        conn.commit()


def record_turn(
    learner_id: str,
    concept_id: str,
    learner_message: str,
    tutor_reply: str,
    signal: str,
    correct: bool,
    update_bkt: bool = True,
) -> dict[str, Any]:
    prior = get_mastery(learner_id, concept_id)
    update = update_mastery(prior, correct=correct) if update_bkt else None
    if update is not None:
        mastery = update.mastery
        set_mastery(learner_id, concept_id, mastery)
    else:
        mastery = prior

    with connect() as conn:
        row = conn.execute(
            """
            INSERT INTO episodic_turns (
                learner_id, concept_id, learner_message, tutor_reply,
                signal, correct, mastery_after
            )
            VALUES (%s, %s, %s, %s, %s, %s, %s)
            RETURNING id
            """,
            (
                learner_id,
                concept_id,
                learner_message,
                tutor_reply,
                signal,
                correct,
                mastery,
            ),
        ).fetchone()
        conn.commit()

    return {
        "turn_id": int(row[0]),
        "learner_id": learner_id,
        "concept_id": concept_id,
        "prior": prior,
        "mastery": mastery,
        "correct": correct if update_bkt else None,
        "p_observation": None if update is None else update.p_observation,
        "posterior": None if update is None else update.posterior,
    }


def list_turns(learner_id: str) -> list[dict[str, Any]]:
    with connect() as conn:
        rows = conn.execute(
            """
            SELECT id, concept_id, learner_message, tutor_reply, signal, correct, mastery_after
            FROM episodic_turns
            WHERE learner_id = %s
            ORDER BY id
            """,
            (learner_id,),
        ).fetchall()
    return [
        {
            "id": int(row[0]),
            "concept_id": row[1],
            "learner_message": row[2],
            "tutor_reply": row[3],
            "signal": row[4],
            "correct": bool(row[5]),
            "mastery_after": float(row[6]),
        }
        for row in rows
    ]
