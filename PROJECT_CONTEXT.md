# Project context

## Identity

AI Efficiency is a long-term, open-source engineering ecosystem intended to
make AI workloads cheaper, faster, more memory- and energy-efficient, and
deployable on a wider range of hardware. It is not a single inference server
or an LLM-only project.

## Ten major responsibilities

These are the project's top-level ownership domains. Their detailed
responsibilities and boundaries are defined in
[ARCHITECTURE.md](ARCHITECTURE.md):

1. **Model Optimization** — compress and optimize models, preserving quality
   and artifact provenance.
2. **Inference Engine** — execute models efficiently across supported runtimes
   and hardware backends.
3. **Model Serving** — expose models through reliable, scalable request
   interfaces and lifecycle management.
4. **Intelligent Execution** — select a compatible, efficient execution plan
   using explicit quality, latency, cost, privacy, and resource constraints.
5. **Hardware Optimization** — map workloads to CPU, GPU, and accelerators and
   use hardware capabilities effectively.
6. **Distributed AI** — execute training and inference across multiple
   devices/machines with communication and failure management.
7. **Training Optimization** — reduce training/fine-tuning compute, memory,
   communication, and I/O costs while preserving convergence/quality.
8. **Multimodal AI** — support coordinated text, vision, audio, video, sensor,
   and other modality pipelines.
9. **Edge and Physical AI** — support constrained/low-power/robotic execution
   while respecting safety and operational boundaries.
10. **Observability and Benchmarking** — measure correctness, quality,
    performance, resources, energy, cost, and regressions reproducibly.

These are architecture domains, not ten current packages or implemented
features. Repository status is authoritative in
[docs/PROJECT_STATE.md](docs/PROJECT_STATE.md) and [MODULE_REGISTRY.md](MODULE_REGISTRY.md).

## Ecosystem research

The project will research and compare existing frameworks, companies,
standards, and research systems for each domain before selecting an approach.
See [ECOSYSTEM_LANDSCAPE.md](ECOSYSTEM_LANDSCAPE.md) for the current,
non-exhaustive shortlist, source repositories, and evaluation rubric.
Shortlists are research leads, not endorsements, integrations, or claims that
every capability has been independently validated.

The intended strategy is to integrate mature engines where they solve the
problem well; extend upstream or build a small adapter where that is
sustainable; and build original architectures/technologies only where a
measured, important gap remains. The ambition to outperform incumbents is a
long-term hypothesis requiring comparable evidence, not a current performance
claim.

## Current implementation

The only functional module is dynamic signed-INT8 weight quantization for
already-exported ONNX models and a CPU paired benchmark. It uses ONNX Runtime,
has generated-fixture integration/error tests, and has only been measured on a
tiny synthetic fixture. It has not been validated on a representative
open-source model or in production. See [README.md](README.md) for usage.

## Constraints

- Build incrementally; do not implement every roadmap domain at once.
- Keep a portable CPU path and make accelerator-specific packages optional.
- Prefer established backends for supported workloads; measure before adding
  custom kernels or new dependencies.
- Keep boundaries explicit and dependency direction inward.
- Never fabricate performance/accuracy results or claim unvalidated support.
- Preserve existing code and public interfaces unless a change is approved.

## External project integration

InferX (inference/model execution), UMS (unified model serving), and TrainFlow
(distributed training/orchestration) are named as potential integration
partners. Their source is not present in this workspace; no implementation,
compatibility, or interface is assumed. Integration is deferred until
maintainers inspect each project's contracts and licenses.

## Current governance

The project license and contribution terms have not been selected. Do not
describe the repository as licensed for reuse or accept inbound contributions
under unstated terms until maintainers resolve this.
