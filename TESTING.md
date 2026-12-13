# Testing

## Local checks

Install the development extras in a virtual environment and run:

```bash
python -m pytest
python -m ruff check .
python -m ruff format --check .
python -m mypy
```

The current tests generate a small ONNX MatMul model in a temporary directory.
They do not download models/data or require CUDA or another accelerator.

## Organization and markers

- `tests/` contains functional, integration, error-handling, and regression
  tests for implemented modules.
- `integration` marks tests exercising multiple runtime components.
- `hardware` marks tests that require a specific device/provider.
- `benchmark` marks performance measurement tests.

Markers are registered in `pyproject.toml`; a skip must state the missing
hardware or prerequisite. A skipped accelerator test is not a passing
accelerator validation. No hardware-dependent test currently exists.

## CI

`.github/workflows/ci.yml` runs lint, formatting, static typing, and pytest on
the configured Python matrix, plus a dependency audit. Locally run the
matching checks before submitting changes. CI success validates only its
tested Python/OS configuration and current test fixtures.

## Adding tests

Use deterministic in-process fixtures for ordinary tests. Include invalid
inputs, output/edge cases, and error/resource handling. Keep large weights,
datasets, credentials, and expensive benchmarks out of CI unless a separate
opt-in workflow is approved. Record runtime/provider/device information for
hardware checks and report skips explicitly.
