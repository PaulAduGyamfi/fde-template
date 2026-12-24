# fde-template

[![ci](https://github.com/PaulAduGyamfi/fde-template/actions/workflows/ci.yml/badge.svg)](https://github.com/PaulAduGyamfi/fde-template/actions/workflows/ci.yml)

A starting point for LLM and agent projects: a working FastAPI service with
streaming, an example agent, API key auth, tests and a Grafana dashboard.

## What you get

**From [llmkit](https://github.com/PaulAduGyamfi/llmkit)**, the installed library that
talks to the model provider:

- **One client** for OpenAI-compatible APIs and Anthropic
- **Streaming**, piece by piece as the model writes
- **Agents** that call your tools
- **Retries and timeouts** when a provider is slow or failing
- **Cost, tokens and speed** logged for every call

**From this repo**, the service around it, which is yours to change:

- **API key auth** on every `/v1` endpoint
- **Clear errors** in one format, even in the middle of a stream
- **Request IDs** on every response and log line
- **JSON logs** for every request and error
- **Telemetry** sent to a ready-made Grafana dashboard, if you turn it on
- **Tests** that need no API key, using a fake provider
- **CI, Docker and Cloud Run** deploys

## Start a project

Needs [uv](https://docs.astral.sh/uv/) and the [GitHub CLI](https://cli.github.com/).

```bash
gh repo create my-project --template PaulAduGyamfi/fde-template --private --clone
cd my-project
make setup
cp .env.example .env   # then fill in the three required values
make dev               # http://127.0.0.1:8000
```

Try it in the browser at <http://127.0.0.1:8000/docs>, or from the terminal with your
`APP_API_KEY`:

```bash
curl localhost:8000/v1/agent \
  -H "Authorization: Bearer $APP_API_KEY" -H 'content-type: application/json' \
  -d '{"model": "gpt-4o-mini", "messages": [{"role": "user", "content": "Where is order A100?"}]}'
```

## Endpoints

| Endpoint | What it does |
|---|---|
| `POST /v1/completions` | Returns the whole reply as JSON |
| `POST /v1/completions/stream` | Sends the reply piece by piece (server-sent events) |
| `POST /v1/agent` | Example agent that can look up an order |
| `GET /healthz` | Health check, no key needed |

## Where things go

| Path | What's there |
|---|---|
| `src/app/core/` | Your business logic. No FastAPI or LLM code here |
| `src/app/agent.py` | The agent's tools. Replace the example with yours |
| `src/app/main.py` | Endpoints |
| `prompts/`, `evals/datasets/`, `data/sample/` | Empty folders for prompts, test sets and sample data |
| `docs/` | Empty pages for discovery, spec, architecture and evals |

## Dashboard

Shows cost, tokens, speed and errors. Needs Docker, but no account.

1. Run `make dashboard`. Only one project's can run at a time.
2. In `.env`, set `OTEL_EXPORTER_OTLP_ENDPOINT=http://127.0.0.1:4319` and restart `make dev`.
3. Open <http://127.0.0.1:3001/d/app>.

![Grafana dashboard with cost, calls, tokens, errors and latency](docs/dashboard.png)

*Sample data.* Prompts and replies are never sent.

For Grafana Cloud, copy the two `OTEL_` values from its **OpenTelemetry** page, writing
`Basic%20` instead of `Basic` and a space. Then import `dashboards/app.json` once.

## Commands

| Command | What it does |
|---|---|
| `make test` | Run the tests |
| `make lint` | Check style and types |
| `make fmt` | Fix formatting |
| `make deploy` | Deploy to Google Cloud Run |

Cloud Run doesn't get your `.env`, so set the three required values on the service.
It won't start without them.

---

Service code copied from [llmsvc](https://github.com/PaulAduGyamfi/llmsvc) v0.1.0.
