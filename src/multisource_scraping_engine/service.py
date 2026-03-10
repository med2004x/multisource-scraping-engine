from __future__ import annotations

import asyncio
from pathlib import Path

import yaml

from .schemas import CrawlJob, CrawlRequest, NormalizedRecord, SourceCatalog, SourceConfig
from .settings import Settings


class InMemoryJobStore:
    def __init__(self) -> None:
        self._jobs: dict[str, CrawlJob] = {}

    def save(self, job: CrawlJob) -> CrawlJob:
        self._jobs[job.job_id] = job
        return job

    def get(self, job_id: str) -> CrawlJob | None:
        return self._jobs.get(job_id)


class SourceLoader:
    def __init__(self, config_path: str) -> None:
        self._config_path = Path(config_path)

    def load(self) -> list[SourceConfig]:
        payload = yaml.safe_load(self._config_path.read_text(encoding="utf-8"))
        return SourceCatalog.model_validate(payload).sources


class BaseAdapter:
    async def fetch(self, source: SourceConfig) -> list[NormalizedRecord]:
        raise NotImplementedError


class DirectoryAdapter(BaseAdapter):
    async def fetch(self, source: SourceConfig) -> list[NormalizedRecord]:
        await asyncio.sleep(source.delay_ms / 1000)
        return [
            NormalizedRecord(
                source_id=source.id,
                source_type=source.type,
                title=record.title.strip(),
                snippet=record.snippet.strip(),
                url=record.url,
                tags=[tag.lower() for tag in record.tags],
            )
            for record in source.records
        ]


class MarketplaceAdapter(BaseAdapter):
    async def fetch(self, source: SourceConfig) -> list[NormalizedRecord]:
        await asyncio.sleep(source.delay_ms / 1000)
        return [
            NormalizedRecord(
                source_id=source.id,
                source_type=source.type,
                title=record.title.strip(),
                snippet=record.snippet.strip(),
                url=record.url,
                tags=[tag.lower() for tag in record.tags],
            )
            for record in source.records
        ]


class AdapterRegistry:
    def __init__(self) -> None:
        self._adapters: dict[str, BaseAdapter] = {
            "directory": DirectoryAdapter(),
            "marketplace": MarketplaceAdapter(),
        }

    def resolve(self, source_type: str) -> BaseAdapter:
        adapter = self._adapters.get(source_type)
        if adapter is None:
            raise ValueError(f"unknown source type: {source_type}")
        return adapter


class CrawlService:
    def __init__(self, settings: Settings, source_loader: SourceLoader, job_store: InMemoryJobStore) -> None:
        self._settings = settings
        self._source_loader = source_loader
        self._job_store = job_store
        self._registry = AdapterRegistry()
        self._sequence = 0

    async def list_sources(self) -> list[SourceConfig]:
        return self._source_loader.load()

    async def crawl(self, request: CrawlRequest) -> CrawlJob:
        sources = {source.id: source for source in self._source_loader.load()}
        selected_sources = [sources[source_id] for source_id in request.source_ids if source_id in sources]
        if not selected_sources:
            raise ValueError("no known sources selected")

        records: list[NormalizedRecord] = []
        for source in selected_sources:
            adapter = self._registry.resolve(source.type)
            fetched = await adapter.fetch(
                source.model_copy(update={"delay_ms": source.delay_ms or self._settings.default_rate_limit_delay_ms})
            )
            records.extend(fetched)

        self._sequence += 1
        job = CrawlJob(
            job_id=f"job_{self._sequence:04d}",
            source_ids=[source.id for source in selected_sources],
            record_count=len(records),
            records=records,
            metadata={"configured_delay_ms": self._settings.default_rate_limit_delay_ms},
        )
        return self._job_store.save(job)

    async def get_job(self, job_id: str) -> CrawlJob | None:
        return self._job_store.get(job_id)
