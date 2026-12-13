# Project state

Last updated: 2026-11-10

## Current snapshot

- **Repository foundation:** architecture, contributor/agent documentation,
  quality configuration, pre-commit hooks, and CI are established and locally
  validated in this change; GitHub-hosted CI matrix execution has not yet been
  observed.
- **Engine architecture:** comparative proposal for vLLM, SGLang,
  TensorRT-LLM, llama.cpp, and ONNX Runtime is documented in
  `ENGINE_ECOSYSTEM.md`; no engine is installed or integrated.
- **Ten-domain architecture:** the ten responsibilities are documented as
  separate ownership domains in `ARCHITECTURE.md`; an initial representative
  framework/vendor research shortlist and evaluation rubric are in
  `ECOSYSTEM_LANDSCAPE.md`. This is not exhaustive repository due diligence or
  a framework selection.
- **Current phase:** architecture and ecosystem research only. Enterprise IoT
  remains an example reference architecture, not a selected product vertical.
  vLLM and other engines are candidates only; no model, engine, target
  hardware, production workload, or benchmark is selected or approved.
- **Implemented module:** ONNX dynamic signed-INT8 quantization and paired CPU
  benchmark via `ai_efficiency.quantization`.
- **Automated validation:** 5 pytest tests passed; Ruff lint and formatting,
  strict mypy, pre-commit config validation, `pyproject.toml`/CI YAML parsing,
  local Markdown-link checks, and dependency audit passed in an isolated
  Python 3.14.4 Linux environment. The audit used pip 26.3 and skipped the
  editable project distribution.
- **Benchmark status:** smoke-measured only on a generated tiny MatMul fixture.
  This is not representative model evidence and establishes no performance
  gain.
- **Not implemented:** general inference runtime, serving/API, routing, GPU or
  other hardware backends, static quantization, additional modalities,
  training, storage, distributed execution, and shared telemetry.
- **External projects:** InferX, UMS, and TrainFlow source is unavailable in
  this workspace; no compatibility is established.
- **Governance:** no project license or contribution terms have been selected.

## Proposed next task

Review the ten-domain architecture and initial ecosystem landscape; identify
priority domains and questions for deeper, repository-level comparison. Any
implementation, model acquisition, engine installation, or benchmark requires
a later bounded workload proposal and explicit approval.

## Validation record

- `python -m pytest -q`: 5 passed.
- `python -m ruff check .`: passed; `python -m ruff format --check .`: 21
  files already formatted.
- `python -m mypy`: passed (3 source files).
- `pre-commit validate-config .pre-commit-config.yaml`: passed.
- Python TOML/YAML parsing and local Markdown-link validation: passed.
- `python -m pip_audit --skip-editable`: no known vulnerabilities found in
  audited installed dependencies after upgrading pip to 26.3.
- GitHub Actions' Python 3.10/3.12/3.14 matrix and hosted security job have not
  run in this workspace.
