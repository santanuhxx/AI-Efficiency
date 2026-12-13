# Enterprise IoT AI reference architecture

- **Status:** proposed target architecture; not approved as a deployment design
- **Implementation status:** documentation only; no IoT components implemented
- **Production status:** not deployed, load-tested, security-assessed, or
  production-validated
- **Scope:** enterprise AI efficiency for IoT/operational-technology (OT)
  workloads, including edge/cloud inference and optional LLM assistance

This design is intentionally technology-neutral where business, regulatory,
device, and operating requirements are unknown. It should be refined with
operators and security/safety owners before implementation. This project is
not a PLC/SCADA controller and must not become an unaudited route for an LLM
to issue physical control commands.

## 1. Design goals and constraints

### Goals

- Support intermittent connectivity, bounded edge resources, and cloud/edge
  workload placement.
- Keep time-sensitive and safety-critical control loops in certified,
  deterministic OT systems.
- Separate data collection, AI inference, policy, and physical control.
- Support telemetry, time-series, vision, and optional natural-language
  assistance without making every workload an LLM problem.
- Keep tenant/site/device identity, provenance, resource limits, audit, and
  operations visible across deployments.
- Allow the inference engine to vary by model, device, and workload.

### Assumptions that require owner confirmation

No industry vertical, protocol inventory, cloud provider, device fleet size,
retention period, availability target, data residency requirement, regulatory
profile, safety certification, model, or target production hardware has been
selected. “Enterprise IoT” is a domain, not a sufficient performance workload
or deployment specification.

### Non-goals

- Replacing an OT historian, broker, SCADA, PLC, safety instrumented system,
  device-management fleet, or enterprise identity provider.
- Sending AI-generated commands directly to actuators or control networks.
- Requiring a particular cloud, broker, time-series database, vector database,
  container orchestrator, or GPU.
- Claiming production readiness or latency/accuracy benefits from this design.

## 2. Logical architecture

```text
                  ENTERPRISE / CLOUD TRUST ZONE
┌───────────────────────────────────────────────────────────────────┐
│ Tenant/site control plane                                         │
│ Device/model inventory · policy · rollout approvals · audit       │
│                         │                                         │
│ User/API boundary ─── authn/authz ─── read-only AI applications   │
│                         │                                         │
│ Workload router / job queue (later; explicit policy, no magic)     │
│       ┌─────────────────┴──────────────────────┐                  │
│       │                                        │                  │
│ Non-LLM analytics runtime              LLM serving integration    │
│ time-series / vision / audio            vLLM / SGLang / other     │
│       │                                        │                  │
│       └──────── typed outputs / evidence ──────┘                  │
│                         │                                         │
│ telemetry ingest ─ schema/quality ─ durable event and data stores │
│                         │                                         │
│ observability, model registry/artifacts, evaluation and audit     │
└─────────────────────────┬─────────────────────────────────────────┘
                          │ authenticated, filtered, bounded connection
                OT / INDUSTRIAL DMZ BOUNDARY
                          │
┌─────────────────────────┴─────────────────────────────────────────┐
│ EDGE / SITE TRUST ZONE                                              │
│ OPC UA/MQTT protocol adapters → validation/normalization/buffering │
│      ├── deterministic rules / signal processing                   │
│      ├── local non-LLM inference runtime                            │
│      ├── optional local LLM inference for read-only assistance      │
│      └── store-and-forward telemetry / approved advisory events     │
└──────────────────────────┬────────────────────────────────────────┘
                           │ read-only, least-privilege observation
┌──────────────────────────┴────────────────────────────────────────┐
│ DEVICES / OT SYSTEMS: sensors, cameras, PLCs, SCADA, safety systems │
│ Existing deterministic control and interlocks remain authoritative │
└────────────────────────────────────────────────────────────────────┘

There is no AI-to-actuator command path in this architecture.
```

The zones are logical trust boundaries, not a prescribed network topology.
Actual OT zoning, conduit rules, firewall placement, and safety requirements
must be designed with the site's OT/security owners.

## 3. Component responsibilities

