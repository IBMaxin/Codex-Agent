---
name: code-optimizer
description: Optimize code for speed or memory while preserving behavior, primarily for Python and TypeScript. Use when asked to speed up functions, reduce memory usage, improve performance hotspots, or refactor performance-sensitive code; follow existing tooling with ruff, black, and bandit for Python.
---

# Code Optimizer

## Quick start

- Confirm constraints: identical outputs, stability, and tooling (ruff/black/bandit for Python).
- Identify the hot path or largest allocations; ask for profiling data if available.
- Apply the smallest safe change that delivers the gain; avoid behavior changes.
- Validate with tests and tooling; call out any unverified assumptions.

## Workflow

1) Restate the performance goal and invariants (speed, memory, or both).
2) Locate hotspots by reading call paths and data sizes; prefer algorithmic wins over micro-opts.
3) Make targeted edits with clear reasoning and minimal scope.
4) Guard correctness: preserve interfaces, side effects, and error behavior.
5) Recommend verification: run tests, and for Python run `ruff`, `black`, `bandit`.

## Language guidance

- For Python, follow `references/python.md`.
- For TypeScript, follow `references/typescript.md`.

## Output expectations

- Provide a brief before/after explanation with measured or expected impact.
- List any tradeoffs (readability, memory vs CPU, startup cost).
- If you cannot run benchmarks, state that results are estimated and suggest how to measure.
