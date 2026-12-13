# Architecture

## Goals and non-goals

The architecture makes future AI workloads and hardware possible without
pretending that every domain is implemented now. The current system remains a
small Python package around ONNX Runtime. No service, daemon, database, model
registry, or accelerator runtime is implied by this design.

## Layers and ownership

| Layer | Responsibility | Current status |
|---|---|---|
| Developer interface | CLI, Python SDK, configuration and workflow UX | CLI and two Python functions exist for ONNX INT8 only |
| Integration/API | User/provider/engine/protocol interfaces, authentication boundaries, adapters | No service API or external engine adapter |
| Control plane | Policy, routing, placement, budgets, scheduling intent, rollout/lifecycle decisions | Planned; never executes model kernels |
| Optimization plane | Offline transformations, compilation/build orchestration, evaluation, artifact lineage | Dynamic ONNX INT8 exists; general pipeline planned |
| Execution/data plane | Engine process/runtime executes a configured model and manages request execution | ONNX Runtime is used by the quantization benchmark; no general engine API |
| Hardware plane | Discovery, capability/resource facts, device-specific backends | Planned; no accelerator abstraction exists |
| Distributed plane | Multi-device/node topology, communication and failure coordination | Planned |
| Observability plane | Correlated metrics, traces, logs, provenance and result storage | Local benchmark JSON exists; shared telemetry planned |
| Verification plane | Functional/quality/security/compatibility/performance tests and benchmark evidence | Fixture tests and local CPU smoke benchmark exist |

## Ten responsibility domains

The domain list is the stable top-level ownership map. A future module may
cross-reference other domains, but its primary owner and interfaces must
remain explicit. Details of frameworks/repos under evaluation are in
[ECOSYSTEM_LANDSCAPE.md](ECOSYSTEM_LANDSCAPE.md).

| # | Domain | Owns | Does not own | Planned interfaces / outputs | Current status |
|---|---|---|---|---|---|
| 1 | Model Optimization | Offline model/graph compression and transformations: PTQ/QAT, precision conversion, pruning, distillation, low rank, compilation and fusion where justified | Request serving, hardware dispatch policy, runtime kernel duplication | Versioned transform recipe, input/output artifact manifest, quality evidence, runtime compatibility | Dynamic signed-INT8 quantization for ONNX exists; other methods planned |
| 2 | Inference Engine | Model load/execute lifecycle, operators/kernels, memory/KV cache, batching/scheduling within an engine, streaming/token generation | Public enterprise lifecycle/orchestration policy and model-provider spend routing | Engine-specific process/API plus a future narrow capability/health/request adapter contract | Only ONNX Runtime is used locally inside current benchmark; no general engine interface |
| 3 | Model Serving | Authenticated request ingress, protocol/API surface, request/response semantics, streaming, quotas, lifecycle/health, scaling integration | Reimplementing an engine scheduler/kernel or claiming transport-level API equivalence means semantic equivalence | Versioned serving API, deployment/health contract, request-level telemetry | Planned; no server |
| 4 | Intelligent Execution | Select model/engine/precision/device/placement/provider based on validated capability and declared quality, latency, cost, privacy, resource and policy constraints | Execute kernels, silently change semantics, route across tenant/privacy boundaries | Explainable execution plan with constraints, evidence/version, reason and explicit unsupported outcome | Planned; no router/control plane |
| 5 | Hardware Optimization | Inventory/capability detection and workload-to-device optimization; device memory, power/thermal and backend-specific performance work | Claim support from architecture name alone; make CUDA a core requirement | Device capability record, backend adapter, resource telemetry, reproducible target measurements | CPU ONNX baseline only; no hardware abstraction |
| 6 | Distributed AI | Distributed inference/training topologies, placement, collective communication, sharding, fault/recovery coordination | Single-device kernel ownership or service API policies | Topology/placement plan, distributed job/runtime contract, failure and communication metrics | Planned |
| 7 | Training Optimization | Training/fine-tuning compute and memory methods: mixed precision, accumulation/checkpointing, optimizer state, LoRA/QLoRA, input pipeline/checkpoint efficiency | Inference server lifecycle or distribute training policy where an upstream trainer suffices | Reproducible training recipe, checkpoint/provenance, convergence/quality and cost evidence | Planned |
| 8 | Multimodal AI | Modality-specific pre/post-processing, synchronization, tokenization/feature semantics, cross-modal data contracts and pipeline composition | Own a parallel generic inference engine or assume all models share one tensor interface | Typed modality input/output, timing/alignment/quality metadata, runtime requirements | Planned |
| 9 | Edge and Physical AI | Constrained/offline/robotics deployment, partitioning and lifecycle under strict resource, safety and physical-system constraints | Replace certified control/safety systems or allow unreviewed model outputs to actuate equipment | Signed deployment bundle, device/resource profile, fail-safe/advisory integration and audit | Planned; no edge/robotics implementation |
| 10 | Observability and Benchmarking | Workload specification, correctness/quality evaluation, latency/throughput/resources/energy/cost measurement, tracing and regressions | Claim causal speedups from unlike workloads or change execution policy based on untrusted metrics | Versioned workload/environment/result schema and raw reproducible report | Local ONNX fixture benchmark only; shared system planned |

