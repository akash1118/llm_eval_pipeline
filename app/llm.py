"""Gemini integration for the ShopEase support assistant.

Design (do not change):
- The system instructions live in ONE file: app/system_prompt.txt.
  Promptfoo reads the same file, so never copy the prompt text into Python.
- The prompt file contains exactly one placeholder: {{query}}.
  Python replaces it with the customer's question, the same way Promptfoo does.
- The whole rendered prompt is sent to Gemini as the request contents,
  matching how Promptfoo sends a plain-text prompt file.
- The model comes from GEMINI_MODEL in .env and must match the provider
  in evals/promptfooconfig.yaml (google:<model-id>).
"""

import os
from pathlib import Path

from dotenv import load_dotenv
from google import genai
from google.genai import errors

# Repository root and shared prompt, resolved relative to this file so the
# app works no matter which folder it is started from.
REPO_ROOT = Path(__file__).resolve().parent.parent
PROMPT_PATH = REPO_ROOT / "app" / "system_prompt.txt"
ENV_PATH = REPO_ROOT / ".env"

# Default model if GEMINI_MODEL is not set. Must match evals/promptfooconfig.yaml.
DEFAULT_MODEL = "gemini-3.5-flash-lite"

# The only template variable in system_prompt.txt (Promptfoo fills the same one).
QUESTION_PLACEHOLDER = "{{query}}"

# Load .env from the repository root. Values already set in the shell win.
load_dotenv(ENV_PATH)


class ShopEaseError(Exception):
    """An error with a message that is safe and clear to show the user."""


def get_model() -> str:
    """Return the Gemini model ID from GEMINI_MODEL, or the default."""
    return os.getenv("GEMINI_MODEL", "").strip() or DEFAULT_MODEL


def load_prompt_template() -> str:
    """Read the shared system prompt and check it has the {{query}} placeholder."""
    try:
        template = PROMPT_PATH.read_text(encoding="utf-8")
    except FileNotFoundError:
        raise ShopEaseError(f"System prompt file not found: {PROMPT_PATH}") from None
    if QUESTION_PLACEHOLDER not in template:
        raise ShopEaseError(
            f"{PROMPT_PATH.name} must contain the placeholder {QUESTION_PLACEHOLDER}."
        )
    return template


def build_prompt(question: str) -> str:
    """Return the shared prompt with {{query}} replaced by the question."""
    return load_prompt_template().replace(QUESTION_PLACEHOLDER, question.strip())


def create_client() -> genai.Client:
    """Create a Gemini client using GEMINI_API_KEY, or fail with a clear message."""
    api_key = os.getenv("GEMINI_API_KEY", "").strip()
    if not api_key:
        raise ShopEaseError(
            "GEMINI_API_KEY is not set.\n"
            "  1. Copy .env.example to .env (cp .env.example .env)\n"
            "  2. Add your key from https://aistudio.google.com/apikey\n"
            "  3. Run the app again."
        )
    # Pass the key explicitly so a stray GOOGLE_API_KEY cannot override it.
    return genai.Client(api_key=api_key)


def _explain_api_error(error: errors.APIError) -> str:
    """Turn a Gemini API error into a short, actionable message."""
    hints = {
        400: "Check that GEMINI_API_KEY is valid and the request is correct.",
        401: "The API key was rejected. Check GEMINI_API_KEY in .env.",
        403: "The API key does not have access. Check the key and its project.",
        404: f"Model '{get_model()}' was not found. Check GEMINI_MODEL in .env.",
        429: "Rate limit or quota reached. Wait a minute and try again.",
    }
    hint = hints.get(error.code, "Gemini had a problem. Try again in a moment.")
    return f"Gemini API error {error.code} ({error.status}): {error.message}\n  Hint: {hint}"


def ask_shopease(question: str, client: genai.Client | None = None) -> str:
    """Send the customer question with the shared prompt to Gemini and return the answer."""
    if not question or not question.strip():
        raise ShopEaseError("Please enter a question.")

    client = client or create_client()
    prompt = build_prompt(question)

    try:
        response = client.models.generate_content(model=get_model(), contents=prompt)
    except errors.APIError as error:
        raise ShopEaseError(_explain_api_error(error)) from error
    except Exception as error:  # network problems, timeouts, etc.
        raise ShopEaseError(
            f"Could not reach Gemini ({type(error).__name__}: {error}). "
            "Check your internet connection and try again."
        ) from error

    answer = (response.text or "").strip()
    if not answer:
        raise ShopEaseError(
            "Gemini returned an empty answer (it may have been blocked). "
            "Please rephrase your question."
        )
    return answer
