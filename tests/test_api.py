import pytest
from fastapi.testclient import TestClient
from main import app

client = TestClient(app)


def test_health_returns_200_and_ok():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_recommend_success():
    response = client.post("/recommend", json={"query": "impressionism water"})
    assert response.status_code == 200
    data = response.json()
    assert data["query"] == "impressionism water"
    assert isinstance(data["results"], list)
    assert len(data["results"]) <= 5
    assert len(data["results"]) > 0
    first = data["results"][0]
    assert "id" in first
    assert "title" in first
    assert "artist" in first
    assert "score" in first


def test_recommend_top_result_is_relevant():
    response = client.post("/recommend", json={"query": "japanese wave ocean"})
    assert response.status_code == 200
    results = response.json()["results"]
    assert results[0]["title"] == "The Great Wave off Kanagawa"


def test_recommend_empty_query_returns_error():
    response = client.post("/recommend", json={"query": ""})
    assert response.status_code == 422
    assert "detail" in response.json()


def test_recommend_short_query_returns_error():
    response = client.post("/recommend", json={"query": "ab"})
    assert response.status_code == 422
    assert "detail" in response.json()


def test_recommend_whitespace_only_returns_error():
    response = client.post("/recommend", json={"query": "  "})
    assert response.status_code == 422
    assert "detail" in response.json()


def test_recommend_missing_query_field_returns_error():
    response = client.post("/recommend", json={})
    assert response.status_code == 422
