# Roadmap

Roadmap entries describe candidate work, not authorization to implement every
item. Prioritize from measured user needs and review each milestone before
starting. No target dates or performance targets are asserted.

## Status vocabulary

- **Designed:** documented boundary or intended approach; no working code.
- **Planned:** candidate work, not started or approved for implementation.
- **Under development:** an approved task is actively being implemented.
- **Implemented:** code exists; this alone does not imply tests passed.
- **Tested:** named automated checks passed on stated environments.
- **Benchmarked:** reproducible measurements exist for a stated workload and
  environment; does not imply production representativeness.
- **Production validated:** deployment, reliability, quality, and operational
  evidence exists for a stated supported configuration.

Statuses are scoped to a module/version/environment. A tested CPU path does not
mean GPU support is tested.

## Milestones

| Milestone | Scope and exit gate | Status |
|---|---|---|
| M0 — Repository foundation | Architecture, governance, quality CI, continuity docs; no placeholder subsystems | Implemented; local checks passed, remote CI matrix not yet observed |
| M1 — Quantization baseline | Preserve and test ONNX dynamic INT8; benchmark a maintainer-supplied open-source-model export and representative inputs; define task-appropriate quality acceptance | Implemented and fixture-tested; representative evaluation planned |
| M2 — Ten-domain research and architecture | Compare representative repositories/vendors across all ten domains; inspect source, license, maturity, boundaries, and evidence; review the architecture and identify open decisions | In progress; initial landscape and ownership map documented, not exhaustive |
| M3 — First bounded workload proposal | Choose one domain/use case, intended users, baseline, quality/correctness gate, target environment, and measurable requirements; get approval before implementation or acquiring artifacts | Planned; no workload or target approved |
| M4 — Candidate capability evaluation | Evaluate candidate frameworks/repositories against the approved workload; test feasibility and compatibility without committing to a permanent dependency | Planned |
| M5 — Comparative benchmark | Compare semantically equivalent baseline/candidate configurations; report quality, latency, throughput, memory, environment, and failure cases | Planned |
| M6 — Evidence-led implementation | Integrate or extend an upstream component, or build a bounded capability only where measurement establishes a meaningful gap | Planned |
| M7 — Cross-domain composition | Define and test interfaces across serving, execution choice, engines, hardware and measurement without collapsing responsibilities | Planned |
| M8 — Remaining domains | Prioritize model optimization, modalities, training, distributed and edge work through separate workload-led proposals | Planned |
| M9 — Production validation | Validate supported deployment profiles, release/compatibility policy, observability, security, and performance regression gates | Planned |

## Next proposed task

Review the initial ten-domain [ecosystem landscape](ECOSYSTEM_LANDSCAPE.md)
and [architecture ownership map](ARCHITECTURE.md), then identify gaps or
priority domains for deeper repository-level research. Architecture and
research remain the current focus. No production workload, model, target
hardware, engine, implementation, or benchmark has been selected or approved.
