# fde-template

[![ci](https://github.com/PaulAduGyamfi/fde-template/actions/workflows/ci.yml/badge.svg)](https://github.com/PaulAduGyamfi/fde-template/actions/workflows/ci.yml)

A reusable Python service template for spinning up **Forward Deployed Engineering (FDE)** and **Applied AI** engagements from Day 1.

When working directly with a customer, the first week shouldn't go toward wiring up linters, containers, CI, or LLM boilerplate. This template gives every new project a consistent, production-minded baseline—combining a typed FastAPI service, a shared LLM client ([`fde-kit`](https://github.com/PaulAduGyamfi/fde-kit)), structured discovery/architecture docs, and an evaluation scaffold out of the box.

---

## What's Included

| Layer | What it provides |
|---|---|
| **API Baseline** | FastAPI + Pydantic v2 + Uvicorn with a `/health` endpoint and `TestClient` smoke test |
| **Shared LLM Client** | Pre-wired [`fde-kit`](https://github.com/PaulAduGyamfi/fde-kit) (pinned by Git tag) for Anthropic & OpenAI calls with retries, cost tracking, and JSONL telemetry |
| **FDE Engagement Docs** | Ready-to-fill templates for customer discovery, specs, system architecture, eval plans, and ADRs |
| **Prompts & Evals Scaffold** | Dedicated `prompts/` and `evals/datasets/` directories so prompts and test sets stay versioned outside application code |
| **Quality & CI** | `uv` locked dependencies, `ruff` linting/formatting, pre-commit hooks, `pytest`, and GitHub Actions CI |
| **Cloud Deployment** | Non-root `Dockerfile` and one-command Google Cloud Run deploy (`make deploy`) |

---

## Repository Layout

```text
├── src/app/            # FastAPI entrypoint (core business logic stays isolated in src/app/core/)
├── tests/              # Pytest suite (starts with /health smoke test)
├── prompts/            # Versioned prompt files kept separate from application code
├── evals/datasets/     # Golden evaluation datasets for measuring model accuracy
├── data/sample/        # Sample or anonymized customer fixtures
├── docs/
│   ├── DISCOVERY.md    # Customer problem, baseline metrics, and constraints
│   ├── SPEC.md         # Scope, contracts, and acceptance criteria
│   ├── ARCHITECTURE.md # System boundaries and data flow
│   ├── EVALS.md        # Evaluation methodology and release thresholds
│   └── adr/            # Architecture Decision Records (starting with repo strategy)
├── Dockerfile          # Non-root container image built with uv
├── Makefile            # Common commands: setup, dev, test, lint, fmt, eval, deploy
└── CLAUDE.md           # Guardrails for AI-assisted development
```

---

## Built-In Engineering Conventions

Every project created from this template follows four simple rules (documented in [CLAUDE.md](CLAUDE.md)):

1. **Deterministic core first:** Business logic lives in `src/app/core/` and never imports FastAPI or an LLM SDK directly.
2. **One boundary for model calls:** All LLM calls go through `fde_kit.llm.complete` for consistent retries, logging, and USD cost tracking.
3. **Typed contracts:** Pydantic models validate data crossing service and model boundaries.
4. **Reproducible by default:** Locked `uv` environments, automated `ruff` + `pytest` checks in CI, and versioned prompts/datasets.

See [ADR 0001: Repository Strategy](docs/adr/0001-repo-strategy.md) for why each project lives in its own repository backed by the shared `fde-kit` library.

---

## Quickstart

```bash
# 1. Create a repo from this template and install dependencies
cp .env.example .env
make setup

# 2. Run checks and start the local server
make lint
make test
make dev        # http://localhost:8000/health
```

### Common Commands

| Command | Action |
|---|---|
| `make setup` | Install locked dependencies with `uv sync` |
| `make dev` | Start FastAPI with hot reload |
| `make test` | Run `pytest` |
| `make lint` | Run `ruff` lint and format checks |
| `make fmt` | Auto-format and fix lint issues with `ruff` |
| `make eval` | Run the project's evaluation module (`python -m evals.run`) |
| `make deploy` | Build and deploy the container to Google Cloud Run |
