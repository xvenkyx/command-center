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
docker compose ps      # all four services should show (healthy)
```

| Service  | Image                     | Local address            |
| -------- | ------------------------- | ------------------------ |
| Postgres | `pgvector/pgvector:pg17`  | `localhost:5432`         |
| Redis    | `redis:7-alpine`          | `localhost:6379`         |
| n8n      | `n8nio/n8n`               | http://localhost:5678    |
| Ollama   | `ollama/ollama`           | http://localhost:11434   |

Postgres holds two databases: `command_center` (with the `vector` extension) and `n8n`. The init script in `infra/postgres/init` runs only on the first start with an empty volume; to rerun it, `docker compose down -v` (this deletes all local data).

Pull a model into Ollama with `docker compose exec ollama ollama pull llama3.2`.

## Develop

Needs [uv](https://docs.astral.sh/uv/) and Python 3.13.

```bash
uv sync                    # create .venv and install dev tools
uv run ruff check .        # lint
uv run ruff format .       # format
uv run pytest              # unit tests
```

CI (`.github/workflows/ci.yml`) runs the same lint, format check and tests on every pull request. Merges to `main` need it to pass.
