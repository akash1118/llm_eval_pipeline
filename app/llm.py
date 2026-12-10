"""Gemini integration for the ShopEase support assistant.

STATUS: NOT IMPLEMENTED YET. Student Prompt 1 implements this module.

Design (do not change):
- The system instructions live in ONE file: app/system_prompt.txt.
  Promptfoo reads the same file, so never copy the prompt text into Python.
- The prompt file contains exactly one placeholder: {{question}}.
  Python replaces it with the customer's question, the same way Promptfoo does.
- The whole rendered prompt is sent to Gemini as the request contents,
  matching how Promptfoo sends a plain-text prompt file.
- The model comes from GEMINI_MODEL in .env and must match the provider
  in evals/promptfooconfig.yaml (google:<model-id>).
"""

from pathlib import Path

# Path to the shared prompt, resolved relative to this file so the app
# works no matter which folder it is started from.
PROMPT_PATH = Path(__file__).parent / "system_prompt.txt"

# Default model if GEMINI_MODEL is not set. Must match evals/promptfooconfig.yaml.
DEFAULT_MODEL = "gemini-3.5-flash-lite"


# TODO (Student Prompt 1): load environment variables from .env with python-dotenv.


# TODO (Student Prompt 1): read GEMINI_API_KEY and stop with a clear,
# friendly error message if it is missing. Read GEMINI_MODEL, falling back
# to DEFAULT_MODEL.


def build_prompt(question: str) -> str:
    """Return the shared prompt with {{question}} replaced by the question."""
    # TODO (Student Prompt 1): read PROMPT_PATH and replace "{{question}}".
    raise NotImplementedError("build_prompt() is implemented in Student Prompt 1.")


def ask_shopease(question: str) -> str:
    """Send the rendered prompt to Gemini and return the response text."""
    # TODO (Student Prompt 1):
    # - create a client with the official google-genai SDK
    # - call client.models.generate_content(model=..., contents=build_prompt(question))
    # - return response.text, handling an empty response clearly
    # - catch google.genai.errors.APIError and raise a clear error message
    raise NotImplementedError("ask_shopease() is implemented in Student Prompt 1.")