## Conceptual end-to-end flow

This is a responsibility map, not a deployment topology. It does not imply
that these are services, that an artifact registry exists, or that all paths
must use every domain.

```text
Training Optimization ─────┐
                           ├── model artifact + provenance
Model Optimization ────────┘              │
                                          v
User / workload -> Model Serving -> Intelligent Execution
                                        │ validated plan
                                        v
                                  Inference Engine
                                        │
                                  Hardware plane

Multimodal AI: typed modality-specific input/output and preprocessing around
               the serving / engine path where the workload requires it
Distributed AI: coordinates training and/or inference across devices/nodes
Edge and Physical AI: constrains placement, packaging, connectivity, and
                      safety boundaries for edge/robotics deployments
Observability and Benchmarking: records evidence across the complete flow;
                                reviewed results may inform future policy
```

The model artifact/provenance handoff is a future contract, not a requirement
for a central model registry. Training Optimization and Model Optimization
may be independently used; not every deployed model must be trained or
transformed by this project.

## Dependency direction

Use an inward dependency rule:

```text
Public API / CLI / future adapters
                |
      orchestration and policy
                |
  optimization and runtime contracts
                |
   backend and hardware adapters
                |
       external libraries / OS

Tests and benchmarks exercise public boundaries and concrete adapters.
Observability receives events/results; it does not own execution policy.
```

Higher-level policy may depend on stable lower-level contracts. Backend
adapters implement contracts; core code must not import optional CUDA, ROCm,
serving, or training libraries. Do not add a generic plugin framework until
there is more than one real implementation that benefits from it. Avoid
cycles; shared types belong in a small core/contracts area only when multiple
modules need them.

## Module boundaries and extension points

- **Model optimization** owns transformations and quality checks. It does not
  schedule requests or own an HTTP server.
- **Inference Engine** owns model lifecycle and execution, including
  engine-internal scheduling and kernels. It does not decide business routing
  or provider spend policies.
- **Intelligent Execution** owns cross-deployment routing/placement decisions
  and consumes validated engine/hardware capability descriptions; it does not
  implement kernels or silently alter request semantics.
- **Model Serving** owns the external request/API and service lifecycle
  boundary; it does not replace engine-internal scheduling by default.
- **Hardware adapters** own device-specific discovery and execution details;
  device-specific imports remain optional and isolated.
- **API/integrations** translate external requests and errors into stable
  project contracts; they must not duplicate model kernels.
- **Observability** owns shared measurement/reporting interfaces, while
  benchmark harnesses own experiment setup and workload validity.
