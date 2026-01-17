# Agentic Scaffold

End-to-end minimal agent framework with sub-agents, personas, examples, and a supervisor router. Includes both TypeScript and Python runtimes.

## What you get

- TypeScript runtime that can call llama.cpp via CLI or OpenRouter.
- Python runtime that calls a llama.cpp HTTP server or OpenRouter.
- Supervisor router that dispatches tasks to sub-agents.
- Tests + linting hooks for Python.

## Layout

- `agents/`, `personas/`, `examples/`: agent configs, style guides, and few-shot examples.
- `runtime/`: TypeScript runner + LLM backends.
- `python/`: Python runner + tests + tooling.

## Prerequisites

- Node.js 20+ (for `fetch` in TypeScript).
- Python 3.10+.
- A GGUF model for llama.cpp (3B–4B Q4 recommended for low RAM).

## Install llama.cpp (CPU-only)

```bash
git clone https://github.com/ggml-org/llama.cpp
cd llama.cpp
cmake -S . -B build -DCMAKE_BUILD_TYPE=Release
cmake --build build -j
```

## Run llama.cpp as HTTP server (for Python)

```bash
./build/bin/llama-server -m /path/to/model.gguf -c 2048 -t 4 --host 127.0.0.1 --port 8080
```

This exposes `http://localhost:8080/v1/chat/completions`.

## Quick start (TypeScript)

```bash
cd agentic-scaffold
npm install
LLM_BACKEND=llama_cpp \
LLAMA_CPP_BIN=/path/to/llama-cli \
LLAMA_CPP_MODEL=/path/to/model.gguf \
node --loader tsx runtime/index.ts "Plan a refactor"
```

## Quick start (Python)

```bash
cd agentic-scaffold/python
python -m venv .venv
. .venv/bin/activate
pip install -U pip pytest ruff black bandit
LLM_BACKEND=llama_cpp \
LLAMA_CPP_BASE_URL=http://localhost:8080/v1/chat/completions \
python -m runtime.main "Plan a refactor"
```

## OpenRouter example (TypeScript)

```bash
LLM_BACKEND=openrouter \
OPENROUTER_API_KEY=your_key \
OPENROUTER_MODEL=openrouter/auto \
node --loader tsx runtime/index.ts "Review this code"
```

## OpenRouter example (Python)

```bash
LLM_BACKEND=openrouter \
OPENROUTER_API_KEY=your_key \
OPENROUTER_MODEL=openrouter/auto \
python -m runtime.main "Review this code"
```

## Environment variables

Common:
- `LLM_BACKEND`: `llama_cpp` or `openrouter`.

OpenRouter:
- `OPENROUTER_API_KEY`: required.
- `OPENROUTER_MODEL`: model id (default `openrouter/auto`).
- `OPENROUTER_BASE_URL`: default `https://openrouter.ai/api/v1/chat/completions`.
- `OPENROUTER_ROUTER_CONFIG`: optional path to a router config for per-persona model selection (Python).
- `OPENROUTER_ROUTER_MODE`: `cost`, `balanced`, or `quality` (default `balanced`).

llama.cpp (TypeScript CLI):
- `LLAMA_CPP_BIN`: path to `llama-cli`.
- `LLAMA_CPP_MODEL`: path to `.gguf` model.
- `LLAMA_CPP_ARGS`: extra args, e.g. `--mmap --threads 4`.

llama.cpp (Python HTTP server):
- `LLAMA_CPP_BASE_URL`: default `http://localhost:8080/v1/chat/completions`.
- `LLAMA_CPP_MODEL`: optional model name used by the server.

## Adding a new agent

1) Create `agents/<name>.json` with `name` and `systemPrompt`.
2) Add optional `personas/<name>.txt` and `examples/<name>.txt`.
3) Update the supervisor keywords if you want auto-routing.

## Python tooling

```bash
PYTHONPATH=. python -m pytest
ruff check .
black .
bandit -r runtime
```

Coverage is enforced at 85% minimum overall and per-file via `pytest-cov` settings in `python/pyproject.toml`.
Integration and security suites use pytest markers: `-m integration` or `-m security`.

## Troubleshooting

- If llama.cpp is slow: use a smaller model (3B–4B Q4), reduce context (`-c 1024`), and keep `--mmap`.
- If OpenRouter errors: verify `OPENROUTER_API_KEY` and model id.
