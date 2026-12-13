# Technology stack strategy

Select dependencies for an implemented workload, not because they appear in
the long-term vision. Current required dependencies serve only the ONNX
quantization/benchmark module. Hardware- and service-specific technologies
remain optional until a concrete module is approved.

## Current dependencies and tooling

| Technology | Why / module | Required? | Hardware compatibility | Alternatives and maintenance |
|---|---|---|---|---|
| Python 3.10+ | Public API, CLI, quantization orchestration | Required language | CPU and any device with supported Python/runtime wheels | Keep orchestration portable; native code only for measured bottlenecks |
| NumPy | Input arrays and benchmark output/drift calculations | Required runtime dependency for current module | CPU; array-level operations, no CUDA requirement | Framework tensors could serve framework-native modules; avoid forcing PyTorch into core |
| ONNX | Read/create interchange-format models and local test fixture | Required runtime dependency for current module | Hardware-neutral interchange format | Native framework formats belong in optional integrations if a real use case warrants them |
| ONNX Runtime CPU | Dynamic INT8 transform and CPU model execution in benchmark workers | Required runtime dependency for current module | CPU provider; no CUDA requirement | Other ONNX Runtime provider packages or engines only as separately scoped optional backends |
| psutil | Report process RSS and CPU counts in benchmark environment | Required runtime dependency for current module | OS-dependent fields can be unavailable; code reports CPU model as nullable | Native OS APIs are possible but less portable; avoid silently reporting unsupported metrics |
| setuptools | PEP 517 build/editable installation | Build-time requirement, not runtime API | Host Python packaging tool | Revisit only if package/build requirements justify another backend |
| pytest | Unit/integration/error tests | Development extra (`dev`) | CPU tests now; hardware tests opt-in | Standard-library tests are insufficient for current fixture workflow |
| Ruff | Lint and formatting | Development extra (`dev`) | Host development tool | One configured tool avoids separate formatter/linter configuration |
| mypy | Static type checking | Development extra (`dev`) | Host development tool | Pyright is a viable alternative; do not run both without a use case |
| pre-commit | Run configured local lint/format hooks | Development extra (`dev`) | Host development tool | CI runs checks independently; pre-commit is convenience, not a bypass |
| pip-audit | Audit resolved Python packages for known advisories | Optional `security` extra and CI security job | Host/network required for advisory data | OSV-based scanners are alternatives; review findings instead of blanket ignoring |

Dependency versions are lower-bounded, not fully locked. Reproducible releases
will need an explicit lock/release strategy; local smoke tests are not a
dependency compatibility guarantee.

## Deferred technologies

| Technology | Candidate use | Dependency policy | Alternatives / selection gate | Maintenance considerations |
|---|---|---|---|---|
| PyTorch / torchao | PyTorch model optimization, QAT, framework-native quantization | Optional extra/integration, never core-required by default | ONNX Runtime or format-specific tools; compare model/operator and hardware support | Match versions and accelerator wheels; version compatibility can be coupled to PyTorch |
| CUDA | NVIDIA-specific kernels/runtime | Optional, isolated backend | CPU, ROCm where supported, vendor runtimes | Driver/toolkit/device matrix and CI hardware required |
| ROCm | AMD GPU backend where the chosen workload is supported | Optional, isolated backend | CPU or other supported runtimes | Support matrix varies by framework, GPU, and OS |
| C++ | Profiled performance-critical kernels or runtime integration | Build/optional component only after measurable need | Python/native runtime APIs, vendor engines | Compiler/ABI, packaging, and platform complexity |
| Triton | Custom GPU kernels with demonstrated benefit | Optional accelerator-specific component | Vendor libraries, CUDA/C++ kernels, portable backends | Kernel portability and compiler/device support must be tested |
| FastAPI | Possible HTTP serving adapter | Optional service extra if a service is implemented | ASGI alternatives or direct embedding into UMS | HTTP/auth/resource policy and deployment lifecycle are larger than the framework dependency |
| Redis | Distributed cache/coordination for a demonstrated workload | Optional service integration | In-process cache, database/object store, other coordination systems | Operational state, eviction, network failure, and security must be tested |
| Prometheus / Grafana | Service telemetry and dashboards | Optional deployment/observability integration | OpenTelemetry-compatible exporters and other metrics backends | Avoid coupling library APIs to a single monitoring deployment |
| Docker | Reproducible deployment packaging | Optional deployment artifact | Native packages, OCI-compatible alternatives | Image provenance, size, security updates, and device passthrough |
| Ray | Candidate distributed task execution/training integration | Optional integration only after workload selection | PyTorch DDP/FSDP, job schedulers, other orchestration | Adds control-plane/runtime complexity; prove fit before adoption |
| Open-source model artifacts | Representative task evaluation | Never bundled/downloaded automatically by core package | Maintainer-supplied local export/fixtures | Track license, provenance, size, reproducibility, and security separately |

## Selection rules

1. Prefer the least complex established tool that meets a demonstrated workload.
2. Keep core CPU installation free of GPU, web-service, distributed, and
   monitoring dependencies.
3. Isolate provider-specific APIs and make device requirements explicit.
4. Check license, maintenance activity, Python/platform compatibility, and
   vulnerability history before adopting a dependency.
5. Add a dependency decision to an ADR when it materially affects the public
   architecture or supported deployments.

No deferred technology in this document is installed or supported by the
current package unless listed in the “Current dependencies and tooling” table.
