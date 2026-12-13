# Inference engine ecosystem map

**Status:** architecture proposal for maintainer review; no external engine is
integrated by this document. Capability and hardware support change frequently.
Validate against the linked upstream release documentation before selecting an
engine version or promising a deployment target.

## Executive direction

Do not build another general-purpose LLM kernel/runtime or scheduler. vLLM,
SGLang, TensorRT-LLM, and llama.cpp already invest heavily in those areas, with
different workload and hardware trade-offs.

Build the **efficiency control and evidence layer around engines**:

1. Reproducible, apples-to-apples workload and benchmark execution.
2. Machine-readable engine/model/hardware compatibility and capability records.
3. Thin, independently optional integrations around upstream-supported
   interfaces.
4. Later, evidence-based workload placement and cost/quality policies across
   engines, once comparable measurements and operational contracts exist.

Keep engine execution replaceable. Preserve an escape hatch for
engine-specific features rather than flattening every engine to a lowest-common
denominator API.

## Major platform components and ownership

| Component | Owns | Does not own | Status |
|---|---|---|---|
| Developer interface (CLI/Python SDK) | Explicit configuration, local workflows, validation, stable user entry points | Kernel execution or hidden hardware selection | CLI exists for ONNX quantization only |
| Artifact and model metadata | Future model references, format/quantization metadata, provenance and compatibility facts | Model hosting/downloading by default or model weights in source | Planned |
| Optimization pipeline | Offline transform selection, transform invocation, artifact lineage, quality evaluation | Request scheduling, serving, or duplicating engine quantizers | ONNX dynamic INT8 exists; generic pipeline planned |
| Engine integration adapters | Connect to external engine process/API; normalize lifecycle, health, errors, streaming, and observable capabilities | Reimplementing runtime internals or silently claiming feature parity | Planned |
| Inference engines | Load and execute models, token generation, batching/scheduling, KV-cache behavior, kernels, engine-specific parallelism | Cross-vendor project policy | Integrate upstream engines; no general engine built here |
| Hardware/resource inventory | Record devices/runtime/provider versions, capability and resource constraints | Pretending one backend is portable or forcing accelerator packages into core | Planned |
| Benchmark and validation harness | Workloads, baselines, repeated measurements, quality checks, environment and result artifacts | Declaring production gains from unrepresentative tests | Fixture benchmark exists in quantization module; shared harness planned |
| Efficiency policy/control plane | Future selection of compatible engine/configuration under explicit latency, cost, quality, and resource objectives | Executing model kernels or owning a vendor scheduler | Planned; do not build before evidence |
| Request gateway/serving integration | Optional API-facing integration, auth boundary, request normalization, routing and service policy | Duplicating the selected inference server's scheduler by default | Planned; no HTTP service exists |
| Training, modalities, storage, distributed systems | Separate domain-specific workflows/contracts | Being coupled to an LLM-only engine abstraction | Planned; separate milestones |
| Observability | Common report/telemetry contracts and optional exporters | Owning inference policy or requiring a monitoring stack | Local benchmark JSON only |

### Control plane and data plane

- **Data plane:** the external engine process and its kernels/scheduler execute
  model requests. First integrations should use process/container management or
  the engine's documented API; Python imports of engine internals are not the
  default.
- **Control plane:** the project records compatibility, chooses among explicit
  valid deployments, configures the engine, collects measurements, and may
  later route work. A control-plane decision never asserts that an unavailable
  kernel/device is supported.
- **Build/optimization plane:** transforms or compiles artifacts before
  execution. Compiled artifacts are tied to engine/version/device/configuration
  constraints and need provenance; they are not interchangeable model files.
- **Measurement plane:** executes the same workload against specified
  baseline/candidate configurations and records environment plus quality.

These are responsibility boundaries, not four services to deploy immediately.

## Engine comparison

