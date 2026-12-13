# Engineering standards

## Design and change scope

- Inspect existing behavior before editing; make a bounded change and preserve
  unrelated work.
- Prefer simple, explicit ownership to generic abstractions. Require a real
  use case before introducing shared frameworks or plugin discovery.
- State lifecycle, device/provider support, input constraints, and failure
  behavior. Unsupported capabilities must be explicit.
- Keep CPU-only use independent of CUDA/ROCm/NPU packages. Optional backends
  belong in optional dependency groups or separately installable integrations.

## Python and dependencies

- Support Python 3.10+ unless a documented compatibility decision changes it.
- Use type hints for public and nontrivial internal APIs; keep static checks
  passing. Format/lint with the versions and settings in `pyproject.toml`.
- Declare runtime dependencies only for active functionality. Keep developer
  and security tools in optional dependency groups.
- Pin dependencies only where reproducibility or compatibility requires it;
  review upgrades and run tests/security checks.
- Do not import optional hardware or service packages at core package import
  time.

## Reliability and errors

- Validate public inputs and report actionable failures; never disguise
  exceptions as successful defaults.
- Catch only errors that can be handled meaningfully; preserve causes when
  translating exceptions.
- Clean up temporary files, processes, sessions, and device resources on
  success and failure.
- Avoid overwriting user artifacts by default. Bound resource-intensive
  operations and make concurrency/lifecycle semantics explicit.
- Treat models and serialized configuration as untrusted inputs; follow
  [SECURITY.md](SECURITY.md).

## Performance and correctness

- Keep a baseline and compare it with the optimized path under the same
  workload, environment, warmup, and measurement procedure.
- Report latency distribution, throughput, memory, hardware/software and
  output quality where relevant. Include energy/cost only when measured with a
  described method.
- Never claim an optimization is faster based solely on operation count,
  quantized size, or a synthetic microfixture.
- Verify model/operator compatibility and output quality for the task; a
  numerical drift metric alone does not establish application accuracy.

## Testing

- Cover expected behavior, invalid inputs, edge cases, and resource/error
  paths. Use local deterministic fixtures by default.
- Mark tests requiring accelerators or representative benchmark inputs; skip
  only with an explicit reason and report skipped hardware coverage separately.
- Never download models/data or run expensive benchmarks in the default unit
  test suite.
- Add regression tests for fixed bugs and run focused checks before broader
  suites.

## Documentation and compatibility

- Update module usage, architecture, registry, and project state when relevant.
- Document installation, configuration, interfaces, limitations, tests, and
  benchmark methodology for completed modules.
- Treat exported functions and CLI commands as public interfaces; discuss
  compatibility implications before changing them.
- Distinguish designed, planned, implemented, tested, benchmarked, and
  production-validated status in every report.
