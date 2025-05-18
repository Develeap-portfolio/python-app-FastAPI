# Stage 1: Builder for testing
FROM python:3.10-slim AS builder

RUN useradd -ms /bin/bash python
WORKDIR /app

# Install build tools & testing packages
RUN apt-get update && apt-get install -y build-essential curl

COPY requirements.txt .
COPY setup.py .
COPY src/ ./src
COPY unittests/ ./tests

RUN pip install --upgrade pip
RUN pip install -r requirements.txt
RUN pip install pytest

# Run unit tests with env
ENV PYTHONPATH=.
RUN pytest --disable-warnings

# Stage 2: Runtime
FROM python:3.10-slim

RUN useradd -ms /bin/bash python
WORKDIR /app

COPY --from=builder /usr/local/lib/python3.10 /usr/local/lib/python3.10
COPY --from=builder /usr/local/bin /usr/local/bin
COPY --from=builder /app/src ./src

RUN chown -R python:python /app
USER python

ENV APP_PORT=3000
ENV PYTHONPATH=/app/src
WORKDIR /app/src

EXPOSE 3000

CMD ["sh", "-c", "uvicorn main:app --host 0.0.0.0 --port ${APP_PORT} --reload"]
