# Python Optimization Notes

## Speed

- Prefer algorithmic improvements (reduce complexity, cut nested loops).
- Replace Python loops with built-ins (`sum`, `min`, `any`, `all`, `sorted`) when possible.
- Use local variables for repeated attribute lookups inside tight loops.
- Avoid repeated work; precompute invariant values.
- Favor `list.append` over list concatenation in loops.
- Use generators to avoid materializing large lists when only iterating once.
- Consider `itertools` for efficient iteration patterns.

## Memory

- Stream data instead of loading full datasets into memory.
- Use iterators/generators and chunked processing for large inputs.
- Prefer `array` or `bytes` for dense numeric/byte data when applicable.
- Avoid unnecessary copies; slice views are cheaper than full copies.

## Tooling

- Run `ruff` for linting, `black` for formatting, `bandit` for security checks.
- Keep changes minimal and verify behavior with tests.
