"""API tests: run with `pytest` from the backend folder. Uses a throwaway SQLite file."""

import importlib
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

NOTE = {"title": "shopping", "desc": "buy milk", "time": "09:30"}


@pytest.fixture
def client(tmp_path, monkeypatch):
    monkeypatch.setenv("DATABASE_URL", f"sqlite:///{tmp_path / 'test.db'}")
    monkeypatch.setenv("FRONTEND_ORIGIN", "https://notes.example")
    for name in ("app", "noteTakerDB", "rate_limit", "config"):
        sys.modules.pop(name, None)
    return importlib.import_module("app").app.test_client()


def headers(ip="1.1.1.1"):
    return {"X-Real-IP": ip}


def test_create_read_update_delete(client):
    created = client.post("/notes", json=NOTE, headers=headers())
    assert created.status_code == 201
    note_id = created.get_json()["id"]
    assert client.get(f"/notes/{note_id}").get_json()["title"] == "Shopping"
    assert [n["id"] for n in client.get("/notes?title=shop").get_json()] == [note_id]

    updated = client.put(f"/notes/{note_id}", json={"desc": "buy bread"}, headers=headers())
    assert updated.get_json()["desc"] == "Buy bread"

    assert client.delete(f"/notes/{note_id}", headers=headers()).status_code == 200
    assert client.get(f"/notes/{note_id}").status_code == 404


def test_missing_fields_are_rejected(client):
    response = client.post("/notes", json={"title": "x"}, headers=headers())
    assert response.status_code == 400
    assert "desc" in response.get_json()["error"]


def test_eleventh_write_of_the_day_is_limited_per_visitor(client):
    for _ in range(10):
        assert client.post("/notes", json=NOTE, headers=headers()).status_code == 201
    limited = client.post("/notes", json=NOTE, headers=headers())
    assert limited.status_code == 429
    assert "10 a day" in limited.get_json()["error"]
    assert int(limited.headers["Retry-After"]) > 0
    # Edits and deletes count too.
    assert client.delete("/notes/1", headers=headers()).status_code == 429
    # Another visitor still gets through, and reading is never limited.
    assert client.post("/notes", json=NOTE, headers=headers("2.2.2.2")).status_code == 201
    assert client.get("/notes", headers=headers()).status_code == 200


def test_cors_only_allows_the_frontend(client):
    allowed = client.get("/notes", headers={"Origin": "https://notes.example"})
    assert allowed.headers.get("Access-Control-Allow-Origin") == "https://notes.example"
    other = client.get("/notes", headers={"Origin": "https://evil.example"})
    assert "Access-Control-Allow-Origin" not in other.headers
