# Test results

Tested from `integrations/eros-psyche/` with the Stirpes source directory on `PYTHONPATH`:

```text
13 passed
```

Coverage includes exact engine-context matching, exclusion of unscoped history, required daemon attestations, synthesis and independent scope loading, per-sister evidence isolation, Stirpes clade census/transitions, bounded UPGMA fingerprint-similarity trees, evidence-reference validation, human review default, authorized autonomous testing, and writing outcomes through the actual Stirpes recorder.

The repository's configured root test suite also passed independently:

```text
333 passed
```

The optional Eros/Psyche tests are run separately and do not alter the root test configuration or root runtime dependencies.

A standalone wheel was built successfully with the environment's installed build backend. Wheel archive integrity passed, and the wheel installed/imported in an isolated target without importing Stirpes as a mandatory package dependency.

No live LLM, transformer, consulting-daemon, simulation, robotics or autonomous production execution was claimed or performed.
