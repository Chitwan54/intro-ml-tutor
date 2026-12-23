"""Learner state in Postgres: identity, sessions, mastery, and memory.

Every read and write is scoped by learner_id.
"""

from __future__ import annotations

import uuid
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
    session_id: str | None = None,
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
                learner_id, session_id, concept_id, learner_message, tutor_reply,
                signal, correct, mastery_after
            )
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
            RETURNING id
            """,
            (
                learner_id,
                session_id,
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
            SELECT id, session_id, concept_id, learner_message, tutor_reply, signal, correct, mastery_after
            FROM episodic_turns
            WHERE learner_id = %s
            ORDER BY id
            """,
            (learner_id,),
        ).fetchall()
    return [
        {
            "id": int(row[0]),
            "session_id": row[1],
            "concept_id": row[2],
            "learner_message": row[3],
            "tutor_reply": row[4],
            "signal": row[5],
            "correct": bool(row[6]),
            "mastery_after": float(row[7]),
        }
        for row in rows
    ]


def start_session(learner_id: str) -> str:
    session_id = f"ses_{uuid.uuid4().hex[:12]}"
    with connect() as conn:
        conn.execute(
            """
            INSERT INTO sessions (id, learner_id)
            VALUES (%s, %s)
            """,
            (session_id, learner_id),
        )
        conn.commit()
    return session_id


def end_session(session_id: str) -> None:
    with connect() as conn:
        conn.execute(
            """
            UPDATE sessions
            SET ended_at = NOW()
            WHERE id = %s
            """,
            (session_id,),
        )
        conn.commit()


def last_ended_session_id(learner_id: str) -> str | None:
    with connect() as conn:
        row = conn.execute(
            """
            SELECT id
            FROM sessions
            WHERE learner_id = %s AND ended_at IS NOT NULL
            ORDER BY ended_at DESC
            LIMIT 1
            """,
            (learner_id,),
        ).fetchone()
    return None if row is None else str(row[0])


def list_semantic_facts(learner_id: str) -> list[dict[str, Any]]:
    with connect() as conn:
        rows = conn.execute(
            """
            SELECT kind, concept_id, summary, evidence_count
            FROM semantic_facts
            WHERE learner_id = %s
            ORDER BY updated_at DESC, id DESC
            """,
            (learner_id,),
        ).fetchall()
    return [
        {
            "kind": row[0],
            "concept_id": row[1] or None,
            "summary": row[2],
            "evidence_count": int(row[3]),
        }
        for row in rows
    ]


def upsert_semantic_fact(
    learner_id: str,
    kind: str,
    summary: str,
    evidence_count: int,
    concept_id: str = "",
) -> None:
    with connect() as conn:
        conn.execute(
            """
            INSERT INTO semantic_facts (
                learner_id, kind, concept_id, summary, evidence_count, updated_at
            )
            VALUES (%s, %s, %s, %s, %s, NOW())
            ON CONFLICT (learner_id, kind, concept_id, summary)
            DO UPDATE SET
                evidence_count = EXCLUDED.evidence_count,
                updated_at = NOW()
            """,
            (learner_id, kind, concept_id, summary, evidence_count),
        )
        conn.commit()


def promote_semantic_memory(learner_id: str) -> list[dict[str, Any]]:
    """Promote repeated episodic patterns into compact semantic facts."""
    turns = list_turns(learner_id)
    asking = sum(1 for turn in turns if turn["signal"] == "asking_for_answer")
    if asking >= 2:
        upsert_semantic_fact(
            learner_id,
            kind="preference",
            summary="asks for the answer before trying",
            evidence_count=asking,
        )

    misses: dict[str, int] = {}
    for turn in turns:
        if turn["signal"] == "incorrect":
            misses[turn["concept_id"]] = misses.get(turn["concept_id"], 0) + 1
    for concept_id, count in misses.items():
        if count >= 2:
            upsert_semantic_fact(
                learner_id,
                kind="mistake",
                concept_id=concept_id,
                summary=f"repeated misses on {concept_id}",
                evidence_count=count,
            )
    return list_semantic_facts(learner_id)


def load_learner_context(learner_id: str, concept_id: str | None = None) -> dict[str, Any]:
    """Load the cross-session picture a new tutor turn should see."""
    turns = list_turns(learner_id)
    last_session = last_ended_session_id(learner_id)
    last_session_turns = [
        turn for turn in turns if last_session and turn["session_id"] == last_session
    ]
    recent = turns[-6:]
    concept_turns = [
        turn for turn in turns if concept_id and turn["concept_id"] == concept_id
    ][-4:]
    return {
        "mastery": list_mastery(learner_id),
        "semantic_facts": list_semantic_facts(learner_id),
        "last_session_turns": last_session_turns[-4:],
        "recent_turns": recent,
        "concept_turns": concept_turns,
    }
