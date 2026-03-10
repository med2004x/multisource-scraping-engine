# Architecture

The engine has four main layers:

- source catalog loader that reads YAML configuration
- adapter registry that maps source types to async fetchers
- crawl service that applies rate limits and normalization
- HTTP API for crawl execution and job inspection

The adapters in this repo are self-contained sample providers so the project stays runnable without external dependencies while preserving the same contract as a real scraping engine.
