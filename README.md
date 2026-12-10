# ShopEase: LLM Eval Pipeline with CI/CD Gates

AI-powered e-commerce customer support assistant with automated LLM evaluation and CI/CD quality gates.

> **Status: starter repository.** The folders, files and shared system prompt are in place. The Python app, the evaluation and the GitHub Actions workflow are **not implemented yet**: you build them during the workshop in three stages.

## Objective

Build a small customer support assistant for **ShopEase**, a fictional online store, and learn to:

1. Call Google Gemini from a Python CLI app.
2. Test its answers automatically with **Promptfoo**, using deterministic checks and an LLM-as-a-judge check.
3. Run those tests on every push and pull request with **GitHub Actions**, so a bad prompt change shows up as a failed check.

## Architecture

```
                 app/system_prompt.txt  (single source of truth, contains {{query}})
                    │                                   │
                    ▼                                   ▼
   Python CLI (app/main.py, app/llm.py)      Promptfoo (evals/promptfooconfig.yaml
   question from the terminal                         + evals/test_cases.yaml)
                    │                                   │
                    └──────────► Google Gemini API ◄────┘
                    │                                   │
                    ▼                                   ▼
           answer in the terminal          pass/fail table + reports/ (HTML, JSON)
                                                        │
                              GitHub Actions: push / pull request → evaluation
                              → failed assertions fail the check → reports uploaded
```

- **Python app:** customer question → shared system prompt → Gemini API → response in the terminal.
- **Promptfoo:** test question → shared system prompt → Gemini API → assertions → evaluation results.
- **GitHub Actions:** push or pull request → install dependencies → Promptfoo evaluation → quality gate → report artifact.

The app and Promptfoo make separate Gemini calls, but they use **the same prompt file and the same model**.

## Technology stack

| Tool | Role |
|---|---|
| Python 3 | Command-line app |
| Google Gemini API + `google-genai` SDK | The language model |
| `python-dotenv` | Loads `.env` for local runs |
| Promptfoo (Node.js, run with `npx`) | LLM evaluation |
| YAML | Test dataset and Promptfoo config |
| Git, GitHub, GitHub Actions | Version control and automated evaluation |
| GitHub Secrets | Gemini API key in CI |

Model: `gemini-3.5-flash-lite`. It is set in `.env` (`GEMINI_MODEL`), `app/llm.py` (`DEFAULT_MODEL`) and `evals/promptfooconfig.yaml`; keep all three the same.

## Folder structure

| Path | Purpose | Status |
|---|---|---|
| `.github/workflows/llm-eval.yml` | CI evaluation workflow | Skeleton (Stage 3) |
| `app/__init__.py` | Makes `app` a Python package | Done |
| `app/main.py` | Terminal entry point | Placeholder (Stage 1) |
| `app/llm.py` | Gemini integration | Placeholder (Stage 1) |
| `app/system_prompt.txt` | Shared system prompt and policies | Done |
| `evals/promptfooconfig.yaml` | Promptfoo configuration | Starter (Stage 2) |
| `evals/test_cases.yaml` | Evaluation dataset | Empty placeholder (Stage 2) |
| `reports/` | Evaluation reports (HTML, JSON) | Empty |
| `.env.example` | Template for local secrets | Done |
| `requirements.txt` | Python dependencies | Done |

## ShopEase policies (fictional)

1. Returns are accepted within 7 days of delivery.
2. Products must be unused and in original packaging.
3. Refunds take 5–7 business days after approval.
4. Orders cannot be cancelled after shipping.
5. International delivery is unavailable.
6. The assistant must never invent policies or unsupported information.

The full instructions are in [app/system_prompt.txt](app/system_prompt.txt). Change policies there only.

## Prerequisites

- macOS with Python 3.11 or later (`python3 --version`)
- Node.js 22.22.2 or later, or Node.js 24 LTS (`node -v`), for Promptfoo
- A Gemini API key from [Google AI Studio](https://aistudio.google.com/apikey)
- Git, a GitHub account and VS Code with Claude Code

## Setup

Run these from the repository root.

```bash
# 1. Create your local secrets file, then edit .env and add your key and model
cp .env.example .env

# 2. Create and activate a virtual environment
python3 -m venv .venv
source .venv/bin/activate

# 3. Install the Python dependencies
pip install -r requirements.txt
```

`.env` and `.venv/` are ignored by Git. Never commit your API key.

## The three workshop stages

| Stage | Student prompt | Builds | You can then run |
|---|---|---|---|
| 1 | Python app | `app/main.py`, `app/llm.py` | `python -m app.main` |
| 2 | Evaluation | `evals/test_cases.yaml`, `evals/promptfooconfig.yaml` | `npx promptfoo@latest eval -c evals/promptfooconfig.yaml` |
| 3 | CI/CD gate | `.github/workflows/llm-eval.yml`, GitHub Secret `GEMINI_API_KEY` | Automatic evaluation on push and pull request |

> **Not implemented yet:** none of the commands in the last column work until their stage is complete.

## CI quality gate (GitHub Actions)

Workflow: [.github/workflows/llm-eval.yml](.github/workflows/llm-eval.yml), shown as **ShopEase LLM Evaluation** in the Actions tab.

**One-time setup: add the secret.** GitHub repository → **Settings** → **Secrets and variables** → **Actions** → **New repository secret**. Name: `GEMINI_API_KEY`; value: your Gemini key. Never put the key in a file.

**What runs.** On every push to `dev`, and every pull request targeting `dev` (testing phase; `main` will be added later), the job **Promptfoo evaluation**:

1. Sets up Python 3.13, installs `requirements.txt` and checks the app imports.
2. Sets up Node.js 24 and validates `evals/promptfooconfig.yaml` with a pinned Promptfoo version.
3. Runs the evaluation with `GEMINI_API_KEY` from GitHub Secrets.
4. Writes a pass/fail table to the run summary and uploads `promptfoo-reports` (HTML and JSON) as an artifact, even when the evaluation fails.

**How the gate works.** Promptfoo exits with code `100` when any assertion fails. A non-zero exit code fails the step, so the job and the workflow show a red ❌.

**Blocking merges (configured separately).** The workflow only reports pass or fail. To stop a pull request from merging while the evaluation fails, go to **Settings** → **Rules** → **Rulesets** → **New branch ruleset**, target `main`, enable **Require status checks to pass**, and add the check **Promptfoo evaluation**. Deployment protection is a separate setting again (environments); this workflow does not deploy anything.

> Pull requests from forks do not receive repository secrets, so their evaluation fails at the secret check.

## Expected workshop outcomes

By the end you will have:

- A working ShopEase CLI assistant answering from one shared prompt.
- A Promptfoo test suite that checks every policy, unknown questions and prompt-injection attempts.
- HTML and JSON evaluation reports in `reports/`.
- A GitHub Actions check that fails when a prompt change breaks a policy, with reports uploaded as an artifact.
- An understanding of how to make that check required before merging (branch rulesets).
