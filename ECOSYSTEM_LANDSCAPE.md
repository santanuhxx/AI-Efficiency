# Ten-domain ecosystem landscape

**Status:** initial research map; not an endorsement, implementation plan, or
exhaustive market survey. Repository capabilities and licenses change. Recheck
the upstream repository, release documentation, compatibility matrix, and
license before an adoption decision.

## Purpose and strategy

The project has ten separate responsibility domains. This document identifies
representative open-source projects and commercial providers worth evaluating
in each domain, describes likely boundaries, and records an initial
integrate/extend/build posture. The intent is to learn from the strongest
existing work, not to copy code or build a parallel version of every
framework.

The long-term ambition is to create a better overall efficiency ecosystem and
to contribute original architectures where they matter. "Better than" is a
hypothesis to test against named workloads and comparable baselines, not a
current claim. Quality, portability, operational fit, and reproducibility
matter alongside performance.

## Domain map

| # | Responsibility | Representative open-source projects to inspect | Commercial/vendor landscape to compare | Initial posture |
|---|---|---|---|---|
| 1 | **Model Optimization** | [torchao](https://github.com/pytorch/ao) (PyTorch-native low precision/quantization); [llm-compressor](https://github.com/vllm-project/llm-compressor) (LLM compression workflows); [ONNX Runtime](https://github.com/microsoft/onnxruntime) (graph execution and quantization); [bitsandbytes](https://github.com/bitsandbytes-foundation/bitsandbytes) (low-bit optimizers/quantization) | NVIDIA TensorRT Model Optimizer; Intel Neural Compressor; vendor-specific quantization/compilation toolchains | Integrate mature transformations and formats; compare quality and artifact/runtime compatibility. Build orchestration, provenance, and cross-tool validation only where useful. Do not duplicate quantizers without a measured gap. |
| 2 | **Inference Engine** | [vLLM](https://github.com/vllm-project/vllm); [SGLang](https://github.com/sgl-project/sglang); [TensorRT-LLM](https://github.com/NVIDIA/TensorRT-LLM); [llama.cpp](https://github.com/ggml-org/llama.cpp); [ONNX Runtime](https://github.com/microsoft/onnxruntime) | NVIDIA NIM; GroqCloud; Cerebras inference; cloud and model-hosting providers | Integrate as optional, replaceable engines by workload/device. Build no general-purpose engine until benchmark evidence establishes an unmet need. See [ENGINE_ECOSYSTEM.md](ENGINE_ECOSYSTEM.md) for detailed role boundaries. |
| 3 | **Model Serving** | [KServe](https://github.com/kserve/kserve); [BentoML](https://github.com/bentoml/BentoML); [NVIDIA Triton Inference Server](https://github.com/triton-inference-server/server); [TorchServe](https://github.com/pytorch/serve) | Baseten, Modal, Replicate, Anyscale, cloud managed endpoints | Compare API semantics, lifecycle, autoscaling, hardware integration, and operating burden. Integrate with established serving platforms before considering a new serving layer. TorchServe is included as a comparison target, not a recommended foundation. |
| 4 | **Intelligent Execution** | [llm-d](https://github.com/llm-d/llm-d) (Kubernetes-scale inference orchestration/routing); [LiteLLM](https://github.com/BerriAI/litellm) (provider gateway, routing and spend features); [RouteLLM](https://github.com/lm-sys/RouteLLM) (research on quality/cost model routing); KServe routing facilities | Together AI, Fireworks AI, OpenRouter, cloud model routers and inference gateways | Keep separate from both serving and the engine: select among validated options using explicit policy and evidence. Integrate existing gateways; build explainable policy/evaluation only if cross-provider or cross-engine gaps justify it. |
| 5 | **Hardware Optimization** | [Triton language](https://github.com/triton-lang/triton); [ROCm](https://github.com/ROCm/ROCm); [OpenVINO](https://github.com/openvinotoolkit/openvino); [ExecuTorch](https://github.com/pytorch/executorch); [oneDNN](https://github.com/oneapi-src/oneDNN); [CUTLASS](https://github.com/NVIDIA/cutlass) | NVIDIA CUDA/TensorRT; AMD ROCm ecosystem; Intel oneAPI/OpenVINO; Qualcomm AI software; Apple Core ML | Reuse vendor/framework kernels and compilers. Build portable capability records and measured workload-device selection; build custom kernels only for a demonstrated bottleneck and supported target. CUDA must remain optional. |
| 6 | **Distributed AI** | [DeepSpeed](https://github.com/deepspeedai/DeepSpeed); [Megatron-LM](https://github.com/NVIDIA/Megatron-LM); [Ray](https://github.com/ray-project/ray); [llm-d](https://github.com/llm-d/llm-d) for distributed inference orchestration | Anyscale, CoreWeave and hyperscaler distributed AI platforms | Integrate proven sharding, collective, and orchestration stacks. Keep distributed training and distributed inference distinct in requirements and interfaces. Build topology/cost-aware coordination only after multi-node workloads are specified. |
| 7 | **Training Optimization** | [PyTorch FSDP](https://pytorch.org/docs/stable/distributed.fsdp.fully_shard.html); [TorchTitan](https://github.com/pytorch/torchtitan); [DeepSpeed](https://github.com/deepspeedai/DeepSpeed); [Megatron-LM](https://github.com/NVIDIA/Megatron-LM); [PEFT](https://github.com/huggingface/peft) | Mosaic AI/Databricks, Together, cloud training platforms, vendor optimized training stacks | Reuse training frameworks and parameter-efficient tuning methods. Compare convergence, quality, memory, throughput, checkpoint/restart behavior, and hardware constraints; do not make a new trainer the default. |
| 8 | **Multimodal AI** | [Transformers](https://github.com/huggingface/transformers); [Diffusers](https://github.com/huggingface/diffusers); [NeMo](https://github.com/NVIDIA/NeMo); [Whisper](https://github.com/openai/whisper); [vLLM](https://github.com/vllm-project/vllm) and [SGLang](https://github.com/sgl-project/sglang) for model-specific serving support | Hugging Face, NVIDIA, Google, OpenAI, Anthropic, and modality-specialized model/API providers | Integrate modality/model toolchains and preserve their preprocessing and alignment semantics. Build shared typed input/output and evaluation contracts, not a universal model abstraction that erases modality-specific needs. |
| 9 | **Edge and Physical AI** | [ExecuTorch](https://github.com/pytorch/executorch); [llama.cpp](https://github.com/ggml-org/llama.cpp); [ROS 2](https://github.com/ros2/ros2); [Navigation2](https://github.com/ros-navigation/navigation2); [Isaac ROS](https://github.com/NVIDIA-ISAAC-ROS) | NVIDIA Jetson/Isaac; Qualcomm robotics/edge stack; Modal/edge inference providers; robotics vendors such as Dexory and Polymath Robotics | Integrate edge runtimes and robotics middleware behind strict safety boundaries. Build packaging, resource-aware placement, observability, and offline lifecycle only around an agreed device/workload; never replace certified control systems. |
| 10 | **Observability and Benchmarking** | [OpenTelemetry](https://github.com/open-telemetry/opentelemetry); [Prometheus](https://github.com/prometheus/prometheus); [MLPerf Inference](https://github.com/mlcommons/inference); [GenAI-Perf](https://github.com/triton-inference-server/perf_analyzer); [lm-evaluation-harness](https://github.com/EleutherAI/lm-evaluation-harness); [Phoenix](https://github.com/Arize-ai/phoenix) | Datadog, Weights & Biases, Arize, cloud monitoring and inference-provider dashboards | Adopt open telemetry and workload-specific evaluation standards. Build reproducible cross-engine result/provenance schemas and regression analysis where existing tools do not cover the whole portfolio. Keep measurements separate from policy decisions. |

Commercial names are examples of products/providers to investigate, not an
assessment of their relative quality, availability, pricing, or current
capabilities. Commercial APIs are useful comparison candidates but must not be
required dependencies for open-source core functionality.

## Cross-domain architecture boundary

The ten domains form a platform through narrow, explicit contracts:

1. **Model Optimization** produces a versioned artifact, transform lineage,
   quality evidence, and declared runtime/device constraints.
2. **Intelligent Execution** chooses only among validated model, engine,
   configuration, and device combinations under a declared policy.
3. **Inference Engine** executes the selected model and owns engine-internal
   kernels, batching, and cache behavior.
4. **Model Serving** exposes request protocols, authentication boundaries,
   quotas, lifecycle, and scaling integration; it does not reimplement engine
   internals.
5. **Hardware Optimization** reports capabilities/resources and owns
   device-specific acceleration; unsupported capability must be explicit.
6. **Distributed AI** provides multi-device/node execution and coordination
   contracts to training and inference; it is not a synonym for serving.
7. **Training Optimization** produces trained/fine-tuned artifacts with
   reproducible recipes and convergence/quality evidence.
8. **Multimodal AI** preserves modality-specific preprocessing, alignment, and
   output semantics while using the selected engines.
9. **Edge and Physical AI** constrains deployment for limited resources,
   offline operation, robotics integration, and physical safety.
10. **Observability and Benchmarking** records correlated execution,
    environment, quality, cost, resource, and energy evidence; it does not
    silently make unreviewed execution-policy changes.

This decomposition is architectural, not a commitment to ten deployable
services. Keep the current implementation small and add a domain component
only when an approved workload needs it.

## How to compare candidates before adopting them

For each candidate, review its actual repository, official documentation,
release history, license, contribution/governance model, open issues, tests,
supported hardware and models, extension points, and benchmark methodology.
Record the exact repository revision and review date for decisions likely to
change. A README is a starting point, not validation.

Use a written comparison for the selected workload. At minimum, assess:

- **Functional fit:** model formats, modality, API/request semantics,
  supported operations, and missing features.
- **Quality and correctness:** same model/task, tokenizer/preprocessing,
  output-equivalence or task-quality checks, and behavior under failure.
- **Efficiency:** latency distribution, throughput, peak host/device memory,
  energy and cost when measured; disclose workload and tuning differences.
- **Portability:** CPU-only operation, supported GPU vendors, ARM/edge, other
  accelerators, and which options require vendor libraries.
- **Operational maturity:** deployment/upgrade behavior, observability,
  security boundaries, multi-tenancy, reliability, and support expectations.
- **Project health and legal fit:** maintenance, tests, release discipline,
  license compatibility, attribution obligations, and sustainable ownership.
- **Integration cost:** optional dependency isolation, adapter stability,
  version compatibility, and cost of keeping the integration healthy.

Classify each resulting capability as one of:

- **Integrate:** an upstream project already owns the capability well; connect
  through supported APIs and retain upstream ownership of internals.
- **Extend:** a bounded missing behavior belongs upstream or in a maintained
  plugin/adapter; prefer upstream contribution when appropriate.
- **Build:** evidence identifies an important gap that cannot be met through
  integration and whose ownership/maintenance is sustainable.
- **Defer:** no validated workload, unacceptable coupling, unclear license,
  insufficient evidence, or no available owner.

Do not combine scores into a universal ranking without workload-specific
weights and pass/fail gates. Publish raw results, environment, unsupported
features, and uncertainty. Never reproduce proprietary or open-source
implementation code without license review; ideas and architectural patterns
must be independently implemented and attributed where required.

## Research sources and coverage limits

The shortlist is based on an initial source-led survey of project READMEs,
official documentation, and project-owned overview pages. The following
selected pages were directly reviewed:

- [llm-d README](https://github.com/llm-d/llm-d/blob/main/README.md) describes
  distributed inference serving/orchestration above engines including vLLM
  and SGLang.
- [LiteLLM README](https://github.com/BerriAI/litellm/blob/main/README.md)
  describes a unified provider SDK/gateway, spend tracking, and routing. Its
  gateway role is not the same as an engine's scheduler.
- [TorchTitan README](https://github.com/pytorch/torchtitan/blob/main/README.md)
  describes a PyTorch-native large-scale training platform and composable
  parallelism.
- [Diffusers README](https://github.com/huggingface/diffusers/blob/main/README.md)
  describes model, scheduler, and pipeline components for diffusion workloads.
- [OpenTelemetry Python README](https://github.com/open-telemetry/opentelemetry-python/blob/main/README.md)
  describes the API/SDK and signal status for Python instrumentation.
- [Navigation2 README](https://github.com/ros-navigation/navigation2/blob/main/README.md)
  describes ROS navigation stack concepts, setup, and plugins.
- The engine-specific survey and sources are maintained in
  [ENGINE_ECOSYSTEM.md](ENGINE_ECOSYSTEM.md).

This is a representative initial shortlist, not a comprehensive comparison,
source-code audit of every listed repository, live product test, or
verification of every advertised feature. We have not installed these
candidates, tested their compatibility, ranked commercial products, or run
comparative performance benchmarks. The next research pass should select a
bounded use case/domain, inspect the relevant repositories and licenses, then
update the comparison with dated evidence before implementation approval.
