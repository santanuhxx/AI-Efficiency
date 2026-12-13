# Directory structure

This tree distinguishes files that exist now from architecture that is only
planned. Planned directories are not created as empty placeholders.

```text
.
├── AGENTS.md                         # active: agent instructions
├── ARCHITECTURE.md                   # active: architecture and boundaries
├── BENCHMARKING.md                   # active: measurement contract
├── CONTRIBUTING.md                   # active: contributor workflow
├── DECISIONS.md                      # active: ADR index
├── DIRECTORY_STRUCTURE.md            # active: repository map
├── ENGINEERING_STANDARDS.md           # active: quality requirements
├── ENGINE_ECOSYSTEM.md                # active: proposed upstream engine map
├── ECOSYSTEM_LANDSCAPE.md              # active: ten-domain research shortlist
├── MODULE_REGISTRY.md                 # active: module/status inventory
├── PROJECT_CONTEXT.md                # active: project identity
├── README.md                         # active: landing page and quick start
├── ROADMAP.md                        # active: gated milestones
├── SECURITY.md                       # active: security policy
├── TESTING.md                        # active: test strategy
├── TECHNOLOGY_STACK.md               # active: dependency strategy
├── docs/
│   ├── AI_AGENT_GUIDE.md             # active: context-loading sequence
│   ├── ENTERPRISE_IOT_REFERENCE_ARCHITECTURE.md # proposed: IoT target design
│   ├── PROJECT_STATE.md              # active: current implementation snapshot
│   └── adr/
│       └── 0001-incremental-foundation.md  # active: initial scope decision
├── .github/workflows/
│   └── ci.yml                        # active: lint, types, tests, dependency audit
├── src/ai_efficiency/
│   ├── __init__.py                   # active: package namespace
│   └── quantization/
│       ├── __init__.py               # active: public quantization exports
│       └── onnx_int8.py              # active: ONNX INT8 and CPU benchmark
├── tests/
│   └── test_onnx_int8.py             # active: generated-model integration/errors
├── pyproject.toml                    # active: package and quality configuration
├── .pre-commit-config.yaml           # active: local lint/format hooks
└── .gitignore                        # active: local/build/model/secret exclusions
```

## Responsibilities and integration points

| Path | Belongs here | Does not belong here | Dependencies/integration | Status |
|---|---|---|---|---|
| `src/ai_efficiency/` | Public Python package and narrowly owned modules | Model files, benchmark outputs, deployment secrets | Installed Python dependencies; stable public imports | Active |
| `src/ai_efficiency/quantization/` | Quantization transforms and their local benchmark interface | Serving policies, provider routing, model downloads | ONNX, ONNX Runtime, NumPy, psutil | Active |
| `tests/` | Automated unit/integration/error/edge tests | Production implementation or downloaded weights | pytest; fixtures should be local and bounded | Active |
| `docs/adr/` | Accepted/rejected architectural decision records | Per-run experiment output | Linked from `DECISIONS.md` | Active |
| `.github/workflows/` | Repository validation automation | Runtime functionality | GitHub Actions and project quality tools | Active |
| `docs/` and root Markdown | Maintained design, user, contributor, and project-state documentation | Unverified claims | Cross-linked by README and agent guide | Active |

## Candidate future package areas

These are conceptual ownership areas; create a directory only when an approved
implementation needs it.

| Candidate area | Primary responsibility domain(s) | Responsibility | Status |
|---|---|---|---|
| `optimization/` | 1 — Model Optimization | Offline model/graph transforms, artifact lineage, and quality checks | Planned beyond current ONNX INT8 |
| `engines/` and `integrations/` | 2 — Inference Engine | Thin adapters to external engines and capability contracts; no duplicate engines by default | Planned |
| `serving/` | 3 — Model Serving | Request API, authentication boundary, lifecycle, quotas, and scaling integration | Planned |
| `execution/` | 4 — Intelligent Execution | Explainable policy over validated deployment choices | Planned |
| `hardware/` | 5 — Hardware Optimization | Device capabilities, backend/resource adapters, and measured device tuning | Planned |
| `distributed/` | 6 — Distributed AI | Multi-device/node execution, communication, coordination, and recovery | Planned |
| `training/` | 7 — Training Optimization | Efficient training/fine-tuning integrations and reproducible recipes | Planned |
| `multimodal/` | 8 — Multimodal AI | Typed modality-specific pipelines and cross-modal composition | Planned |
| `edge/` | 9 — Edge and Physical AI | Constrained/offline deployment and safe robotics integration boundaries | Planned |
| `observability/` and `benchmarks/` | 10 — Observability and Benchmarking | Shared measurement, environment/provenance, quality, and regression evidence | Planned |
| `core/` | Cross-domain only | Shared contracts/errors/configuration if multiple domains need them | Planned; no speculative abstractions |
| `examples/`, `deploy/`, `research/` | Cross-domain only | Runnable examples, deployment assets, and explicitly experimental work | Planned; not production APIs |