| Component | Responsibility | Explicit boundary | Status |
|---|---|---|---|
| Device and OT systems | Produce measurements/events and retain existing control logic | AI platform does not replace PLC/SCADA, safety interlocks, or control authority | External |
| Site/edge gateway | Terminate approved site protocols; validate identity/schema; normalize timestamps/units; apply bounded local buffering and optional local inference | No unrestricted bridge between enterprise and OT networks; no AI actuation | Planned |
| Protocol adapters | Convert supported protocol messages to canonical telemetry envelopes and back only for explicitly approved non-control functions | Protocol-specific parsing/security stays in the adapter; never assume all devices share semantics | Planned |
| Telemetry envelope/schema | Carry tenant/site/device identity, metric/event, timestamp, unit, quality, provenance, schema version, and correlation ID | Reject/quarantine malformed, stale, unauthenticated, or out-of-policy records | Planned |
| Ingest/event transport | Authenticate producers, validate/enforce quotas, handle backpressure and durable delivery where required | A broker is transport, not canonical storage or business policy | Planned |
| Stream and batch processing | Window/resample/join/aggregate telemetry; produce features and quality flags | Keep deterministic transformations separate from learned inference | Planned |
| Non-LLM inference | Run anomaly detection, forecasting, classification, or vision/audio models using workload-appropriate runtimes | Model-specific quality thresholds; no LLM required for numeric analytics | Planned |
| LLM operations assistant | Explain telemetry and approved runbook material, summarize evidence, answer read-only questions | No direct control commands; cite data/time ranges and disclose missing/stale context | Proposed use case |
| Model/artifact management | Record immutable model/version/hash/license, format, preprocessing, quantization, runtime compatibility, evaluation and approval | Registry metadata is not permission to execute a model | Planned |
| Control plane | Maintain tenant/site/device/model configuration, policy, rollout state, capability facts, and operator approvals | Does not execute kernels or override local safety controls | Planned |
| Serving/runtime integrations | Start/connect to selected engines and report capability/version/health/errors | External engine owns its scheduler, KV cache, kernel, and model execution | Planned |
| Storage tiers | Store time-series, events, raw media, features, artifacts, and audit records with explicit retention/access policy | Choose technology only after scale/query/retention/residency needs are known | Planned |
| Identity and policy | Authenticate services/devices/users, scope authorization to tenant/site/device/action, rotate credentials | Central identity integrations must not erase local site authorization requirements | Planned |
| Observability/audit | Correlate requests and inference with tenant/site/model/data provenance; collect health/performance/security events | Avoid logging secrets or unnecessary raw telemetry/personal data | Planned |
| Deployment lifecycle | Signed packages/config, staged rollout, health gates, rollback and offline recovery | No automatic production rollout based only on model score or LLM output | Planned |

## 4. Data and inference flows

### Telemetry ingestion

1. A site gateway authenticates the source through an approved protocol
   adapter. Credentials/certificates are provisioned outside source code.
2. The adapter verifies identity and validates the message envelope, payload
   size, schema version, timestamp, unit, and site/device scope.
3. Invalid, stale, replayed, or out-of-policy records are rejected or isolated
   with an explicit reason; they are not silently coerced into valid-looking
   telemetry.
4. Valid messages receive a correlation/event identity and flow through
   bounded edge buffering. At the cloud/DMZ boundary, ingress re-authenticates,
   applies authorization and quotas, and records the source/provenance.
5. Consumers persist/process only the approved fields and retention class.
   Store-and-forward delivery must define duplicate handling, ordering
   tolerance, expiry, storage limits, and behavior when the buffer fills.

### Non-LLM analytics

1. A deterministic feature pipeline handles units, resampling, missing data,
   quality flags, and time windows.
2. A model manifest binds model hash/version, preprocessing, input schema,
   expected outputs, runtime, device constraints, and acceptance criteria.
3. The selected runtime validates inputs/resources and runs the model.
4. Results include model/version, input interval, confidence/quality,
   timestamps, and provenance; stale or incomplete data is explicitly marked.
5. An alert/advisory is emitted to a human/application workflow. Existing OT
   controls retain authority.

### LLM operations assistance

1. A user or approved service submits an authenticated question scoped to a
   tenant/site/device.
2. A policy layer retrieves only authorized telemetry summaries and approved
   runbook/manual material; provenance and timestamps accompany context.
3. A selected LLM engine generates an explanation or structured advisory.
4. Output is checked against the application contract, including citation and
   tool permissions. Tool access is read-only by default.
5. The response exposes supporting evidence, uncertainty, stale/missing data,
   and model identity. A user action cannot be executed as an actuator command
   through this AI path.

Treat retrieved device text, logs, manuals, and alerts as untrusted input.
Prompt instructions must not grant access beyond the authenticated principal's
site/device policy.

## 5. Runtime and engine placement

