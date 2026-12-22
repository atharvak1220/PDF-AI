"""Ask Gemini a question using retrieved document excerpts as context."""

import os

import requests
from dotenv import load_dotenv

load_dotenv()

GEMINI_URL = (
    "https://generativelanguage.googleapis.com/v1beta/"
    "models/gemini-3.5-flash-lite:generateContent"
)

API_KEY = os.getenv("GEMINI_API_KEY")


def ask_question(user_prompt, context_text):
    """Send the question plus excerpt context to Gemini and return its answer."""
    if not user_prompt.strip():
        raise ValueError("A question is required.")

    if not context_text.strip():
        raise ValueError("Document context is required.")

    if not API_KEY:
        raise ValueError(
            "GEMINI_API_KEY is not set. Add it to your .env file."
        )

    # The prompt keeps the model grounded in the retrieved excerpts so it
    # does not invent answers from outside the document.
    prompt = f"""Use the document excerpts below to answer the user's question.
Answer using only the information in the excerpts.
If the answer is not in the excerpts, say clearly that the document does not contain it.
When possible, mention the page number from the excerpt label.

User's question:
{user_prompt}

Document excerpts:
---
{context_text}
---
"""

    try:
        response = requests.post(
            GEMINI_URL,
            headers={
                "Content-Type": "application/json",
                "x-goog-api-key": API_KEY,
            },
            json={
                "contents": [
                    {"parts": [{"text": prompt}]}
                ]
            },
            timeout=(10, 60),
        )

        response.raise_for_status()

    except requests.RequestException as error:
        raise RuntimeError(
            f"Gemini request failed: {error}"
        ) from error

    result = response.json()

    try:
        return result["candidates"][0]["content"]["parts"][0]["text"]

    except (KeyError, IndexError, TypeError) as error:
        raise RuntimeError(
            f"Unexpected Gemini response: {result}"
        ) from error
