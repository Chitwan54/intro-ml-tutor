"""Postgres connection helpers for learner state."""

from __future__ import annotations

import os

import psycopg
from dotenv import load_dotenv


def connect() -> psycopg.Connection:
    load_dotenv()
    return psycopg.connect(
        host=os.getenv("POSTGRES_HOST", "localhost"),
        port=os.getenv("POSTGRES_PORT", "5432"),
        dbname=os.getenv("POSTGRES_DB", "intro_ml_tutor"),
        user=os.getenv("POSTGRES_USER", "tutor"),
        password=os.getenv("POSTGRES_PASSWORD", "tutor"),
    )
