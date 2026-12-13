# Module registry

This registry tracks the ten architecture domains separately. Domain names
describe responsibility, not importable packages or completed features. The
only functional module currently implemented is ONNX dynamic INT8
quantization.

| # | Responsibility domain | Current status | Current interfaces / implementation |
|---|---|---|---|
| 1 | Model Optimization | Implemented narrowly: ONNX dynamic signed-INT8; fixture-tested and smoke-benchmarked only. Other transformations planned. | `ai_efficiency.quantization.quantize_model`, `benchmark_pair`; CLI `ai-efficiency quantize` and `benchmark`. Tests: [tests/test_onnx_int8.py](tests/test_onnx_int8.py). Uses NumPy, ONNX, ONNX Runtime CPU, and psutil. |
| 2 | Inference Engine | Architecture/research only; no general engine interface or adapter. ONNX Runtime is called by the quantization benchmark. | Candidate engines and boundaries: [ENGINE_ECOSYSTEM.md](ENGINE_ECOSYSTEM.md). No external engine installed. |
| 3 | Model Serving | Planned; no server or serving API. | KServe, BentoML, Triton Inference Server and other candidates are research-only. |
| 4 | Intelligent Execution | Planned; no router, scheduler, or policy implementation. | Keep model/provider selection distinct from serving and engine execution. |
| 5 | Hardware Optimization | Planned; no shared hardware abstraction. Current quantization benchmark uses ONNX Runtime CPU. | CUDA and other accelerator stacks are not mandatory dependencies. |
| 6 | Distributed AI | Planned; no distributed inference/training implementation. | Framework and orchestration candidates remain unselected. |
| 7 | Training Optimization | Planned; no training/fine-tuning implementation. | Framework and recipe candidates remain unselected. |
| 8 | Multimodal AI | Planned; no vision, speech/audio, video, or multimodal pipeline. | Modality-specific framework candidates remain unselected. |
| 9 | Edge and Physical AI | Architecture/research only; no edge/robotics implementation. | IoT reference architecture is a proposal, not a deployment decision. |
| 10 | Observability and Benchmarking | Local JSON report exists within the quantization module; no shared telemetry or cross-engine benchmark harness. | See [BENCHMARKING.md](BENCHMARKING.md); synthetic fixture is not representative evidence. |
| Cross-domain contracts and adapters | Planned; no shared contract module or external engine/provider adapter. | Add only when multiple approved use cases require stable shared interfaces. |

Do not mark a module “benchmarked” based on the synthetic fixture measurement
as evidence for real models. Record workload, environment, and measurement
artifact/location when a representative evaluation is performed.