| Engine | Primary responsibility / differentiator | Best-fit candidate workload | Hardware/deployment character | Integrate or build? |
|---|---|---|---|---|
| [vLLM](https://github.com/vllm-project/vllm) | General high-throughput LLM serving; PagedAttention, continuous batching, prefix caching, quantization and distributed serving features | General online serving baseline; broad model support and throughput comparisons | Broad and rapidly changing accelerator/plugin support; API server and deployment stack are upstream-owned | Integrate as a candidate general-serving backend. Do not copy its scheduler, KV cache, kernels, API server, or quantization implementations |
| [SGLang](https://github.com/sgl-project/sglang) | Inference framework for LLM and multimodal workloads, structured/agentic programs, prefix/KV reuse (RadixAttention), and serving/rollout use cases | Multi-turn, repeated-prefix, structured generation, agentic workloads; multimodal candidates where support is verified | Broad platform support is claimed upstream but varies per feature, model, and version; deploy as its own runtime | Integrate as a complementary workload-specific backend and benchmark against vLLM on traces that exercise reuse/structured generation. Do not rebuild its frontend runtime, cache, scheduler, or kernels |
| [TensorRT-LLM](https://github.com/NVIDIA/TensorRT-LLM) | NVIDIA-focused optimized LLM/visual-generation execution with optimized kernels/runtime, model preparation/build flows, executor/scheduler and KV-cache management | NVIDIA production targets where model/hardware/version combination is supported and optimized deployment is valuable | NVIDIA stack coupling; model/build artifacts and supported features must match target GPUs/software | Optional NVIDIA-specific integration. Reuse upstream build/runtime tools; do not make compiled engines the portable model format or a core dependency |
| [llama.cpp](https://github.com/ggml-org/llama.cpp) | Lightweight C/C++ GGUF inference, quantized formats, local and hybrid CPU/GPU execution | Local/edge/offline, memory-constrained and heterogeneous single-node deployments; GGUF model workflows | Broad backend list (CPU SIMD, Metal, CUDA, HIP, Vulkan, SYCL and others) with varying maturity and operator coverage | Integrate as an edge/local execution candidate and GGUF toolchain. Do not reproduce GGUF quantization, ggml kernels, or its server |
| [ONNX Runtime](https://onnxruntime.ai/docs/execution-providers/) | General ONNX graph execution with execution providers assigning supported graph nodes/subgraphs to hardware libraries | Non-generative model interchange and CV/audio/classification/embedding workloads; current quantization fixture | Provider support is package/build/device-specific; CPU baseline available; EP fallback/order must be surfaced | Retain for current ONNX quantization and evaluate as a general non-LLM runtime. Do not treat it as automatically equivalent to specialized autoregressive engines |

This table identifies candidate roles, not a feature-by-feature support
guarantee. Upstream documentation and compatibility matrices are the source of
truth for a specific model, device, and release.

## Current status: architecture and research only

vLLM, SGLang, TensorRT-LLM, llama.cpp, and ONNX Runtime are engine candidates
for different workload/device profiles, not selected deployments. No
production workload, model/artifact, target hardware, engine, benchmark, or
implementation task has been selected or approved. Enterprise IoT is one
proposed reference context, not a confirmed product vertical.

The current project focus is completing and reviewing the ten-domain
architecture and conducting repository-level ecosystem research. Do not
install an engine, download model artifacts, add engine dependencies, or run
comparative benchmarks as part of this phase. A future implementation proposal
must name one bounded workload, license/provenance requirements, target
environment, correctness/quality acceptance criteria, resource/performance
constraints, and evaluation method, then receive approval.

Keep any eventual engine environment/process isolated; never make CUDA, a
specific engine, or a framework mandatory for CPU-only core functionality.

## Build, integrate, extend, or defer

### Integrate upstream (do not duplicate)

- Token generation, model-specific kernels, attention implementations,
  schedulers, continuous batching, KV-cache allocators, tensor/expert
  parallelism, speculative decoding internals, GGUF, and engine build
  toolchains.
- Vendor-specific libraries and launch/configuration logic should be isolated
  to optional engine integrations or deployment descriptors.
- Pin/test compatible release combinations for each integration rather than
  making the fastest-moving engine a core dependency.

### Build as this project's differentiated capability

- A workload and benchmark specification that captures prompts/input shapes,
  concurrency, arrival patterns, generation limits, quality criteria, and
  repeatability.
- Environment and artifact manifests: engine version/configuration, model
  identifier/hash and format, quantization, hardware/runtime stack, and
  relevant resource limits.
- Cross-engine normalized measurements and failure/quality reports, while
  retaining original engine metrics and raw outputs.
- Compatibility evidence: model × engine/version × device × format ×
  quantization × feature matrix with explicit tested/unsupported/unknown
  states.
- Eventually, policy for choosing from **already validated** deployment
  candidates based on explicit quality, tail-latency, throughput, memory,
  energy, or cost constraints.
- Model transformation orchestration/provenance only where it connects
  existing tools and demonstrably avoids duplicated or unsafe workflows.

These are proposals: create only the smallest useful component when a first
real engine comparison requires it.

### Extend upstream only when

- The missing behavior belongs inside that engine's execution path and cannot
  be expressed through its public API/configuration.
- An upstream issue/PR or private extension is more sustainable than an
  external adapter; submit upstream where appropriate.
- The change is isolated, measured, maintainable against upstream releases, and
  not a competing implementation of a solved kernel/scheduler.

### Defer

- Our own LLM engine, GPU kernel library, generic request scheduler, universal
  model format, custom multi-engine protocol, distributed control plane, or
  semantic cache.
- A mandatory FastAPI/Redis/Ray/CUDA/PyTorch stack.
- Automatic model downloads and opaque engine fallback/routing.
- Any production support claim before compatibility, quality, security, and
  operational tests exist.

## Adapter boundary proposal

First integration should be **out-of-process**, so importing the project never
imports a heavy engine or accelerator framework.

```text
workload spec + model/deployment manifest
                |
      benchmark / future policy
                |
       narrow engine adapter
       /        |         \
   vLLM API   SGLang API   llama.cpp API
       \       TensorRT-LLM service/process
                |
           engine runtime
```

Candidate adapter responsibilities:

- Start/connect/stop a configured deployment only when explicitly requested.
- Probe health and report exact engine/build/model/device identity.
- Submit supported prompt/completion or compatible model requests and expose
  streamed and final results.
- Normalize transport errors and a small set of common timings; preserve raw
  engine metadata and mark absent/unavailable fields as unknown.
- Declare capabilities by model/config/version. A shared request surface must
  not promise uniform support for constrained decoding, tools, multimodal
  payloads, speculative decoding, or engine-specific sampling behavior.
- Keep secrets out of manifests/results and avoid passing arbitrary shell text.

An OpenAI-compatible endpoint can be a transport convenience, not proof of
semantic equivalence. Capability and protocol conformance tests are mandatory.
Do not implement this interface until the first engine and benchmark workload
are selected.

## Engine selection strategy

Choose by workload rather than declare a universal winning runtime:

- **Server-side broad candidate:** vLLM is one candidate to evaluate for
  ordinary high-concurrency LLM serving; it is not selected as the first
  integration or presumed winner.
- **Agentic/repeated-prefix comparison:** evaluate SGLang alongside vLLM when
  request traces actually exercise prefix reuse, structured output, or
  multi-step generation.
- **NVIDIA-specific deployment:** evaluate TensorRT-LLM for a named NVIDIA
  model/device target; retain another engine as a portability/comparison
  baseline.
- **Local/edge/CPU/hybrid:** evaluate llama.cpp for GGUF and low-resource
  workflows. Compare against ONNX Runtime for non-autoregressive model tasks,
  not as if the interfaces/model formats were interchangeable.
- **CV/audio/embedding/classification:** begin with ONNX Runtime/provider
  evaluation or the framework/runtime required by the selected model; do not
  force an autoregressive LLM engine into those workloads.

## Benchmark plan and acceptance gates

No engine winner is selected by this document. Every comparison must use the
same model/task and semantically equivalent settings where possible, and
publish all relevant differences otherwise.

1. **Workload definition:** choose one open-source model with lawful local
   artifact, task-representative prompts/inputs, arrival/concurrency trace,
   output token limits, sampling/structured-output behavior, and application
   quality measure.
2. **Target environment:** record CPU/GPU/NPU, memory, OS, driver, runtime,
   engine version/commit, model format/quantization and exact configuration.
   Do not compare results from different machines as an engine-only effect.
3. **Correctness gate:** verify model/template/tokenizer behavior, request
   semantics, successful completion, output validity, and task-level quality
   thresholds before comparing speed.
4. **Measurement gate:** record warmup, repetitions, p50/p95/p99 as sample
   sizes support, request/token throughput, TTFT/inter-token latency for
   generation, concurrency, peak host/device memory, errors/timeouts, and
   energy/cost only if measured reproducibly.
5. **Analysis:** disclose unsupported features, engine-specific tuning, failed
   runs, confidence/noise limitations, and raw result/report location. Do not
   claim one engine is universally fastest.
6. **Adoption gate:** add an adapter only if a real use case, support boundary,
   lifecycle, security plan, integration tests, and ongoing compatibility
   owner are clear.

The existing small MatMul fixture is for quantizer software checks only; it is
not an LLM engine benchmark. No models are downloaded by this plan.

## Research references

Upstream material reviewed on 2026-11-10:

- vLLM project overview and declared features/platforms:
  [README](https://github.com/vllm-project/vllm/blob/main/README.md);
  stable NVIDIA install requirements and compatibility guidance:
  [GPU installation](https://docs.vllm.ai/en/stable/getting_started/installation/gpu/).
- SGLang project scope and current hardware/ecosystem:
  [README](https://github.com/sgl-project/sglang/blob/main/README.md);
  system design and RadixAttention motivation:
  [SGLang paper](https://arxiv.org/abs/2312.07104).
- TensorRT-LLM executor/scheduler/KV cache architecture:
  [Architecture overview](https://nvidia.github.io/TensorRT-LLM/architecture/overview.html);
  evolving project scope and release links:
  [README](https://github.com/NVIDIA/TensorRT-LLM/blob/main/README.md).
- llama.cpp goal, GGUF/quantization, hybrid inference, and backend list:
  [project README](https://github.com/ggml-org/llama.cpp).
- ONNX Runtime's provider boundary and provider support caveats:
  [Execution providers](https://onnxruntime.ai/docs/execution-providers/).

Feature matrices are mutable upstream claims and were not independently
validated on hardware in this repository.
