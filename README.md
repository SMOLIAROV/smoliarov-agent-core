# SMOLIAROV AI Agent Core

Core of the SMOLIAROV chat agent: an HTTP API for the widget backed by an LLM (Ollama). The repository combines the **api** layer (FastAPI, PostgreSQL, Redis, sessions, auth) and the **runtime** layer (prompts, agent, Ollama integration).

## Features

- **Anonymous auth** — create a session without registration.
- **Email verification** — request or resend a verification code, then create a session after verification.
- **Session validation** — validate a bearer session token.
- **Chat** — conversation with the agent (requires an active session).
- **Health** — service liveness check.

## Repository layout

```
api/                 # FastAPI application
  core/              # config, security, exceptions
  db/                # SQLAlchemy models and DB session
  endpoints/v1/      # auth, chat, health
runtime/             # agent, prompts, Ollama client
alembic/             # PostgreSQL migrations
tests/               # pytest tests
```

## Requirements

- Python **3.11+**
- PostgreSQL
- Redis (chat / conversation history)
- [Ollama](https://ollama.com/) with the model configured in `runtime/config.py` (default: `qwen3:8b`)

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

Main variables (nested settings use `__`; see `.env.example` and `api/core/config.py`):

| Variable | Purpose |
|----------|---------|
| `WIDGET_URL` | Frontend origin for CORS |
| `AUTH__TOKEN_SECRET` | Secret for signing session tokens |
| `AUTH__TOKEN_TTL_DAYS` | Session lifetime (days) |
| `DB__HOST`, `DB__PORT`, `DB__USER`, `DB__PASSWORD`, `DB__NAME` | PostgreSQL connection |
| `REDIS__HOST`, `REDIS__PORT`, `REDIS__PASSWORD` | Redis connection |
| `OLLAMA_HOST` | Ollama URL used by runtime and chat |

The example uses `localhost` service addresses for running the API directly on
your machine. With Docker Compose, set `REDIS__HOST=redis`. PostgreSQL and Ollama
must be reachable from the API container; host-installed services can be
addressed as `host.docker.internal` (for example,
`OLLAMA_HOST=http://host.docker.internal:11434`).

### 3. Database

Create a PostgreSQL database and run migrations:

```bash
alembic upgrade head
```

### 4. Run the API

```bash
uvicorn api.main:app --host 0.0.0.0 --port 4000 --reload
```

OpenAPI docs: `http://localhost:4000/docs`

### 5. Docker Compose

Starts the API and Redis. PostgreSQL and Ollama must run separately and be
reachable from the API container:

```bash
docker compose up --build
```

Set `REDIS__HOST=redis` in `.env` before starting. The API listens on port
**4000**. Pull the default Ollama model with `ollama pull qwen3:8b`.

## API (prefix `/v1`)

### Health

| Method | Path | Description |
|--------|------|-------------|
| `GET` | `/v1/health` | Liveness check; returns `{ "status": "ok" }` |

### Auth

| Method | Path | Body | Response |
|--------|------|------|----------|
| `POST` | `/v1/auth` | `{}` for anonymous auth, or `{ "email": "user@example.com" }` to request an email code | `{ "session_token": "..." }` for anonymous auth, `{ "status": "success" }` for email auth |
| `POST` | `/v1/auth/resend` | `{ "email": "user@example.com" }` | `{ "status": "success" }` |
| `POST` | `/v1/auth/verif` | `{ "email": "user@example.com", "code": "123456" }` | `{ "session_token": "..." }` |
| `POST` | `/v1/auth/validate` | Session token in the `Authorization` header | `{ "valid": true }` |

Typical email flow:

1. `POST /v1/auth` with an email. A six-digit code is generated; email delivery
   is not implemented yet, so the code is printed by the API process.
2. If needed, `POST /v1/auth/resend` with the same email to request another
   code. Resend requests have a 30-second cooldown.
3. `POST /v1/auth/verif` with the email and code to receive a session token.
4. Send the token in the `Authorization` header to protected endpoints.

Invalid or expired codes return `400`; a resend during the cooldown returns
`429`. Sessions expire according to `AUTH__TOKEN_TTL_DAYS`.

### Chat

| Method | Path | Auth | Body |
|--------|------|------|------|
| `POST` | `/v1/chat` | Session token required | `{ "conversation_id": "...", "message": "..." }` |

The response is `{ "message": "..." }`. Conversation history is stored in Redis.

## Tests

Coverage focuses on auth (`tests/api/`): schemas, verification codes,
repositories, services, HTTP integration tests, and concurrent verification
and resend behavior. Tests require a dedicated PostgreSQL database.

### Setup

1. Create a dedicated PostgreSQL test database.
2. Copy `.env.example` to `.env.test` and set `DB__NAME=smoliarov_agent_test`
   (and other connection values).
3. `.env.test` is in `.gitignore` — do not commit secrets.

```bash
pip install -e ".[dev]"
pytest
```

Optional:

```bash
pytest -v
pytest --cov=api --cov=runtime --cov-report=term-missing
```

Tests create the schema with `Base.metadata.create_all` and roll back a
transaction after each case (`tests/conftest.py`); Alembic is not run in the
test suite.

## License

[MIT License](LICENSE) — Copyright (c) 2026 Smoliarov Denis Nikolaevich.
