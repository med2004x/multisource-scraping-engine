from typing import Any

from pydantic import BaseModel, Field, field_validator


class SourceRecord(BaseModel):
    title: str
    snippet: str
    url: str
    tags: list[str]


class SourceConfig(BaseModel):
    id: str
    type: str
    delay_ms: int = Field(ge=0)
    records: list[SourceRecord]


class SourceCatalog(BaseModel):
    sources: list[SourceConfig]


class CrawlRequest(BaseModel):
    source_ids: list[str] = Field(min_length=1)

    @field_validator("source_ids")
    @classmethod
    def strip_ids(cls, value: list[str]) -> list[str]:
        return [item.strip() for item in value]


class NormalizedRecord(BaseModel):
    source_id: str
    source_type: str
    title: str
    snippet: str
    url: str
    tags: list[str]


class CrawlJob(BaseModel):
    job_id: str
    source_ids: list[str]
    record_count: int
    records: list[NormalizedRecord]
    metadata: dict[str, Any]
