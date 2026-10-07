FROM python:3.12-slim

WORKDIR /ChatAgentCore

COPY pyproject.toml .
RUN pip install -e .

COPY . .

CMD ["sh", "-c", "uvicorn api.main:app --host 0.0.0.0 --port 4000"]