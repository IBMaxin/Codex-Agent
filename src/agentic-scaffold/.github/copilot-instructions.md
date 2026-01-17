# Copilot Instructions — Agentic Scaffold

Short, actionable guidance for an AI coding assistant working in this repo.

1. Project purpose
- This repo is an end-to-end minimal agent framework with both TypeScript and Python runtimes. See [agentic-scaffold/README.md](agentic-scaffold/README.md) for full context.

2. Major components (big picture)
- `agents/`, `personas/`, `examples/`: declarative agent configs, persona/style guides, and few-shot examples used by the supervisor router.
- `runtime/` (TypeScript): TS runner and LLM backends (CLI llama.cpp or OpenRouter).
- `python/`: Python runner, test suite, and utilities that call a llama.cpp HTTP server or OpenRouter.
- Supervisor: central router that dispatches to sub-agents — changes here affect dispatching and routing logic across both runtimes.

3. Key files to inspect when changing behavior
- Supervisor routing and dispatch: `runtime/supervisor.ts` and `python/runtime/supervisor.py` (or similar files under `runtime/`).
- LLM backends: `runtime/llm.ts` and `python/runtime/llm.py` — these encapsulate OpenRouter vs llama.cpp behavior and environment variables.
- Agent definitions: any `agents/*.json` file — required fields: `name` and `systemPrompt`.
- Examples/personas: `personas/*.txt` and `examples/*.txt` are used for few-shot/style prompts.

4. Common workflows and commands
- TypeScript quick start (local):

  npm install
  LLM_BACKEND=llama_cpp \
  LLAMA_CPP_BIN=/path/to/llama-cli \
  LLAMA_CPP_MODEL=/path/to/model.gguf \
  node --loader tsx runtime/index.ts "Your prompt"

- Python quick start (local llama-server):

  cd python
  python -m venv .venv
  . .venv/bin/activate
  pip install -U pip pytest ruff black bandit
  LLM_BACKEND=llama_cpp \
  LLAMA_CPP_BASE_URL=http://localhost:8080/v1/chat/completions \
  python -m runtime.main "Your prompt"

- Tests and linting (Python):

  PYTHONPATH=. python -m pytest
  ruff check .
  black .
  bandit -r runtime

  Note: coverage is enforced via `python/pyproject.toml` (85% threshold); integration and security tests use pytest markers `-m integration` and `-m security`.

5. Project-specific patterns and conventions
- Agents are declarative JSON files (`agents/*.json`) with `name` and `systemPrompt`. Add a `personas/<name>.txt` and `examples/<name>.txt` for richer behavior.
- Supervisor auto-routing may rely on keywords — inspect the supervisor router before changing agent naming or keywords.
- Keep runtime logic minimal: prefer adding or changing agent configs and personas rather than embedding agent rules into code.

6. Environment and external integrations
- `LLM_BACKEND` selects `llama_cpp` or `openrouter`.
- OpenRouter: requires `OPENROUTER_API_KEY` and `OPENROUTER_MODEL` (default `openrouter/auto`).
- llama.cpp (Python): runs as an HTTP server exposing `/v1/chat/completions` — see README for `llama-server` run command.

7. Small edits guidance (how to make safe changes)
- If changing prompt templates, update both TS and Python runtimes or the shared prompt loader under `python/runtime/loaders.py` and `runtime/loaders.ts`.
- When modifying routing/dispatch, run the Python and TypeScript quick starts with a simple prompt and the test suite (`pytest`) to verify behavior.
- Update or add `agents/*.json` and include matching `personas/` and `examples/` files — prefer data changes over code when adding capabilities.

8. Examples to reference in PRs
- To show end-to-end behavior include: the `agents/<name>.json`, `personas/<name>.txt`, `examples/<name>.txt`, and a short `node` or `python -m runtime.main` command used for manual verification.

9. When to ask the humans
- If unsure which runtime to change (TS vs Python) or when supervisor routing must be altered, ask for the intended deployment (CLI vs server) and which agents should be affected.

10. Feedback
- After applying changes, run Python tests and smoke-run the TypeScript CLI to validate. Ask reviewers to run `python -m runtime.main "smoke test"` and the node quick start.

---
If anything here is unclear or you want a shorter focused version (e.g., only Python runtime instructions), tell me which area to prioritize.
