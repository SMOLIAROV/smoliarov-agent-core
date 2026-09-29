# SMOLIAROV AI Agent Core

Core of the SMOLIAROV chat agent: an HTTP API for the widget and a console runtime backed by an LLM (Ollama). The repo combines the **api** layer (FastAPI, PostgreSQL, Redis, sessions, auth) and the **runtime** layer (prompts, agent, Ollama integration).

## Features

- **Anonymous auth** — session token without registration.
- **Email + verification code** — request a code, verify, create or attach a user.
- **Session validation** — Bearer token check.
- **Chat** — conversation with the agent (requires an active session).
- **Health** — service liveness check.

## Repository layout

```
api/                 # FastAPI application
  core/              # config, security, exceptions
  db/                # SQLAlchemy models and DB session
  endpoints/v1/      # auth, chat, health
runtime/             # agent, prompts, Ollama client, console chat
alembic/             # PostgreSQL migrations
tests/               # pytest (mostly api/auth today)
main.py              # local console chat (no API)
```

## Requirements

- Python **3.11+**
- PostgreSQL
- Redis (chat / conversation history)
- [Ollama](https://ollama.com/) with the model you use (default in `runtime/config.py`: `qwen2.5:7b`)

## Quick start

### 1. Environment

```bash
python -m venv .venv
# Windows
.venv\Scripts\activate
# Linux / macOS
source .venv/bin/activate

pip install -e ".[dev]"
```

### 2. Environment variables

Copy the template and fill in values:

```bash
cp .env.example .env
```

Main variables (nested settings use `__`; see `api/core/config.py`):

| Variable | Purpose |
|----------|---------|
| `WIDGET_URL` | Frontend origin for CORS |
| `AUTH__TOKEN_SECRET` | Secret for signing session tokens |
| `AUTH__TOKEN_TTL_DAYS` | Session lifetime (days) |
| `DB__*` | PostgreSQL connection |
| `REDIS__*` | Redis connection |
| `OLLAMA_HOST` | Ollama URL (runtime and chat) |

### 3. Database

Create a database and run migrations:

```bash
alembic upgrade head
```

### 4. Run the API

```bash
uvicorn api.main:app --host 0.0.0.0 --port 4000 --reload
```

OpenAPI docs: `http://localhost:4000/docs`

### 5. Docker Compose

Starts the API and Redis (PostgreSQL must run elsewhere or be added to `docker-compose.yml`):

```bash
docker compose up --build
```

The API listens on port **4000**.

### 6. Console agent (no API)

```bash
python main.py
```

## API (prefix `/v1`)

### Health

| Method | Path | Description |
|--------|------|-------------|
| `GET` | `/v1/health` | `{ "status": "ok" }` |

### Auth

| Method | Path | Body | Response |
|--------|------|------|----------|
| `POST` | `/v1/auth` | `{}` or `{ "email": "user@example.com" }` | `{ "session_token" }` or `{ "status": "success" }` |
| `POST` | `/v1/auth/verif` | `{ "email", "code" }` (6 digits) | `{ "session_token" }` |
| `POST` | `/v1/auth/validate` | header `Authorization: Bearer <token>` | `{ "valid": true }` |

Typical email flow:

1. `POST /v1/auth` with email — a code is generated (currently logged on the server; email delivery is TODO).
2. `POST /v1/auth/verif` with email and code — session token.
3. `POST /v1/auth/validate` or `/v1/chat` requests with the Bearer token.

### Chat

| Method | Path | Auth | Body |
|--------|------|------|------|
| `POST` | `/v1/chat` | Bearer session token | `{ "conversation_id", "message" }` |

## Tests

Coverage focuses on **auth** (`tests/api/`): Pydantic schemas, verification codes, repositories, services (unit tests with mocks), and HTTP integration tests.

### Setup

1. Create a dedicated PostgreSQL test database.
2. Copy `.env.example` to `.env.test` and set `DB__NAME=smoliarov_agent_test` (and other fields).
3. `.env.test` is in `.gitignore` — do not commit secrets.

```bash
pip install -e ".[dev]"
pytest
```

Optional:

```bash
pytest -v
pytest --cov=api --cov-report=term-missing
```

Tests create the schema with `Base.metadata.create_all` and roll back a transaction after each case (`tests/conftest.py`); Alembic is not run in the test suite.

## License

[MIT License](LICENSE) — Copyright (c) 2026 Smoliarov Denis Nikolaevich.
