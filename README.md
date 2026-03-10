# Multisource Scraping Engine

Multisource Scraping Engine collects normalized records from a configurable set of source adapters and exposes the crawl results through a small operational API. It is built for teams that need adapter-driven scraping behavior without hardcoding every source in application code.

## Problem Statement
Scraping systems usually accumulate one-off fetchers with duplicated rate limiting and normalization logic. That makes it hard to add new sources, enforce consistent limits, or inspect what each crawl actually produced. This repository solves that by loading sources from configuration, routing each source through a typed adapter, and returning normalized records from one async crawl surface.

## Architecture
See [`docs/diagrams/architecture.mmd`](docs/diagrams/architecture.mmd).

## Key Design Decisions
- Source definitions live in YAML so operators can add or disable adapters without touching the API layer.
- Adapters return a shared normalized record shape, which keeps downstream consumers independent from source quirks.
- Crawl execution is async because rate limiting and source fetches are I/O-bound.
- Recent crawl state is kept in memory for local operability while remaining isolated behind a repository abstraction.
- Health and readiness endpoints expose both process health and configuration readiness.

## Tech Stack
- Python `3.12`
- FastAPI `0.115.12`
- Pydantic `2.11.1`
- Uvicorn `0.34.0`
- PyYAML `6.0.3`
- pytest `8.3.5`

## How It Works
At startup the service loads a YAML source catalog and instantiates adapters for each configured source. `POST /crawl` selects one or more sources, applies the configured delay between adapter calls, normalizes each fetched item into a shared schema, and stores the crawl result under a generated job id. Operators can inspect the source catalog, recent jobs, and latest results over HTTP.

## Scalability Model
The current engine is stateless apart from the in-memory crawl store, so horizontal scaling is straightforward for low-volume workloads. The first bottleneck is adapter fan-out under high concurrency. At larger scale the crawl jobs should move behind a queue and persist results in durable storage.

## Running Locally
```bash
docker compose up --build
docker compose run --rm api python -m pytest tests -q -o asyncio_default_fixture_loop_scope=function
```

## Configuration
- `APP_NAME`: service label used by health endpoints.
- `APP_HOST`: bind host for non-container runs.
- `APP_PORT`: bind port for the API.
- `LOG_LEVEL`: application logging verbosity.
- `SOURCE_CONFIG_PATH`: YAML path for the source catalog.
- `DEFAULT_RATE_LIMIT_DELAY_MS`: fallback delay between adapter calls.

## API Reference or CLI Usage
Run a crawl:

```bash
curl -X POST http://localhost:8082/crawl \
  -H "Content-Type: application/json" \
  -d '{"source_ids":["vendor-directory","marketplace-feed"]}'
```

Inspect sources:

```bash
curl http://localhost:8082/sources
```

## Tests
```bash
docker compose run --rm api python -m pytest tests -q -o asyncio_default_fixture_loop_scope=function
```

The suite covers source loading, crawl aggregation, and HTTP batch behavior.

## License
MIT
