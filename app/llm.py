"""Gemini integration for the ShopEase support assistant.

Design:
- The system instructions live in ONE file: app/system_prompt.txt.
  Promptfoo reads the same file, so the prompt text is never copied into Python.
- The prompt file contains exactly one placeholder: {{question}}.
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
from google.genai import errors as genai_errors

# Path to the shared prompt, resolved relative to this file so the app
# works no matter which folder it is started from.
PROMPT_PATH = Path(__file__).parent / "system_prompt.txt"

# Default model if GEMINI_MODEL is not set. Must match evals/promptfooconfig.yaml.
DEFAULT_MODEL = "gemini-3.5-flash-lite"

# Load variables from .env (repository root) into the environment.
load_dotenv(Path(__file__).parent.parent / ".env")


class ConfigError(Exception):
    """Raised when required local configuration (such as the API key) is missing."""


class LLMError(Exception):
    """Raised when the Gemini API call fails or returns no usable answer."""


def get_api_key() -> str:
    """Return GEMINI_API_KEY or raise a friendly ConfigError."""
    api_key = os.getenv("GEMINI_API_KEY", "").strip()
    if not api_key:
        raise ConfigError(
            "GEMINI_API_KEY is not set. Copy .env.example to .env, add your "
            "Gemini API key there (https://aistudio.google.com/apikey) and try again."
        )
    return api_key


def get_model() -> str:
    """Return GEMINI_MODEL, falling back to DEFAULT_MODEL when empty or unset."""
    return os.getenv("GEMINI_MODEL", "").strip() or DEFAULT_MODEL


def build_prompt(question: str) -> str:
    """Return the shared prompt with {{question}} replaced by the question."""
    template = PROMPT_PATH.read_text(encoding="utf-8")
    return template.replace("{{question}}", question)


def ask_shopease(question: str) -> str:
    """Send the rendered prompt to Gemini and return the response text."""
    client = genai.Client(api_key=get_api_key())
    try:
        response = client.models.generate_content(
            model=get_model(),
            contents=build_prompt(question),
        )
    except genai_errors.APIError as exc:
        raise LLMError(f"Gemini API error ({exc.code}): {exc.message}") from exc
    except Exception as exc:  # network failures, timeouts, etc.
        raise LLMError(f"Could not reach the Gemini API: {exc}") from exc

    text = (response.text or "").strip()
    if not text:
        raise LLMError("Gemini returned an empty response. Please try again.")
    return text
