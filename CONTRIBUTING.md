# Contributing

## Project status and terms

Read [AGENTS.md](AGENTS.md), [PROJECT_CONTEXT.md](PROJECT_CONTEXT.md),
[ARCHITECTURE.md](ARCHITECTURE.md), and [docs/PROJECT_STATE.md](docs/PROJECT_STATE.md)
before proposing a change. The project license and contribution terms have not
yet been selected; maintainers must resolve them before accepting contributions
under open-source terms.

## Scope and proposals

- Work on one bounded capability with an identified use case and validation
  plan. Roadmap items are not blanket approval.
- For a new subsystem or material architecture/dependency change, first
  document problem, alternatives, boundaries, hardware impact, risks, and
  acceptance tests; obtain maintainer approval before implementation.
- Do not copy code or infer compatibility from InferX, UMS, or TrainFlow.
- Do not submit model weights, datasets, private material, or credentials.

## Development setup

Python 3.10+ is required. Use a virtual environment and install development
tools:

```bash
python -m venv .venv
. .venv/bin/activate
python -m pip install -e ".[dev]"
pre-commit install
```

Then run the checks described in [TESTING.md](TESTING.md). Install
`.[security]` to run dependency auditing.

## Pull request expectations

- Keep changes focused; add tests for behavior, errors, and edge cases.
- Update user/module docs, registry, and project state when applicable. Add an
  ADR for material architectural decisions.
- Include commands and actual test results. Report skips and limitations.
- Performance changes require the reproducible evidence specified in
  [BENCHMARKING.md](BENCHMARKING.md); do not claim gains from synthetic
  fixtures.
- Review generated files and artifacts; never commit secrets, local model
  weights, caches, or unrequested benchmark data.

## Versioning and releases

The package currently declares `0.1.0`. Until a release policy is adopted,
maintainers should treat interfaces as pre-1.0 and document any breaking
change. No release automation or compatibility guarantee is established.
