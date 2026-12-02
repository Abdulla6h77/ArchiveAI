import os
from pathlib import Path

import pytest

from app.config import settings
from app import obsidian


def test_validate_vault_path_valid(temp_vault):
    valid, resolved, error = obsidian.validate_vault_path(str(temp_vault))
    assert valid is True
    assert resolved == temp_vault.resolve()
    assert error is None


def test_validate_vault_path_missing(temp_vault):
    missing = temp_vault / "nope"
    valid, resolved, error = obsidian.validate_vault_path(str(missing))
    assert valid is False
    assert "does not exist" in (error or "")


def test_validate_vault_path_file(temp_vault):
    f = temp_vault / "file.txt"
    f.write_text("x")
    valid, resolved, error = obsidian.validate_vault_path(str(f))
    assert valid is False
    assert "not a directory" in (error or "")


def test_validate_vault_path_traversal():
    valid, resolved, error = obsidian.validate_vault_path("/tmp/../etc")
    # may or may not exist; but traversal segment rejected
    assert valid is False


def test_path_traversal_prevention(temp_vault):
    with pytest.raises(ValueError):
        obsidian.safe_relative_path(temp_vault, "../escape.md")
    with pytest.raises(ValueError):
        obsidian.safe_relative_path(temp_vault, "/abs/path.md")
    # valid stays inside
    p = obsidian.safe_relative_path(temp_vault, "cat/note.md")
    assert p.is_relative_to(temp_vault.resolve())


def test_markdown_generation(client, temp_vault):
    r = client.post("/resources", json={
        "title": "Test Video",
        "source_url": "https://youtube.com/watch?v=1",
        "resource_type": "youtube",
        "category": "AI",
        "tags": ["ml"],
        "status": "learned",
        "understanding": "I understand transformers",
        "key_takeaways": "- attention",
        "questions": "How scaled?",
        "practical_applications": "Build classifier",
    })
    rid = r.json()["id"]
    # fetch resource object via db not available; use obsidian by querying API? Instead test via export
    settings.OBSIDIAN_VAULT_PATH = str(temp_vault)
    r2 = client.post(f"/resources/{rid}/export", params={"overwrite": False})
    assert r2.status_code == 200
    data = r2.json()
    assert data["success"] is True
    note_path = Path(data["path"])
    assert note_path.exists()
    content = note_path.read_text(encoding="utf-8")
    assert "id:" in content
    assert "Test Video" in content
    assert "I understand transformers" in content
    assert "attention" in content


def test_duplicate_export_prevention(client, temp_vault):
    r = client.post("/resources", json={"title": "Dup", "category": "Cat"})
    rid = r.json()["id"]
    settings.OBSIDIAN_VAULT_PATH = str(temp_vault)
    first = client.post(f"/resources/{rid}/export")
    assert first.json()["success"] is True
    second = client.post(f"/resources/{rid}/export")
    assert second.status_code == 200
    data = second.json()
    assert data["success"] is False
    assert data["conflict"] is True


def test_reexport_with_overwrite(client, temp_vault):
    r = client.post("/resources", json={"title": "Re", "category": "Cat"})
    rid = r.json()["id"]
    settings.OBSIDIAN_VAULT_PATH = str(temp_vault)
    client.post(f"/resources/{rid}/export")
    r2 = client.post(f"/resources/{rid}/export", params={"overwrite": "true"})
    assert r2.json()["success"] is True


def test_export_conflict_note_edited(client, temp_vault):
    # simulate user-edited note by creating file then export without overwrite
    r = client.post("/resources", json={"title": "Edited", "category": "Cat"})
    rid = r.json()["id"]
    settings.OBSIDIAN_VAULT_PATH = str(temp_vault)
    # first export
    client.post(f"/resources/{rid}/export")
    # user edits note
    # find path
    note = list(temp_vault.rglob("*.md"))[0]
    note.write_text("USER EDITED", encoding="utf-8")
    # re-export without overwrite should conflict
    r2 = client.post(f"/resources/{rid}/export")
    assert r2.json()["conflict"] is True
    # content preserved
    assert note.read_text(encoding="utf-8") == "USER EDITED"


def test_vault_status_endpoint(client, temp_vault):
    settings.OBSIDIAN_VAULT_PATH = str(temp_vault)
    r = client.get("/obsidian/status")
    assert r.status_code == 200
    data = r.json()
    assert data["configured"] is True
    assert data["valid"] is True

    settings.OBSIDIAN_VAULT_PATH = str(temp_vault / "missing")
    r2 = client.get("/obsidian/status")
    assert r2.json()["valid"] is False


def test_export_without_vault(client):
    settings.OBSIDIAN_VAULT_PATH = ""
    r = client.post("/resources", json={"title": "NoVault"})
    rid = r.json()["id"]
    r2 = client.post(f"/resources/{rid}/export")
    assert r2.json()["success"] is False
    assert "not configured" in r2.json()["message"].lower() or "not configured" in (r2.json()["message"] or "").lower()


def test_validate_endpoint(client, temp_vault):
    r = client.post("/obsidian/validate", json={"path": str(temp_vault)})
    assert r.json()["valid"] is True
    r2 = client.post("/obsidian/validate", json={})
    # uses configured (empty) -> invalid/not configured
    assert r2.json()["valid"] is False