- **Cloud/server LLM:** vLLM is one candidate for general serving;
  SGLang is a candidate for repeated-prefix/agentic request patterns;
  TensorRT-LLM is an optional NVIDIA-specific optimization candidate after
  model/device feasibility is proven.
- **Edge/local LLM:** llama.cpp is a candidate where GGUF, CPU/hybrid execution,
  constrained memory, or offline operation is required. Validate the exact
  backend/device/operator/model combination.
- **Non-autoregressive workloads:** ONNX Runtime and its execution providers
  are candidates for ONNX CV, audio, embedding, or tabular/time-series models.
  Model-specific frameworks may be more appropriate; decide per workload.
- **Selection policy:** choose only among validated deployments satisfying
  workload quality, device, license, privacy, memory, and latency constraints.
  If no candidate satisfies policy, return an explicit unsupported/error
  result; do not silently route to cloud or another tenant's resources.
- **Portability:** the control plane stores desired intent/capability metadata;
  it does not pretend compiled engines, quantization formats, or KV-cache
  layouts are portable across runtimes.

No engine, model, or target device is selected for this reference architecture.
The current work is architecture/research only; no model is selected or
benchmarked.

## 6. Cross-cutting production requirements (design gates)

### Safety and OT separation

- AI inference is advisory and read-only in the initial architecture.
- No LLM-generated code, shell, PLC write, method invocation, or actuator
  command is executed.
- Any future control-related workflow requires a separate hazard analysis,
  safety owner, authenticated human approval, deterministic validation,
  independent interlocks, explicit audit, and an approved change to this
  architecture. An LLM response is never itself a safety control.
- Design network zones/conduits with OT operators; do not expose control
  networks to a general-purpose AI gateway.

### Security and multi-tenancy

- Authenticate devices/services/users; authorize at tenant, site, device, data,
  model, and operation levels; default deny.
- Separate tenant data, caches, artifacts, credentials, request context, and
  logs. Test cross-tenant isolation explicitly.
- Encrypt sensitive data in transit and at rest according to enterprise policy;
  use a secret manager/TPM or site credential store, not configuration files.
- Sign/verify software, model, and configuration artifacts; track origin,
  hash, license, scan/evaluation state, and rollback version.
- Bound input sizes, timeouts, concurrency, retries, queues, memory/GPU
  allocation, and per-tenant usage. Prevent one tenant or device from
  exhausting a shared runtime.
- Keep audit trails access-controlled and redact credentials and unnecessary
  sensitive telemetry.

### Resilience and lifecycle

- Edge service must define offline behavior, bounded store-and-forward, disk
  exhaustion response, duplicate/reordering handling, reconnect recovery, and
  stale-data signaling.
- Use health gates, staged/canary rollout, explicit approval, rollback, and
  last-known-good models/configuration. Do not update safety-critical endpoints
  automatically.
- Define idempotency and retry behavior for all event/command-like messages;
  AI responses remain non-actuating in the initial system.
- Graceful shutdown flushes only within configured limits and must not block
  existing OT control.
- Define SLOs and disaster/recovery objectives with operators before choosing
  infrastructure or calling any component production-ready.

### Observability and data governance

- Correlate request, input interval, model/artifact, engine build/configuration,
  device/site, and output while respecting tenant access controls.
- Record queue/backpressure, dropped/stale messages, inference errors,
  latency/throughput, host/device memory, rollout status, and audit events.
- Treat energy and cost as measured metrics only; no estimates are presented as
  observations.
- Set data minimization, residency, retention, deletion, and model-training
  reuse policies before collecting production telemetry.
- OpenTelemetry is a candidate instrumentation convention; the telemetry
  backend and storage are separately selected.

## 7. Candidate technology map

Choices below are candidates, not dependencies or vendor selections.

