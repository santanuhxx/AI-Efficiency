# AI agent context-loading guide

This guide helps a fresh agent operate without prior conversation history.

## Read in this order

1. [`AGENTS.md`](../AGENTS.md) — mandatory working rules.
2. [`docs/PROJECT_STATE.md`](PROJECT_STATE.md) — concise present-tense status
   and next proposed task.
3. [`README.md`](../README.md) — install and use the working feature.
4. [`MODULE_REGISTRY.md`](../MODULE_REGISTRY.md) — active/planned module
   inventory.
5. For architecture/ecosystem work, read
   [`ARCHITECTURE.md`](../ARCHITECTURE.md) and
   [`ECOSYSTEM_LANDSCAPE.md`](../ECOSYSTEM_LANDSCAPE.md); the landscape is a
   shortlist, not a feature guarantee or adoption decision.
6. For inference-engine work, read
   [`ENGINE_ECOSYSTEM.md`](../ENGINE_ECOSYSTEM.md) and verify upstream
   capabilities at the linked release docs before coding.
7. Relevant engineering pages:
   [`ENGINEERING_STANDARDS.md`](../ENGINEERING_STANDARDS.md),
   [`TESTING.md`](../TESTING.md), and
   [`BENCHMARKING.md`](../BENCHMARKING.md).
8. [`DECISIONS.md`](../DECISIONS.md) and linked ADRs for accepted rationale.

Inspect source/tests and current workspace changes before editing. The
authoritative current state is the code plus `docs/PROJECT_STATE.md`; roadmap
items are not implemented merely because they are described.

## After every task

Update `docs/PROJECT_STATE.md` when implemented/tested/benchmark status,
supported interfaces, limitations, or the next proposed task changes. Keep it
concise and factual: record validation command/results, environment when
relevant, and unresolved blockers. Update `MODULE_REGISTRY.md` and design/usage
docs when the module interface or status changes. Add/update an ADR for a
material architecture decision. Do not maintain a second large duplicated
context document.
