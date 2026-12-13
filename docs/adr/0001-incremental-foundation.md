# ADR 0001: Incremental, portable project foundation

- **Status:** Accepted
- **Date:** 2026-11-10
- **Decision owners:** Project maintainers

## Context

The project has broad long-term aspirations but no established shared
interfaces or validated workload beyond an ONNX quantization/benchmark slice.
Prematurely scaffolding runtimes, providers, modalities, or hardware backends
would create unsupported promises and maintenance burden.

## Decision

1. Implement one bounded module at a time and document other domains as
   designed or planned, without placeholder source files.
2. Keep the existing ONNX dynamic signed-INT8 quantization and CPU benchmark as
   the active first module.
3. Keep CPU functionality independent of accelerator libraries.
4. Require measured baselines and output-quality validation before making
   performance claims.
5. Add contributor/agent continuity docs and CI as the shared foundation.
6. Do not assume compatibility or copy source from InferX, UMS, or TrainFlow;
   their source is not present in this workspace.

## Alternatives considered

- **Implement all stated domains immediately:** rejected; most lack a selected
  workload, stable interface, or verification path.
- **Create every future package directory with placeholder code:** rejected;
  it implies capabilities and ownership without working contracts.
- **Choose a GPU-first foundation:** rejected; it makes accelerator access
  mandatory and excludes CPU-only environments.
- **Replace the current ONNX module before representative evaluation:** not
  justified; retain it and validate it with real inputs before expanding.

## Consequences

- The architecture and registry describe planned domains, but they are not
  importable modules or supported product features.
- The current implementation is useful for local ONNX experiments, not a
  general inference or serving framework.
- A representative open-source-model evaluation remains blocked on a
  maintainer-supplied model export, inputs, and quality threshold.
- License selection remains an owner decision and is not implied by this ADR.
