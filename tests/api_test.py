from fastapi.testclient import TestClient

from multisource_scraping_engine.api import create_app


def test_crawl_endpoint_returns_job_summary() -> None:
    with TestClient(create_app()) as client:
        response = client.post("/crawl", json={"source_ids": ["vendor-directory", "marketplace-feed"]})

        assert response.status_code == 200
        payload = response.json()
        assert payload["record_count"] == 4
        assert payload["job_id"] == "job_0001"


def test_job_endpoint_returns_persisted_records() -> None:
    with TestClient(create_app()) as client:
        created = client.post("/crawl", json={"source_ids": ["vendor-directory"]})
        job_id = created.json()["job_id"]

        response = client.get(f"/jobs/{job_id}")

        assert response.status_code == 200
        payload = response.json()
        assert payload["job"]["record_count"] == 2
        assert payload["job"]["records"][0]["source_id"] == "vendor-directory"