| Concern | Candidate | Why it may fit | Decision still required |
|---|---|---|---|
| Industrial device information and secure services | OPC UA | Platform-independent information model, discovery, subscriptions, certificates, signing/encryption and auditing | Device/PLC support, profiles, certificates, network zoning, information model |
| Lightweight publish/subscribe telemetry | MQTT 5 | OASIS-standard pub/sub protocol with IoT-oriented transport | Broker placement, QoS/ordering, identity, retained messages, topic ACLs, offline semantics |
| OT security guidance | NIST SP 800-82 Rev. 3 (with Rev. 4 draft tracked) | OT-specific performance, reliability, safety, and security considerations | Site risk assessment and sector/regulatory controls |
| General model interchange | ONNX | Existing active project dependency and execution-provider model | Per-model operator support, preprocessing, provider placement/fallback behavior |
| LLM serving | vLLM / SGLang | Upstream serving implementations with different workload strengths | Model/device/version support, memory and quality fit |
| NVIDIA optimized LLM | TensorRT-LLM | NVIDIA-specific optimized runtime/toolchain | Exact GPU/software/model support and compilation lifecycle |
| Edge/local model inference | llama.cpp | CPU/hybrid and broad backend ecosystem around GGUF | Backend maturity, model provenance/quantization, target memory and latency |
| Telemetry instrumentation | OpenTelemetry | Vendor-neutral traces/metrics/logs instrumentation; not a storage backend | Collector deployment, data policy, backend, cardinality/overhead budgets |
| Event transport/storage | MQTT broker, stream bus, time-series/object store | Select based on edge delivery, throughput, query and retention requirements | Fleet scale, retention, ordering, durability, residency, operations and cost |
| Secrets/artifact management | Enterprise secret manager, PKI, signed artifact store | Central rotation and provenance controls | Existing identity/PKI, signing roots, offline trust and key recovery |

Do not install every candidate or add them all to the base Python dependency
set. MQTT/OPC UA implementation libraries, brokers, databases, orchestration,
and observability backends will be selected only after requirements and
deployment topology are known.

## 8. Proposed implementation sequence

The current phase is architecture and requirements definition only.

1. **Domain discovery:** identify IoT vertical, asset types, source protocols,
   data classes, read-only user journeys, edge/cloud boundary, tenant model,
   operational ownership, and regulatory/safety constraints.
2. **Architecture review:** have OT, security, application, and operations
   owners review trust zones, data flows, failure modes, and non-goals. Resolve
   which system owns identity, device management, broker, storage, and model
   rollout.
3. **Workload definition:** specify an offline, safe benchmark corpus or
   simulator with representative telemetry/runbooks, expected outputs, data
   rights, quality rubric, and resource limits. Synthetic cases validate
   software contracts only; they do not prove enterprise quality.
4. **Engine feasibility:** when authorized, acquire an approved local model
   artifact, verify its hash/license/provenance, and test the selected runtime
   in an isolated environment. First gate is load and valid output; record
   failures as first-class results.
5. **Component implementation:** implement only the smallest reviewed
   protocol/data/model/engine boundary needed for the chosen workload. Keep
   external engines out of the core installation and test failure/offline/
   tenant-isolation paths.
6. **Benchmark and quality gate:** compare baseline/candidate under an
   approved representative load, measure system metrics, assess task quality,
   and publish methodology/results without unverified claims.
7. **Production readiness:** complete threat model, OT/safety review, privacy,
   operational/SLO, deployment/rollback, disaster recovery, support, licensing,
   and production-site validation as separate gates.

No code, engine dependency, model download, or benchmark run is authorized by
this architecture document alone.

## 9. Open decisions

1. What enterprise IoT vertical and read-only first user journey?
2. Which telemetry protocols, device information models, units, clock
   synchronization, and data-quality semantics are required?
3. Is the first deployment edge-first, cloud-first, or hybrid? What is the
   actual production hardware, memory, offline duration, and network quality?
4. Which tenant/site identity, SSO, PKI, secret store, and access-control
   systems must integrate?
5. What data classes, residency, retention, deletion, and consent policies
   apply?
6. Which model/artifact may be used, under what license and security review?
7. What output quality, latency, throughput, resource, availability, and cost
   targets are accepted, and by which owner?
8. Does the use case remain read-only? Any change to that boundary requires a
   separate, explicit safety architecture review.

## 10. References

Reviewed 2026-11-10:

- [OASIS MQTT specifications](https://mqtt.org/mqtt-specification/).
- [OPC Foundation: OPC UA architecture, security and information modeling](https://opcfoundation.org/about/opc-technologies/opc-ua/).
- [NIST SP 800-82 Rev. 3: Guide to Operational Technology Security](https://csrc.nist.gov/pubs/sp/800/82/r3/final). NIST also lists an initial Rev. 4 public draft; track updates and re-review before deployment.
- [OpenTelemetry overview](https://opentelemetry.io/docs/what-is-opentelemetry/).
- [Inference engine ecosystem comparison](../ENGINE_ECOSYSTEM.md).

Standards and vendor capabilities may change. Site-specific security and safety
requirements supersede this generic reference design.
