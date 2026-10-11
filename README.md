# SMOLIAROV AI Agent Core

<img width="1672" height="941" alt="Banner" src="https://github.com/user-attachments/assets/e9be8d65-341d-495f-9797-f7b9a65961ea" />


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
| `DEBUG` | Enables debug mode for local development (`true`/`false`) |
| `WIDGET_URL` | Frontend origin for CORS |
| `AUTH__TOKEN_SECRET` | Secret for signing session tokens |
| `AUTH__TOKEN_TTL_DAYS` | Session lifetime (days) |
| `CODE_TTL` | Lifetime of verification codes (`timedelta`, e.g. `5m`) |
| `VERIFICATION_CODE_INTERVAL` | Resend cooldown (`timedelta`, e.g. `30s`) |
| `DB__HOST`, `DB__PORT`, `DB__USER`, `DB__PASSWORD`, `DB__NAME` | PostgreSQL connection |
| `REDIS__HOST`, `REDIS__PORT`, `REDIS__PASSWORD` | Redis connection |
| `OLLAMA_HOST` | Ollama URL used by runtime and chat |

`DEBUG` is a local-development flag. In production it must always be `false`.

- `DEBUG=true` — unexpected exceptions include an additional `error.debug` field with a traceback payload for local debugging.
- `DEBUG=false` — the API responds with only `{"error": {"code": "INTERNAL_ERROR"}}`.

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

### Response envelope

Successful responses use a `success` envelope. The `code` is always present;
`data` is included only when the response has a payload:

```json
{"success": {"code": "AUTH.LOGIN", "data": {"session_token": "..."}}}
```

Responses without a payload omit `data`:

```json
{"success": {"code": "HEALTH.OK"}}
```

Errors use an `error` envelope. HTTP 422 validation errors also include an
`issues` array; other error responses contain only `code`:

```json
{"error": {"code": "AUTH.SESSION_NOT_FOUND"}}
```

### Health

| Method | Path | Response |
|--------|------|----------|
| `GET` | `/v1/health` | `200` — `{"success": {"code": "HEALTH.OK"}}` |

### Auth

| Method | Path | Body | Response |
|--------|------|------|----------|
| `POST` | `/v1/auth` | `{}` for anonymous auth, or `{ "email": "user@example.com" }` to request an email code | `200` — `AUTH.LOGIN` with `data.session_token`; `201` — `AUTH.VERIFICATION_CODE_SENT` |
| `POST` | `/v1/auth/resend` | `{ "email": "user@example.com" }` | `201` — `AUTH.VERIFICATION_CODE_RESENT` |
| `POST` | `/v1/auth/verif` | `{ "email": "user@example.com", "code": "123456" }` | `200` — `AUTH.LOGIN` with `data.session_token` |
| `POST` | `/v1/auth/validate` | Session token in the `Authorization` header | `200` — `AUTH.SESSION_VALID` |

Typical email flow:

1. `POST /v1/auth` with an email. A six-digit code is generated; email delivery
   is not implemented yet, so the code is printed by the API process. The
   response is HTTP 201:

   ```json
   {"success": {"code": "AUTH.VERIFICATION_CODE_SENT"}}
   ```

2. If needed, `POST /v1/auth/resend` with the same email to request another
   code. Resend requests have a 30-second cooldown. The response is HTTP 201:

   ```json
   {"success": {"code": "AUTH.VERIFICATION_CODE_RESENT"}}
   ```

3. `POST /v1/auth/verif` with the email and code to receive a session token.
   The response is HTTP 200:

   ```json
   {"success": {"code": "AUTH.LOGIN", "data": {"session_token": "..."} }}
   ```

4. Send the token in the `Authorization` header to protected endpoints.

Invalid or expired codes return `400`; a resend during the cooldown returns
`429`. Sessions expire according to `AUTH__TOKEN_TTL_DAYS`. Requests that fail
validation return `422`.

### Chat

| Method | Path | Auth | Body | Response |
|--------|------|------|------|----------|
| `POST` | `/v1/chat` | Session token required | `{ "conversation_id": "...", "message": "..." }` | `200` — `CHAT.RESPONSE_SENT` with `data.message` |

Conversation history is stored in Redis.

## Error contract

Successful responses use the following envelope:

```json
{"success": {"code": "CHAT.RESPONSE_SENT", "data": {"message": "..."} }}
```

`success.code` is always present and identifies the response. `success.data` is
omitted when the response has no payload.

Errors are returned under a single envelope:

```json
{"error": {"code": "AUTH.SESSION_NOT_FOUND"}}
```

For validation failures (HTTP 422), `issues` is also included:

```json
{"error": {"code": "VALIDATION_ERROR", "issues": [{"field": "email", "code": "INVALID_TYPE"}]}}
```

Rules:

- `error.code` is always present.
- `error.issues` is present only for HTTP 422 validation errors; each issue contains a `field` and a validation `code`.
- Domain, infrastructure, and unexpected errors return `{"error": {"code": "..."}}`.
- Legacy fields such as `detail`, `msg`, `input`, and `type` are never returned to clients.
- Error codes use the project namespace convention, for example: `AUTH.SESSION_NOT_FOUND`, `HTTP.404`, `LLM.UNAVAILABLE`, `VALIDATION_ERROR`.

Endpoint-specific errors include `AUTH.VERIFICATION_CODE_COOLDOWN` (429),
`AUTH.VERIFICATION_CODE_DELIVERY_FAILED` (500),
`AUTH.INVALID_VERIFICATION_CODE` (400), `AUTH.SESSION_NOT_FOUND`,
`AUTH.SESSION_REVOKED`, and `AUTH.SESSION_EXPIRED` (401), `LLM.BAD_RESPONSE`
(400), `LLM.UNAVAILABLE` (503), `LLM.TIMEOUT` (504), and `CHAT.SAVE_FAILED`
(500). Unexpected exceptions return HTTP 500 with
`{"error": {"code": "INTERNAL_ERROR"}}`.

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

## Linting

Code style is enforced by [Ruff](https://docs.astral.sh/ruff/). Configuration lives in `pyproject.toml` under `[tool.ruff]`.

Enabled rules (`[tool.ruff.lint] select`):

- `E` — pycodestyle errors
- `F` — pyflakes (unused imports, undefined names)
- `I` — isort (import ordering)
- `ARG` — unused function arguments

Per-file ignores:

- `tests/**` — unused fixture and mock arguments are expected.
- `api/core/errors/handlers/**` — FastAPI/Starlette dictate handler signatures.

Commands:

```bash
ruff check .          # check for issues
ruff check --fix .    # auto-fix where possible
ruff format .         # format code
ruff format --check . # check formatting without writing
```

## License

[MIT License](LICENSE) — Copyright (c) 2026 Smoliarov Denis Nikolaevich.
