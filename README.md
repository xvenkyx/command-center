# Command Center

A personal AI assistant on Telegram and WhatsApp. Text it or send a voice note, and it organizes tasks, fires reminders, reads links and PDFs, researches, remembers and acts, with every step visible in a web dashboard.

Built as a learning project covering 100 AI engineering techniques, planned and run in two-week Scrum sprints.

- Board: Jira project CC
- Status: Sprint S0 (Foundations), 7 to 18 Dec 2026

## Run locally

Needs Docker Desktop (or Docker Engine with the Compose plugin).

```bash
cp .env.example .env   # optional: defaults work without it
docker compose up -d
docker compose ps      # all five services should show (healthy)
```

| Service  | Image                                  | Local address            |
| -------- | -------------------------------------- | ------------------------ |
| Postgres | `pgvector/pgvector:pg17`               | `localhost:5432`         |
| Redis    | `redis:7-alpine`                       | `localhost:6379`         |
| n8n      | `n8nio/n8n`                            | http://localhost:5678    |
| Ollama   | `ollama/ollama`                        | http://localhost:11434   |
| LiteLLM  | `ghcr.io/berriai/litellm-database`     | http://localhost:4000    |

Postgres holds three databases: `command_center` (with the `vector` extension), `n8n` and `litellm`. The init script in `infra/postgres/init` runs only on the first start with an empty volume; to rerun it, `docker compose down -v` (this deletes all local data). The `litellm` database is created by the `litellm-db-init` step on every start, so it also appears on older volumes.

Pull a model into Ollama with `docker compose exec ollama ollama pull llama3.2`.

### Model gateway

Every model call goes through LiteLLM on port 4000, never straight to a provider. The gateway holds the provider keys, tracks spend and enforces the budget. Config: [infra/litellm/config.yaml](infra/litellm/config.yaml).

| Alias           | Model                                               |
| --------------- | --------------------------------------------------- |
| `claude-haiku`  | Claude Haiku 4.5 on Bedrock (app default, cheapest) |
| `claude-sonnet` | Claude Sonnet 5.5 on Bedrock                        |
| `claude-opus`   | Claude Opus 5.5 on Bedrock                          |
| `local`         | `llama3.2` on Ollama (free)                         |

- Claude models run on Amazon Bedrock. Put a Bedrock API key in `.env` as `AWS_BEARER_TOKEN_BEDROCK` (and `AWS_REGION`, default `us-east-1`), turn on access to the Anthropic models in the Bedrock console, then `docker compose up -d litellm`. Model costs in the config are Anthropic list prices, an estimate of Bedrock's. `claude-haiku` runs Haiku 4.5 for now, because AWS has not enabled the 5.5 models on our account yet; Sonnet and Opus 5.5 fail until it does.
- Budget: `max_budget` in the config, in USD, reset at the start of each month. Over budget, every call returns `budget_exceeded`. Keep it a literal number (a test guards this).
- Try it: `uv run python -m command_center.llm "Say hi"` (add `--model claude-opus` for a bigger model)
- Spend so far: `curl -H "Authorization: Bearer sk-cc-local-dev" "http://localhost:4000/user/info?user_id=litellm-proxy-budget"`

App code calls models through `command_center.llm` (the Anthropic SDK pointed at the gateway).

## Develop

Needs [uv](https://docs.astral.sh/uv/) and Python 3.13.

```bash
uv sync                    # create .venv and install dev tools
uv run ruff check .        # lint
uv run ruff format .       # format
uv run pytest              # unit tests
```

CI (`.github/workflows/ci.yml`) runs the same lint, format check and tests on every pull request. Merges to `main` need it to pass.
