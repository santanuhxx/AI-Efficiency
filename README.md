# AI Efficiency

An open-source AI efficiency ecosystem under incremental development. The
architecture is organized around ten responsibilities: model optimization,
inference engine, model serving, intelligent execution, hardware optimization,
distributed AI, training optimization, multimodal AI, edge and physical AI,
and observability/benchmarking. These are architectural goals, not claims
that those capabilities exist today.

**Current implementation:** post-training dynamic signed-INT8 quantization and
paired CPU benchmarking for local ONNX models. It requires no CUDA and does not
download model weights or datasets.

## Project status and documentation

The [project state](docs/PROJECT_STATE.md) records implemented and validated
work plus the next proposed task. Start with the [AI agent guide](docs/AI_AGENT_GUIDE.md)
or [contributor guide](CONTRIBUTING.md).

| Document | Purpose |
|---|---|
| [Project context](PROJECT_CONTEXT.md) | Mission and scope |
| [Architecture](ARCHITECTURE.md) | Layers, ownership, and dependency direction |
| [Ecosystem landscape](ECOSYSTEM_LANDSCAPE.md) | Representative frameworks, vendors, and integrate/extend/build posture across the ten domains |
| [Inference engine ecosystem](ENGINE_ECOSYSTEM.md) | Engine responsibilities, upstream mapping, and integration/build proposal |
| [Enterprise IoT reference architecture](docs/ENTERPRISE_IOT_REFERENCE_ARCHITECTURE.md) | Proposed OT-safe edge/cloud architecture and design gates |
| [Technology stack](TECHNOLOGY_STACK.md) | Current dependencies and deferred options |
| [Directory structure](DIRECTORY_STRUCTURE.md) | Active and planned repository layout |
| [Engineering standards](ENGINEERING_STANDARDS.md) | Implementation and review expectations |
| [Roadmap](ROADMAP.md) | Gated milestones and status definitions |
| [Decisions](DECISIONS.md) | Architecture Decision Records |
| [Module registry](MODULE_REGISTRY.md) | Inventory of active and planned modules |
| [Testing](TESTING.md) | Test suites and execution |
| [Benchmarking](BENCHMARKING.md) | Measurement and reproducibility |
| [Security](SECURITY.md) | Security boundaries and reporting |

## Requirements and installation

Python 3.10 or later is required. The module uses ONNX Runtime's CPU execution
provider; CUDA is neither installed nor required.

```bash
python -m pip install -e ".[dev]"
```

## Quantize an ONNX model

The source model is preserved. The output path must not already exist, and its
parent directory must already exist.

```bash
ai-efficiency quantize model.onnx model-int8.onnx
```

The API is also available as `quantize_model(input_model, output_model)` from
`ai_efficiency.quantization`.

## Architecture and configuration

The quantizer calls ONNX Runtime's dynamic quantization API with signed INT8
weights and stages output beside the destination before publishing it. It
refuses to overwrite the input or an existing output. The benchmark launches
separate worker processes for each model's timing/RSS measurement and a
comparison worker for output drift. Runtime thread configuration uses ONNX
Runtime defaults.

## Benchmark and output validation

Create an NPZ input archive containing an array for every model input. Array
keys must exactly match the ONNX input names; object/pickle arrays are rejected.
The same fixed input tensors are replayed for each inference.

```bash
ai-efficiency benchmark model.onnx model-int8.onnx inputs.npz \
  --warmup-runs 10 \
  --iterations 100
```

The JSON report includes the software/platform/CPU environment, model artifact
sizes, mean/p50/p95 per-inference latency, sequential inference throughput,
process RSS after warmup, and output max/mean absolute error and cosine
similarity. Each timing and RSS measurement runs in a separate CPU process to
avoid keeping both model sessions resident at once. RSS is a post-warmup
snapshot of the complete worker process (including Python and ONNX Runtime),
not a peak-memory measurement. No speedup is assumed or guaranteed.

The benchmark replays one fixed input set; it is a reproducible comparison, not
a substitute for representative workload evaluation. Output drift is reported
but no universal accuracy threshold is imposed. Choose acceptance thresholds
for the model and task being evaluated.
Defaults are 10 warmup runs and 100 measured inferences; both can be changed
with the CLI flags shown above.

## Tests

```bash
python -m pytest
python -m ruff check .
python -m ruff format --check .
python -m mypy
```

The tests generate a small ONNX MatMul fixture locally and require no model
downloads or accelerator hardware. See [testing](TESTING.md) for CI and test
markers.

## Contribution and license status

See [CONTRIBUTING.md](CONTRIBUTING.md) and [SECURITY.md](SECURITY.md) before
contributing or reporting a vulnerability. A project license has not yet been
selected; maintainers should add a license before publishing or accepting
contributions under open-source terms.

## Scope and limitations

- Supports already-exported ONNX models and dynamic signed-INT8 weight
  quantization through ONNX Runtime.
- Models that need graph preprocessing must be preprocessed separately; this
  module does not optimize or rewrite the ONNX graph before quantization.
- Runs measurements using `CPUExecutionProvider`; operators and performance
  vary by model, CPU, and ONNX Runtime build.
- Does not export models, run static/calibration-based quantization, train with
  quantization-aware training, or support other model formats/backends.
- Quantization can alter outputs and can be slower than the original model.
- This fixture validates software behavior only; it is not representative
  evidence of production latency, throughput, memory savings, or accuracy.
