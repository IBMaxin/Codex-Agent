# Copilot Instructions — Codex Agent

Brief, actionable guidance for an AI coding assistant to be productive in this repository.

1) Purpose — high level
- This repo contains an "agentic scaffold": declarative agent configs plus dual runtimes (TypeScript and Python) and a supervisor router that dispatches sub-agents.

2) Big-picture architecture (what to inspect first)
- Supervisor / routing: [src/agentic-scaffold/runtime/supervisor.ts](src/agentic-scaffold/runtime/supervisor.ts) and [src/agentic-scaffold/python/runtime/supervisor.py](src/agentic-scaffold/python/runtime/supervisor.py). Changes here affect dispatching across runtimes.
- Runtimes: TypeScript runtime lives under [src/agentic-scaffold/runtime](src/agentic-scaffold/runtime) (CLI entry `index.ts`), Python runtime under [src/agentic-scaffold/python/runtime](src/agentic-scaffold/python/runtime) (`main.py`, `runner.py`).
- Declarative agent data: [src/agentic-scaffold/agents](src/agentic-scaffold/agents), [src/agentic-scaffold/personas](src/agentic-scaffold/personas), [src/agentic-scaffold/examples](src/agentic-scaffold/examples).

3) Key files & quick reference
- Prompt loading: [src/agentic-scaffold/runtime/loaders.ts](src/agentic-scaffold/runtime/loaders.ts) and [src/agentic-scaffold/python/runtime/loaders.py](src/agentic-scaffold/python/runtime/loaders.py).
- LLM adapters: [src/agentic-scaffold/runtime/llm.ts](src/agentic-scaffold/runtime/llm.ts) and [src/agentic-scaffold/python/runtime/llm.py](src/agentic-scaffold/python/runtime/llm.py).
- TypeScript CLI: [src/agentic-scaffold/runtime/index.ts](src/agentic-scaffold/runtime/index.ts).

4) How to run locally (concrete examples)
- TypeScript quick run (node + tsx):

```bash
cd src/agentic-scaffold
npm install
LLM_BACKEND=llama_cpp \
LLAMA_CPP_BIN=/path/to/llama-cli \
LLAMA_CPP_MODEL=/path/to/model.gguf \
node --loader tsx runtime/index.ts "Your prompt"
```

- Python quick run (llama-server backend):

```bash
cd src/agentic-scaffold/python
python -m venv .venv
. .venv/bin/activate
pip install -U pip pytest ruff black bandit
LLM_BACKEND=llama_cpp \
LLAMA_CPP_BASE_URL=http://localhost:8080/v1/chat/completions \
python -m runtime.main "Your prompt"
```

5) Important environment variables
- `LLM_BACKEND`: `llama_cpp` or `openrouter`.
- OpenRouter: `OPENROUTER_API_KEY`, `OPENROUTER_MODEL` (default `openrouter/auto`).
- llama.cpp (TS): `LLAMA_CPP_BIN`, `LLAMA_CPP_MODEL`, `LLAMA_CPP_ARGS`.
- llama.cpp (Python): `LLAMA_CPP_BASE_URL` (server URL) — see `python` README for server run command.

6) Tests, linting, and coverage
- Run Python tests: `PYTHONPATH=. python -m pytest` (integration/security tests use pytest markers `-m integration` / `-m security`).
- Lint & format: `ruff check .` and `black .`.
- Security scan: `bandit -r runtime` in the Python runtime.
- Coverage: enforced via `src/agentic-scaffold/python/pyproject.toml` (85% threshold).

7) Project-specific conventions
- Agents are primarily data-driven: add or change `agents/*.json` (must include `name` and `systemPrompt`) and prefer updating `personas/` and `examples/` for behavior changes.
- Keep business logic in supervisor/router or adapters; avoid scattering routing logic across other modules.
- When updating prompts/templates, mirror changes in both runtimes: edit `loaders.ts` and `loaders.py` or the shared prompt sources.

8) Safe change checklist (for PRs)
- Update `agents/<name>.json` and add matching `personas/<name>.txt` and `examples/<name>.txt` for visible behavior changes.
- Run Python unit/integration tests and smoke-run TS CLI locally.
- If changing routing/dispatch, include a short manual verification snippet (CLI command) in your PR description.

9) Integration points to watch
- External LLM backends: OpenRouter (HTTP) and llama.cpp (local binary or HTTP server). Errors often come from mis-set env vars or wrong endpoint.
- Router configs: `src/agentic-scaffold/python/runtime/router_config.json` may affect per-persona model selection.

10) When to ask humans
- If a change touches `supervisor.*` or LLM adapter code, ask which runtime(s) must be changed and desired routing semantics.

If anything here is unclear or you want a shorter focus (only Python or only TypeScript), reply with which area to prioritize.
