from app.schemas import ResourceStatus


def test_create_and_get(client):
    payload = {
        "title": "FastAPI tutorial",
        "source_url": "https://example.com/video",
        "resource_type": "youtube",
        "category": "Backend",
        "tags": ["python", "fastapi"],
        "status": "to_learn",
        "understanding": "Learned dependency injection",
    }
    r = client.post("/resources", json=payload)
    assert r.status_code == 201
    data = r.json()
    assert data["title"] == payload["title"]
    assert data["id"]
    rid = data["id"]

    r2 = client.get(f"/resources/{rid}")
    assert r2.status_code == 200
    assert r2.json()["title"] == payload["title"]


def test_update_and_delete(client):
    r = client.post("/resources", json={"title": "Doc page", "resource_type": "documentation"})
    rid = r.json()["id"]
    r2 = client.put(f"/resources/{rid}", json={"status": "learned", "understanding": "done"})
    assert r2.status_code == 200
    assert r2.json()["status"] == "learned"
    assert r2.json()["completion_date"] is not None

    r3 = client.delete(f"/resources/{rid}")
    assert r3.status_code == 204
    r4 = client.get(f"/resources/{rid}")
    assert r4.status_code == 404


def test_search_and_filter(client):
    client.post("/resources", json={"title": "Python basics", "category": "Programming", "status": "to_learn"})
    client.post("/resources", json={"title": "React guide", "category": "Frontend", "status": "learned"})

    r = client.get("/resources", params={"search": "Python"})
    assert r.status_code == 200
    assert len(r.json()) == 1

    r = client.get("/resources", params={"category": "Frontend"})
    assert len(r.json()) == 1

    r = client.get("/resources", params={"status": "learned"})
    assert len(r.json()) == 1

    r = client.get("/resources", params={"type": "youtube"})
    assert len(r.json()) == 0


def test_stats(client):
    client.post("/resources", json={"title": "A", "status": "to_learn"})
    client.post("/resources", json={"title": "B", "status": "learned"})
    r = client.get("/resources/stats")
    assert r.status_code == 200
    data = r.json()
    assert data["total"] == 2
    assert data["by_status"]["to_learn"] == 1
    assert data["by_status"]["learned"] == 1


def test_categories(client):
    client.post("/resources", json={"title": "A", "category": "Z"})
    client.post("/resources", json={"title": "B", "category": "A"})
    r = client.get("/resources/categories")
    assert r.json() == ["A", "Z"]


def test_not_found(client):
    r = client.get("/resources/does-not-exist")
    assert r.status_code == 404
