import pytest
from fastapi.testclient import TestClient

from app.main import app


@pytest.fixture()
def client():
    # TestClient must be used as a context manager for startup events
    # (table creation) to actually run.
    with TestClient(app) as c:
        yield c


def test_health_endpoint_returns_ok(client):
    resp = client.get("/health")
    assert resp.status_code == 200
    body = resp.json()
    assert body["status"] == "ok"
    assert body["app"] == "SentinelAI"


def test_data_health_endpoint_returns_list(client):
    resp = client.get("/data-health")
    assert resp.status_code == 200
    assert "sources" in resp.json()


def test_earthquakes_list_returns_array(client):
    resp = client.get("/earthquakes")
    assert resp.status_code == 200
    assert isinstance(resp.json(), list)


def test_nearby_requires_lat_lon(client):
    resp = client.get("/earthquakes/nearby")
    assert resp.status_code == 422  # missing required query params


def test_nearby_rejects_invalid_latitude(client):
    resp = client.get("/earthquakes/nearby?lat=999&lon=80")
    assert resp.status_code == 422
