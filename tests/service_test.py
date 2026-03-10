import pytest

from multisource_scraping_engine.schemas import CrawlRequest
from multisource_scraping_engine.service import CrawlService, InMemoryJobStore, SourceLoader
from multisource_scraping_engine.settings import Settings


@pytest.mark.asyncio
async def test_source_loader_reads_configured_sources() -> None:
    loader = SourceLoader("/service/src/config/sources.yml")
    sources = loader.load()

    assert len(sources) == 2
    assert sources[0].id == "vendor-directory"


@pytest.mark.asyncio
async def test_crawl_aggregates_records_from_selected_sources() -> None:
    settings = Settings(source_config_path="/service/src/config/sources.yml")
    service = CrawlService(settings, SourceLoader(settings.source_config_path), InMemoryJobStore())

    job = await service.crawl(CrawlRequest(source_ids=["vendor-directory", "marketplace-feed"]))

    assert job.record_count == 4
    assert job.job_id == "job_0001"
    assert any(record.source_id == "marketplace-feed" for record in job.records)
