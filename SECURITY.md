# Security policy

## Reporting

Do not publish exploitable vulnerability details in a public issue. Use the
repository host's private vulnerability-reporting feature when enabled. If it
is unavailable, contact the repository maintainers privately and request a
secure reporting channel. No response-time SLA is established yet.

## Security boundaries

Current code processes local ONNX model files and NPZ inputs. Treat both as
untrusted serialized inputs. Do not enable pickle loading for NumPy archives.
ONNX Runtime/provider parsers process model content; evaluate model provenance
and isolate processing of untrusted artifacts.

Future APIs and serving components must define authentication, authorization,
request isolation, quotas, resource/time limits, secret handling, and graceful
shutdown before exposure. Never store API keys or credentials in source,
fixtures, documentation examples, or committed configuration.

## Reliability and supply chain

- Validate paths and user-controlled configuration; avoid unsafe deserialization
  and shell command construction.
- Bound CPU, memory, GPU, and concurrency use for untrusted workloads.
- Verify artifact provenance/integrity where models cross trust boundaries.
- Keep dependencies minimal and review updates. Run `pip-audit` with the
  optional `security` dependency group.
- Report unsupported hardware/provider fallback explicitly; do not disguise it
  as successful execution.

The project has no formal security release process or designated security team
yet. Maintainers should establish one as deployment-facing components are
introduced.
