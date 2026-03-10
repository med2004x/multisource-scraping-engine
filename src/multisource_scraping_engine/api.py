from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException

from .schemas import CrawlJob, CrawlRequest
from .service import CrawlService, InMemoryJobStore, SourceLoader
from .settings import get_settings


def create_app() -> FastAPI:
    settings = get_settings()

    @asynccontextmanager
    async def lifespan(app: FastAPI):
        app.state.service = CrawlService(settings, SourceLoader(settings.source_config_path), InMemoryJobStore())
        yield

    app = FastAPI(title=settings.app_name, lifespan=lifespan)

    @app.get("/healthz")
    async def healthz() -> dict[str, str]:
        return {"service": settings.app_name, "status": "ok"}

    @app.get("/readyz")
    async def readyz() -> dict[str, bool | str]:
        return {"service": settings.app_name, "ready": True}

    @app.get("/sources")
    async def sources() -> dict[str, object]:
        configured_sources = await app.state.service.list_sources()
        return {"sources": [source.model_dump(mode="json") for source in configured_sources]}

    @app.post("/crawl")
    async def crawl(request: CrawlRequest) -> dict[str, object]:
        try:
            job = await app.state.service.crawl(request)
        except ValueError as exc:
            raise HTTPException(status_code=400, detail=str(exc)) from exc
        return {"job_id": job.job_id, "source_ids": job.source_ids, "record_count": job.record_count}

    @app.get("/jobs/{job_id}")
    async def get_job(job_id: str) -> dict[str, CrawlJob]:
        job = await app.state.service.get_job(job_id)
        if job is None:
            raise HTTPException(status_code=404, detail="job not found")
        return {"job": job}

    return app
