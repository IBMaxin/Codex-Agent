# TypeScript Optimization Notes

## Speed

- Reduce algorithmic complexity before micro-optimizing.
- Avoid unnecessary object allocations in hot loops.
- Prefer `for`/`for...of` loops over higher-order methods in tight paths.
- Cache repeated property lookups in local variables.
- Avoid repeated JSON serialization; reuse parsed objects when safe.

## Memory

- Avoid retaining large arrays/objects longer than needed.
- Stream/process in chunks when handling large datasets.
- Prefer in-place updates when safe, instead of creating new arrays.

## Tooling

- Run project tests and type checks if available.
- Keep changes small and behavior-preserving.