- **Modality modules** own modality-specific input/output semantics and may
  reuse runtime and optimization APIs; they do not create a second runtime.

### Capabilities across domains

Capabilities remain subordinate to their owner domain:

- Quantization, pruning, distillation, low-rank methods, compilation, fusion,
  and sparsity are **Model Optimization**; kernel execution is **Inference
  Engine/Hardware Optimization**.
- Model load, request execution, continuous batching, KV cache, speculative
  decoding, offload and streaming are **Inference Engine**; external request
  authentication, quotas and scalable APIs are **Model Serving**.
- Local/cloud/provider choice, model/precision choice, cost budgets, fallback,
  and policy-constrained routing are **Intelligent Execution**.
- NVIDIA CUDA, AMD ROCm where supported, CPUs/ARM SIMD, Triton/custom kernels,
  NPU discovery, memory, power and thermal behavior are **Hardware
  Optimization**, with Edge/Physical AI owning constrained deployment safety.
- Tensor/pipeline/data/expert parallelism and distributed scheduling,
  communication, reliability, and recovery are **Distributed AI**; DDP/FSDP
  training workflows remain **Training Optimization**.
- Vision classification/detection/segmentation/video, speech/audio
  recognition/synthesis, diffusion, embeddings, sensor/spatial data,
  synchronization, and cross-modal composition are **Multimodal AI** where
  modalities interact. Modality-specific pipelines may have domain-owned
  subcomponents.
- Measurement of p50/p95/p99, throughput, CPU/GPU utilization, RAM/VRAM,
  energy, quality/accuracy, cost/request, traces, and regressions is
  **Observability and Benchmarking**.
- Enterprise IoT protocols/edge gateway and physical/robotics constraints
  belong at the **Edge and Physical AI** boundary; a broad example design is
  separately labeled in
  [docs/ENTERPRISE_IOT_REFERENCE_ARCHITECTURE.md](docs/ENTERPRISE_IOT_REFERENCE_ARCHITECTURE.md).

Extension should initially use narrow Python protocols or ordinary interfaces
where callers require interchangeability. Add registration/discovery only when
there are independently maintained implementations and a concrete lifecycle
need.

## Execution and measurement flow today

```text
local ONNX model -> quantize_model -> staged dynamic INT8 ONNX artifact
                                   |
baseline ONNX + INT8 ONNX + named NPZ inputs
        -> isolated CPU benchmark workers -> JSON metrics and output drift
```

Inputs and model paths are local. No model download or telemetry upload occurs.
Current RSS is a post-warmup process snapshot, not peak memory. See
[BENCHMARKING.md](BENCHMARKING.md).

## Hardware and optional dependencies

CPU ONNX Runtime is the first execution target. CUDA is not mandatory. Future
NVIDIA CUDA, AMD ROCm, ARM/SIMD, Triton, and NPU work must be capability-gated,
optional, separately tested, and compared to a portable baseline. Unsupported
provider/device combinations must fail explicitly rather than silently
falling back while reporting success.

## Existing project integrations

InferX, UMS, and TrainFlow are not in the workspace. Potential boundaries are:

- InferX could provide or consume model execution/runtime adapters.
- UMS could integrate at the serving/API and lifecycle boundaries.
- TrainFlow could integrate at training/fine-tuning orchestration boundaries.

These are hypotheses only. Before integration, inspect source, public APIs,
license, error/lifecycle semantics, versioning, and test/benchmark evidence.
Do not copy or merge source or assume compatibility.

## Inference-engine landscape

The proposed role mapping for vLLM, SGLang, TensorRT-LLM, llama.cpp, and ONNX
Runtime is maintained separately in [ENGINE_ECOSYSTEM.md](ENGINE_ECOSYSTEM.md).
The architectural constraint is that external engines own specialized
execution, kernels, cache management, and scheduling; this project owns
cross-engine measurement and may later own evidence-based selection policy.
The map is a proposal, not an accepted integration commitment.
