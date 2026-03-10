# System Design

## Source Catalog

Each source entry carries:

- source id
- source type
- per-source delay override
- a list of sample records

## Crawl Jobs

Each crawl returns a job id and persists the normalized records under that id. Job inspection is available through `GET /jobs/{job_id}`.

## Adapter Behavior

Adapters normalize vendor names, listing URLs, tags, and snippets into one shared record shape. The crawl service enforces delay between adapter calls so rate-limit handling remains configuration-driven.
