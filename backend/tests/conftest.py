"""Shared test fixtures: a fresh SQLite file per test and an httpx-based API client."""

import pytest


@pytest.fixture
def db_path(tmp_path, monkeypatch):
    """Point the database module at a new SQLite file in this test's temporary folder."""
    path = tmp_path / "roombooker-test.db"
    monkeypatch.delenv("DATABASE_URL", raising=False)
    monkeypatch.setenv("ROOMBOOKER_DB_PATH", str(path))
    return path


@pytest.fixture
def client(db_path):
    """FastAPI test client (httpx) with the app started against the test database."""
    from fastapi.testclient import TestClient

    from roombooker.api import app

    with TestClient(app, raise_server_exceptions=False) as test_client:
        yield test_client
