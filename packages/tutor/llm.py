"""SpaceXSI / xAI chat client for the tutor.

Adapted from the current quickstart:
https://docs.x.ai/docs/quickstart
"""

from __future__ import annotations

import os

from dotenv import load_dotenv
from xai_sdk import Client
from xai_sdk.chat import system, user

DEFAULT_MODEL = "grok-4.7"


def generate_tutor_reply(system_prompt: str, user_prompt: str) -> str:
    """Send one Socratic tutor request and return the model text."""
    load_dotenv()
    api_key = os.getenv("XAI_API_KEY")
    if not api_key:
        raise RuntimeError("XAI_API_KEY is missing. Add it to .env before calling the tutor.")

    model = os.getenv("XAI_MODEL", DEFAULT_MODEL)
    client = Client(api_key=api_key)
    chat = client.chat.create(model=model, store_messages=False)
    chat.append(system(system_prompt))
    chat.append(user(user_prompt))
    return chat.sample().content
