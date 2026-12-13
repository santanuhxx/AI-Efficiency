# Benchmarking methodology

## Evidence required for performance claims

Every optimization comparison must identify:

1. Baseline implementation and optimized implementation.
2. Model/artifact provenance, workload, input shapes, batch/concurrency, and
   warmup/iteration policy.
3. Hardware, OS, runtime/provider, library versions, relevant device/CPU
   settings, and software environment.
4. Latency distribution (at least p50/p95; p99 when the sample count supports
   it), throughput, and memory. Add energy/cost only with a reproducible
   measurement method.
5. Output equivalence or task-level quality checks and acceptance thresholds
   chosen for that workload.
6. Raw results or a reproducible report location, including failures and
   skipped hardware checks.

Do not interpret a smaller artifact or fewer operations as proof of faster
execution. Do not claim general performance from synthetic fixtures or one
hardware target.

## Active ONNX benchmark

Install the package and prepare an NPZ archive with one array per model input,
keyed exactly by ONNX input name. The same arrays are replayed for every
sequential inference. Current command:

```bash
ai-efficiency benchmark baseline.onnx quantized.onnx inputs.npz \
  --warmup-runs 10 --iterations 100
```

The CLI runs timing/RSS workers in separate processes, always requests
`CPUExecutionProvider`, then compares outputs. The JSON schema reports
environment, artifact bytes, mean/p50/p95 latency, sequential inferences per
second, post-warmup process RSS, and max/mean absolute error and cosine
similarity.

## Interpretation and limitations

- Throughput is sequential replay throughput, not concurrent serving capacity.
- RSS is a point-in-time whole-process snapshot after warmup, not peak model
  memory or incremental model-only memory.
- Startup/load time, energy, cost, GPU utilization/VRAM, P99, and confidence
  intervals are not measured by the current harness.
- Only the one supplied input tensor set is quality-checked; drift metrics do
  not establish task-level accuracy.
- Small samples and scheduler noise can dominate microsecond-scale workloads.
- Report the exact iteration count and avoid presenting fixture measurements
  as representative.

Do not run downloaded models or expensive workloads in the default test suite.
Representative benchmarks require an explicitly selected model, lawful local
artifact, workload, hardware, and acceptance criteria.
