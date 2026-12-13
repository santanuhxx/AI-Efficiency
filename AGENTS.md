# Instructions for AI coding agents

## Mission

Build a modular, portable AI efficiency project. Correctness, reproducible
measurement, reliability, and broad hardware accessibility take priority over
feature count or unverified speed claims. Read [PROJECT_CONTEXT.md](PROJECT_CONTEXT.md)
for scope and [docs/PROJECT_STATE.md](docs/PROJECT_STATE.md) for the current
implementation snapshot.

## Context loading

Before changing code:

1. Read this file, [docs/AI_AGENT_GUIDE.md](docs/AI_AGENT_GUIDE.md), and
   [docs/PROJECT_STATE.md](docs/PROJECT_STATE.md).
2. Read the relevant module documentation, registry entry, and architecture
   decision. Inspect the target files and their tests before editing.
3. Check current repository status and preserve unrelated user changes.
4. For security review requests, follow the repository security reporting and
   review workflow; do not make a broad audit a reason to expand task scope.

## Architecture and scope

- Implement one bounded, approved capability at a time. The roadmap is not
  blanket authorization to implement every planned domain.
- Do not add placeholder modules, speculative plugin frameworks, or unrelated
  dependencies. Create an abstraction only when a real second implementation
  or a stable boundary requires it.
- Keep model execution, optimization, control decisions, hardware-specific
  code, public interfaces, and observability at the documented boundaries.
- Keep hardware-specific dependencies optional. CPU-only behavior must not
  require CUDA, ROCm, or accelerator libraries.
- Preserve public behavior unless a task explicitly approves a change.
- Do not invent compatibility or integration claims about InferX, UMS, or
  TrainFlow; their source is not in this workspace.

## Engineering

- Follow [ENGINEERING_STANDARDS.md](ENGINEERING_STANDARDS.md): typed Python,
  explicit errors, resource cleanup, tests, and current formatter/linter/type
  checker settings.
- Every performance claim requires a documented baseline, optimized path,
  reproducible workload and environment, latency/throughput/memory, and
  output-quality validation. Never extrapolate fixture measurements to
  production.
- Do not download models/data or run expensive benchmarks unless the task
  explicitly requests and scopes them.
- Do not commit credentials, private data, model weights, or generated
  benchmark results without authorization.

## Workflow

1. Inspect and explain the bounded change and any material trade-offs.
2. Make a surgical implementation; update directly related documentation and
   registry/status entries.
3. Run focused tests, then relevant lint/type/build checks.
4. Report actual results and remaining limitations; distinguish implemented,
   tested, benchmarked, and production-validated states.
5. Update [docs/PROJECT_STATE.md](docs/PROJECT_STATE.md) when implementation,
   validation, or the next proposed task changes.

Ask for approval before a material architectural or compatibility change.
